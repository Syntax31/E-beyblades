import requests
from django.conf import settings

def liberar_fondos(orden):
    """
    Hace un payout desde la cuenta integrador hacia el vendedor (collector_id).
    """
    url = "https://api.mercadopago.com/v1/advanced_payments"

    headers = {
        "Authorization": f"Bearer {settings.MP_PLATFORM_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    data = {
        "external_reference": f"release-{orden.id}",
        "payer": {
            "type": "customer",
            "id": orden.user.id  # no obligatorio
        },
        "payments": [
            {
                "id": int(orden.mp_payment_id)  # el pago original
            }
        ],
        "disbursements": [
            {
                "amount": float(orden.total - orden.costo_envio),  # solo lo que es del vendedor
                "external_reference": str(orden.id),
                "collector_id": int(orden.tienda.mp_collector_id)
            }
        ]
    }

    resp = requests.post(url, json=data, headers=headers)

    if resp.status_code not in [200, 201]:
        raise Exception(f"Error al liberar fondos: {resp.text}")

    return resp.json()
