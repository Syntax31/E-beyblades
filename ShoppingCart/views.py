from django.shortcuts import render

# Create your views here.
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from Store.models import Product
from .models import ShoppingCart, CartItem

from django.contrib import messages

@login_required
@login_required
def add_to_cart(request, producto_id):
    producto = get_object_or_404(Product, id=producto_id)

    # obtener o crear carrito del usuario
    carrito, creado = ShoppingCart.objects.get_or_create(user=request.user)

    # buscar ítem existente o crear uno nuevo
    item, creado_item = CartItem.objects.get_or_create(
        carrito=carrito,
        producto=producto,
        defaults={"cantidad": 1}
    )

    if not creado_item:
        item.cantidad += 1
        item.save()

    messages.success(request, f"‘{producto.nombre}’ fue añadido al carrito 🛒")

    # intentar volver a la página anterior; fallback a la vista pública de la tienda
    referer = request.META.get("HTTP_REFERER")
    if referer:
        return redirect(referer)
    return redirect("Store:ver_tienda", tienda_id=producto.tienda.id)

# Funcion helper compatible con el modelo existente
def get_or_create_cart(user):
    carrito, creado = ShoppingCart.objects.get_or_create(user=user)
    return carrito

@login_required

@login_required
def ver_carrito(request):
    carrito = get_or_create_cart(request.user)
    items = carrito.items.select_related("producto")

    total = sum(i.subtotal() for i in items)

    return render(request, "carrito.html", {
        "carrito": carrito,
        "items": items,
        "total": total,
    })


@login_required
def update_cart_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, carrito__user=request.user)

    qty = int(request.POST.get("cantidad", 1))
    if qty <= 0:
        item.delete()
    else:
        item.cantidad = qty
        item.save()

    messages.success(request, "Carrito actualizado.")
    return redirect("ShoppingCart:ver_carrito")

@login_required
def remove_cart_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, carrito__user=request.user)
    item.delete()

    messages.success(request, "Producto eliminado del carrito.")
    return redirect("ShoppingCart:ver_carrito")

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from ShoppingCart.models import ShoppingCart, CartItem
from Store.models import StoreProfile
from ShoppingCart.models import Order, OrderItem


@login_required
@login_required
def checkout(request):
    carrito, created = ShoppingCart.objects.get_or_create(user=request.user)
    items = carrito.items.select_related("producto")

    if not items.exists():
        messages.error(request, "Tu carrito está vacío.")
        return redirect("ShoppingCart:ver_carrito")

    tienda = items.first().producto.tienda
    subtotal = sum(item.subtotal() for item in items)

    permite_delivery = tienda.ofrece_delivery
    permite_retiro = tienda.ofrece_retiro_en_tienda

    costo_envio_base = tienda.costo_envio_base if permite_delivery else 0

    metodo_entrega = request.POST.get("metodo_entrega")
    costo_envio = costo_envio_base if metodo_entrega == "delivery" else 0

    total_final = subtotal + costo_envio

    # ========================
    # POST — Crear Orden
    # ========================
    if request.method == "POST":

        if metodo_entrega not in ["delivery", "retiro"]:
            messages.error(request, "Debes seleccionar un método de entrega.")
            return redirect("ShoppingCart:checkout")

        # Campos del formulario
        direccion_envio = request.POST.get("direccion_envio", "")
        referencias_envio = request.POST.get("referencias_envio", "")

        # Si es delivery → validar dirección
        if metodo_entrega == "delivery":
            if not direccion_envio:
                messages.error(request, "Debes ingresar una dirección de envío.")
                return redirect("ShoppingCart:checkout")

        # Crear orden respetando tu MODELO REAL
        orden = Order.objects.create(
            user=request.user,
            tienda=tienda,
            subtotal=subtotal,
            costo_envio=costo_envio,
            total=total_final,
            metodo_entrega=metodo_entrega,
            direccion_envio=direccion_envio,
            referencias_envio=referencias_envio,
            estado="pending",
        )

        # Items de la orden
        for item in items:
            OrderItem.objects.create(
                orden=orden,
                producto=item.producto,
                cantidad=item.cantidad,
                precio_unitario=item.producto.precio,
                subtotal=item.subtotal(),
            )

        messages.success(request, "Orden creada correctamente.")
        return redirect("ShoppingCart:checkout_pago", order_id=orden.id)

    return render(request, "checkout.html", {
        "items": items,
        "carrito": carrito,
        "tienda": tienda,
        "subtotal": subtotal,
        "costo_envio_base": costo_envio_base,
        "permite_delivery": permite_delivery,
        "permite_retiro": permite_retiro,
        "total_final": total_final,
    })

@login_required
def checkout_pago(request, order_id):
    orden = get_object_or_404(Order, id=order_id, user=request.user)

    return render(request, "checkout_pago.html", {
        "orden": orden
    })

import requests
from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse

# views.py
import requests
from django.conf import settings
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

@login_required
def mp_connect(request):
    store = StoreProfile.objects.get(user=request.user)

    base_url = "https://auth.mercadopago.com/authorization"
    params = {
        "client_id": settings.MP_CLIENT_ID,
        "response_type": "code",
        "redirect_uri": settings.MP_REDIRECT_URI,
    }

    url = base_url + "?" + "&".join([f"{k}={v}" for k,v in params.items()])

    return redirect(url)

import requests
from django.utils import timezone
from datetime import timedelta

@login_required

def mp_callback(request):
    code = request.GET.get("code", None)

    if not code:
        messages.error(request, "Error al conectar con MercadoPago.")
        return redirect("Dashboard:panel_tienda")

    # Intercambiar CODE por ACCESS TOKEN
    url = "https://api.mercadopago.com/oauth/token"
    payload = {
        "client_secret": settings.MP_CLIENT_SECRET,
        "client_id": settings.MP_CLIENT_ID,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": settings.MP_REDIRECT_URI,
    }

    headers = {"Content-Type": "application/json"}
    response = requests.post(url, json=payload, headers=headers)

    if response.status_code != 200:
        messages.error(request, "MercadoPago rechazó la conexión.")
        return redirect("Dashboard:panel_tienda")

    data = response.json()

    store = StoreProfile.objects.get(user=request.user)

    store.mp_access_token = data["access_token"]
    store.mp_public_key = data["public_key"]
    store.mp_refresh_token = data.get("refresh_token", "")
    store.mp_user_id = data["user_id"]
    store.save()

    messages.success(request, "MercadoPago conectado con éxito.")
    return redirect("Dashboard:panel_tienda")


def refresh_mp_token(tienda):
    if tienda.mp_expires_at and timezone.now() < tienda.mp_expires_at:
        return tienda.mp_access_token  # Token válido

    data = {
        "client_id": settings.MP_CLIENT_ID,
        "client_secret": settings.MP_CLIENT_SECRET,
        "grant_type": "refresh_token",
        "refresh_token": tienda.mp_refresh_token,
    }

    response = requests.post("https://api.mercadopago.com/oauth/token", data=data)
    result = response.json()

    # Guardar nuevos valores
    tienda.mp_access_token = result["access_token"]
    tienda.mp_refresh_token = result.get("refresh_token")
    tienda.mp_expires_at = timezone.now() + timedelta(seconds=result["expires_in"])
    tienda.save()

    return tienda.mp_access_token

def crear_preferencia(order):
    tienda = order.tienda
    token = refresh_mp_token(tienda)

    url = "https://api.mercadopago.com/checkout/preferences"

    headers = {"Authorization": f"Bearer {token}"}

    items = [
        {
            "title": i.producto.nombre,
            "quantity": i.cantidad,
            "unit_price": float(i.precio_unitario),
        } for i in order.items.all()
    ]

    body = {
        "items": items,
        "application_fee": 0,  # comisión marketplace
        "back_urls": {
            "success": "http://127.0.0.1:8000/ShoppingCart/pago/exitoso/",
            "failure": "http://127.0.0.1:8000/ShoppingCart/pago/fallido/",
        },
        "auto_return": "approved",
    }

    response = requests.post(url, headers=headers, json=body)
    return response.json()


@login_required
def tienda_config_mp(request):
    tienda = request.user.storeprofile  # usuario → tienda

    if request.method == "POST":
        tienda.mp_public_key_test = request.POST.get("mp_public_key_test")
        tienda.mp_access_token_test = request.POST.get("mp_access_token_test")
        tienda.mp_public_key_prod = request.POST.get("mp_public_key_prod")
        tienda.mp_access_token_prod = request.POST.get("mp_access_token_prod")
        tienda.save()

        messages.success(request, "Credenciales de MercadoPago guardadas correctamente.")
        return redirect("ShoppingCart:tienda_config_mp")

    return render(request, "tienda_config_mp.html", {
        "tienda": tienda
    })

def checkout_success(request):
    return render(request, "checkout_success.html")

def checkout_failure(request):
    return render(request, "checkout_failure.html")

def checkout_pending(request):
    return render(request, "checkout_pending.html")
