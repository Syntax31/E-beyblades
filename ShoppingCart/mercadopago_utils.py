import mercadopago
import requests
from django.conf import settings


def get_base_url():
    """Detecta si ngrok está activo, si no, usa localhost."""
    try:
        tunnels = requests.get("http://127.0.0.1:4040/api/tunnels").json()
        for t in tunnels.get("tunnels", []):
            if t["public_url"].startswith("https://"):
                return t["public_url"]
    except:
        pass
    return "http://127.0.0.1:8000"


def crear_pago_mp(tienda, carrito, checkout_data):
    sdk = mercadopago.SDK(settings.MP_PLATFORM_ACCESS_TOKEN)
    BASE_URL = get_base_url()

    items = []
    for item in carrito.items.select_related("producto"):
        items.append({
            "title": item.producto.nombre,
            "quantity": int(item.cantidad),
            "unit_price": float(item.producto.precio),
            "currency_id": "CLP",
        })

    subtotal = sum(i["unit_price"] * i["quantity"] for i in items)
    costo_envio = float(checkout_data.get("costo_envio", 0))
    total = subtotal + costo_envio
    plataforma_fee = round(total * 0.10, 2)

    preference_data = {
        "items": items,

        "payer": {
            "email": carrito.user.email,
        },

        # comisión de la plataforma
        "application_fee": plataforma_fee,

        # usamos el ID del carrito como referencia externa
        "external_reference": str(carrito.id),

        # metadata opcional (por si la necesitas en webhook)
        "metadata": {
            "carrito_id": carrito.id,
            "user_id": carrito.user.id,
            "metodo_entrega": checkout_data.get("metodo_entrega"),
            "direccion_envio": checkout_data.get("direccion_envio"),
            "referencias_envio": checkout_data.get("referencias_envio"),
            "costo_envio": costo_envio,
        },

        # retorno al sitio
        "back_urls": {
            "success": f"{BASE_URL}/ShoppingCart/pago/success/",
            "failure": f"{BASE_URL}/ShoppingCart/pago/failure/",
            "pending": f"{BASE_URL}/ShoppingCart/pago/pending/",
        },

        "auto_return": "approved",

        # webhook
        "notification_url": f"{BASE_URL}/ShoppingCart/webhook/",
    }

    preference = sdk.preference().create(preference_data)
    response = preference.get("response", {})

    try:
        return response["init_point"]
    except:
        raise Exception(f"Error creando preferencia MP: {response}")
