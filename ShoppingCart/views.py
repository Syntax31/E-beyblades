from django.shortcuts import render

# Create your views here.
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from Store.models import Product
from .models import ShoppingCart, CartItem

from django.contrib import messages

from django.db.models import Q
from django.utils import timezone
from MarketplaceAdmin.models import AdminUser

def admin_historial_reclamos(request):

    # -----------------------------
    # Validación de sesión admin
    # -----------------------------
    admin_id = request.session.get("admin_id")
    if not admin_id:
        return redirect("MarketplaceAdmin:login")

    admin_user = AdminUser.objects.filter(id=admin_id).first()
    if not admin_user:
        return redirect("MarketplaceAdmin:login")

    # -----------------------------
    # Base queryset
    # -----------------------------
    reclamos = Dispute.objects.select_related("order", "creado_por").order_by("-fecha_creacion")

    # -----------------------------
    # Búsqueda (ID orden o usuario)
    # -----------------------------
    q = request.GET.get("q")
    if q:
        reclamos = reclamos.filter(
            Q(id__icontains=q) |
            Q(order__id__icontains=q) |
            Q(creado_por__username__icontains=q)
        )

    # -----------------------------
    # Filtrar por estado
    # -----------------------------
    estado = request.GET.get("estado")
    if estado and estado != "todos":
        reclamos = reclamos.filter(estado=estado)

    # -----------------------------
    # Filtrar por fecha
    # -----------------------------
    filtro_fecha = request.GET.get("fecha")
    hoy = timezone.now().date()

    if filtro_fecha == "hoy":
        reclamos = reclamos.filter(fecha_creacion__date=hoy)
    elif filtro_fecha == "ultimos7":
        reclamos = reclamos.filter(fecha_creacion__gte=timezone.now()-timezone.timedelta(days=7))
    elif filtro_fecha == "mes":
        reclamos = reclamos.filter(
            fecha_creacion__year=hoy.year,
            fecha_creacion__month=hoy.month
        )

    # -----------------------------
    # Render
    # -----------------------------
    return render(request, "admin_historial_reclamos.html", {
        "admin": admin_user,
        "reclamos": reclamos,
        "q": q,
        "estado": estado,
        "filtro_fecha": filtro_fecha,
    })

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

    if request.method == "POST":
        metodo_entrega = request.POST.get("metodo_entrega")
        direccion_envio = request.POST.get("direccion_envio", "")
        referencias_envio = request.POST.get("referencias_envio", "")

        if metodo_entrega not in ["delivery", "retiro"]:
            messages.error(request, "Debes seleccionar un método de entrega.")
            return redirect("ShoppingCart:checkout")

        if metodo_entrega == "delivery" and not direccion_envio:
            messages.error(request, "Debes ingresar una dirección de envío.")
            return redirect("ShoppingCart:checkout")

        costo_envio = costo_envio_base if metodo_entrega == "delivery" else 0

        # 👉 Guardamos datos en sesión, NO creamos Order
        request.session["checkout_data"] = {
            "metodo_entrega": metodo_entrega,
            "direccion_envio": direccion_envio,
            "referencias_envio": referencias_envio,
            "costo_envio": float(costo_envio),
        }

        return redirect("ShoppingCart:checkout_pago")

    # GET → solo mostrar resumen
    total_final = subtotal + costo_envio_base  # aproximado solo para mostrar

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

from django.views.decorators.csrf import csrf_exempt
import mercadopago
from django.http import HttpResponse


from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse, HttpResponseBadRequest
from django.conf import settings
import json, requests

from .models import ShoppingCart, CartItem, Order, OrderItem
from Store.models import Product

@csrf_exempt
def mp_webhook(request):
    print("🔥 WEBHOOK RECIBIDO:", request.body)

    if request.method != "POST":
        return HttpResponse(status=405)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except:
        print("❌ Payload inválido")
        return HttpResponseBadRequest()

    topic = payload.get("topic")
    print("🔎 TOPIC:", topic)

    # ==========================
    # CASO 1: PAYMENT
    # ==========================
    if topic == "payment":
        payment_id = payload.get("id") or payload.get("data", {}).get("id")
        return procesar_pago(payment_id)

    # ==========================
    # CASO 2: MERCHANT ORDER
    # ==========================
    if topic == "merchant_order":
        merchant_order_id = payload.get("id") or payload.get("resource", "").split("/")[-1]
        print("🔎 Merchant Order ID:", merchant_order_id)
        return procesar_merchant_order(merchant_order_id)

    print("⚠ TOPIC no reconocido:", topic)
    return HttpResponse(status=200)


def procesar_merchant_order(merchant_order_id):
    print("📦 Procesando merchant_order:", merchant_order_id)

    url = f"https://api.mercadopago.com/merchant_orders/{merchant_order_id}"
    headers = {"Authorization": f"Bearer {settings.MP_PLATFORM_ACCESS_TOKEN}"}

    resp = requests.get(url, headers=headers)
    data = resp.json()

    print("🔎 MERCHANT ORDER DATA:", json.dumps(data, indent=4))

    payments = data.get("payments", [])
    if not payments:
        print("⚠ La merchant order no tiene pagos todavía.")
        return HttpResponse(status=200)

    approved_payment = None
    for p in payments:
        if p["status"] == "approved":
            approved_payment = p
            break

    if not approved_payment:
        print("⚠ No hay pagos aprobados")
        return HttpResponse(status=200)

    payment_id = approved_payment["id"]
    print("💰 Payment aprobado:", payment_id)

    return procesar_pago(payment_id)


def procesar_pago(payment_id):
    print("💰 Procesando pago:", payment_id)

    url = f"https://api.mercadopago.com/v1/payments/{payment_id}"
    headers = {"Authorization": f"Bearer {settings.MP_PLATFORM_ACCESS_TOKEN}"}
    resp = requests.get(url, headers=headers).json()

    print("🔎 PAGO COMPLETO:", json.dumps(resp, indent=4))

    if resp.get("error"):
        print("⚠ Error en pago")
        return HttpResponse(status=200)

    if resp.get("status") != "approved":
        print("⚠ Pago no aprobado")
        return HttpResponse(status=200)

    external_ref = resp.get("external_reference")
    if not external_ref:
        print("⚠ SIN external_reference")
        return HttpResponse(status=200)

    # Evitar duplicados
    if Order.objects.filter(external_reference=external_ref).exists():
        print("⚠ Orden ya existe")
        return HttpResponse(status=200)

    # METADATA DEL CHECKOUT
    metadata = resp.get("metadata", {})
    carrito_id = metadata.get("carrito_id")
    metodo_entrega = metadata.get("metodo_entrega")
    direccion_envio = metadata.get("direccion_envio", "")
    referencias_envio = metadata.get("referencias_envio", "")
    costo_envio = metadata.get("costo_envio", 0)

    print("📦 METADATA:", metadata)

    # Obtener carrito
    try:
        carrito = ShoppingCart.objects.get(id=carrito_id)
    except ShoppingCart.DoesNotExist:
        print("⚠ Carrito no existe")
        return HttpResponse(status=200)

    items = CartItem.objects.filter(carrito=carrito).select_related("producto")
    if not items.exists():
        print("⚠ Carrito vacío")
        return HttpResponse(status=200)

    # Datos básicos
    tienda = items.first().producto.tienda
    subtotal = sum(item.subtotal() for item in items)
    total_final = subtotal + costo_envio

    # 👈 AQUI ESTÁ EL CAMBIO IMPORTANTE
    orden = Order.objects.create(
        user=carrito.user,
        tienda=tienda,
        subtotal=subtotal,
        costo_envio=costo_envio,
        total=total_final,
        metodo_entrega=metodo_entrega,
        direccion_envio=direccion_envio,
        referencias_envio=referencias_envio,

        estado="paid",              # ← CORREGIDO
        external_reference=external_ref,
        mp_payment_id=str(payment_id)
    )

    # Items
    for it in items:
        OrderItem.objects.create(
            orden=orden,
            producto=it.producto,
            cantidad=it.cantidad,
            precio_unitario=it.producto.precio,
            subtotal=it.subtotal(),
        )

        if hasattr(it.producto, "stock"):
            it.producto.stock = max(0, it.producto.stock - it.cantidad)
            it.producto.save()

    items.delete()
    carrito.delete()

    print("✅ ORDEN CREADA:", orden.id)
    return HttpResponse(status=200)


def procesar_merchant_order(merchant_order_id):
    print("📦 Procesando merchant_order:", merchant_order_id)

    url = f"https://api.mercadopago.com/merchant_orders/{merchant_order_id}"
    headers = {"Authorization": f"Bearer {settings.MP_PLATFORM_ACCESS_TOKEN}"}

    resp = requests.get(url, headers=headers)
    data = resp.json()

    print("🔎 MERCHANT ORDER DATA:", json.dumps(data, indent=4))

    # 1) verificar pagos dentro de merchant order
    payments = data.get("payments", [])
    if not payments:
        print("⚠ La merchant order no tiene pagos todavía.")
        return HttpResponse(status=200)

    # 2) obtener el payment aprobado
    approved_payment = None
    for p in payments:
        if p["status"] == "approved":
            approved_payment = p
            break

    if not approved_payment:
        print("⚠ No hay pagos aprobados")
        return HttpResponse(status=200)

    payment_id = approved_payment["id"]
    print("💰 Payment aprobado:", payment_id)

    # procesar como si fuera payment
    return procesar_pago(payment_id)

def procesar_pago(payment_id):
    print("💰 Procesando pago:", payment_id)

    # 1. Obtenemos el pago completo desde MP
    url = f"https://api.mercadopago.com/v1/payments/{payment_id}"
    headers = {"Authorization": f"Bearer {settings.MP_PLATFORM_ACCESS_TOKEN}"}
    resp = requests.get(url, headers=headers).json()

    print("🔎 PAGO COMPLETO:", json.dumps(resp, indent=4))

    if resp.get("error"):
        print("⚠ Pago no aprobado")
        return HttpResponse(status=200)

    if resp.get("status") != "approved":
        print("⚠ Pago no está aprobado")
        return HttpResponse(status=200)

    external_ref = resp.get("external_reference")
    if not external_ref:
        print("⚠ SIN external_reference")
        return HttpResponse(status=200)

    # Evitar duplicados
    if Order.objects.filter(external_reference=external_ref).exists():
        print("⚠ Orden ya existe, skip")
        return HttpResponse(status=200)

    # 2. EXTRAER METADATA (viene del checkout)
    metadata = resp.get("metadata", {})
    carrito_id = metadata.get("carrito_id")
    metodo_entrega = metadata.get("metodo_entrega")
    direccion_envio = metadata.get("direccion_envio", "")
    referencias_envio = metadata.get("referencias_envio", "")
    costo_envio = metadata.get("costo_envio", 0)

    print("📦 METADATA:", metadata)

    # 3. Obtener el carrito real
    try:
        carrito = ShoppingCart.objects.get(id=carrito_id)
    except ShoppingCart.DoesNotExist:
        print("⚠ Carrito no existe")
        return HttpResponse(status=200)

    items = CartItem.objects.filter(carrito=carrito).select_related("producto")
    if not items.exists():
        print("⚠ Carrito sin items")
        return HttpResponse(status=200)

    # 4. Datos básicos
    tienda = items.first().producto.tienda
    subtotal = sum(item.subtotal() for item in items)
    total_final = subtotal + costo_envio

    # 5. Crear la orden completa
    orden = Order.objects.create(
        user=carrito.user,
        tienda=tienda,
        subtotal=subtotal,
        costo_envio=costo_envio,
        total=total_final,
        metodo_entrega=metodo_entrega,
        direccion_envio=direccion_envio,
        referencias_envio=referencias_envio,
        estado="paid",
        external_reference=external_ref,
        mp_payment_id=str(payment_id)
    )

    # 6. Items de la orden
    for it in items:
        OrderItem.objects.create(
            orden=orden,
            producto=it.producto,
            cantidad=it.cantidad,
            precio_unitario=it.producto.precio,
            subtotal=it.subtotal()
        )

        # Reducir stock
        if hasattr(it.producto, "stock") and it.producto.stock is not None:
            it.producto.stock = max(0, it.producto.stock - it.cantidad)
            it.producto.save()

    # 7. Limpiar carrito
    items.delete()
    carrito.delete()

    print("✅ ORDEN CREADA:", orden.id)
    return HttpResponse(status=200)




def pago_success(request):
    status = request.GET.get("status")
    external_reference = request.GET.get("external_reference")
    payment_id = request.GET.get("payment_id")

    context = {
        "status": status,
        "external_reference": external_reference,
        "payment_id": payment_id,
    }

    return render(request, "pago_success.html", context)



@login_required
def checkout_pago(request):
    carrito = get_object_or_404(ShoppingCart, user=request.user)
    items = carrito.items.select_related("producto")

    if not items.exists():
        messages.error(request, "Tu carrito está vacío.")
        return redirect("ShoppingCart:ver_carrito")

    checkout_data = request.session.get("checkout_data")
    if not checkout_data:
        messages.error(request, "Debes completar el checkout antes de pagar.")
        return redirect("ShoppingCart:checkout")

    tienda = items.first().producto.tienda

    if not tienda.mp_connected:
        messages.error(request, "La tienda no tiene MercadoPago configurado.")
        return redirect("ShoppingCart:ver_carrito")

    from .mercadopago_utils import crear_pago_mp

    # 👉 ahora pasamos carrito, NO order
    url_pago = crear_pago_mp(tienda, carrito, checkout_data)

    return redirect(url_pago)


from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

@login_required
def detalle_orden_tienda(request, order_id):
    orden = get_object_or_404(Order, id=order_id, tienda__user=request.user)

    disputa = getattr(orden, "dispute", None)

    ya_apelo = False
    puede_apelar = False

    if disputa:
        ya_apelo = disputa.appeals.filter(usuario=request.user).exists()

        if disputa.creado_por != request.user and not ya_apelo:
            puede_apelar = True

    return render(request, "detalle_orden_tienda.html", {
        "orden": orden,
        "disputa": disputa,
        "ya_apelo": ya_apelo,
        "puede_apelar": puede_apelar,
    })



from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from ShoppingCart.models import Order
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Q  
from .models import Order 



@login_required
def ordenes_tienda(request):
    tienda = request.user.storeprofile 
    
    # 1. QuerySet Base: Traer todas las órdenes de la tienda
    ordenes = Order.objects.filter(tienda=tienda).order_by("-fecha_creacion")

    # 2. Capturar parámetros de la URL
    query = request.GET.get('q')      # Lo que escriben en el buscador
    estado = request.GET.get('estado') # El click en los tabs (paid, shipped, etc.)

    # 3. Lógica del Filtro de Estado
    if estado:
        # Filtramos por el campo exacto de estado
        ordenes = ordenes.filter(estado=estado)

    # 4. Lógica del Buscador
    if query:
        # Si el usuario escribe un número, buscamos por ID exacto O por nombre de usuario
        if query.isdigit():
            ordenes = ordenes.filter(
                Q(id=query) | 
                Q(user__username__icontains=query)
            )
        else:
            # Si es texto, buscamos similitudes en el nombre del usuario
            ordenes = ordenes.filter(user__username__icontains=query)

    context = {
        "ordenes": ordenes,
        # Pasamos estos valores al template para mantener el estado visual (opcional pero recomendado)
        "current_estado": estado, 
        "current_query": query
    }

    return render(request, "ordenes_tienda.html", context)

@login_required
def aceptar_orden(request, order_id):
    tienda = request.user.storeprofile
    orden = get_object_or_404(Order, id=order_id, tienda=tienda)

    if orden.estado != "paid":
        messages.error(request, "Esta orden no puede ser aceptada.")
        return redirect("ShoppingCart:detalle_orden_tienda", order_id=order_id)

    orden.estado = "processing"
    orden.save()

    messages.success(request, "Orden aceptada. Ahora puedes prepararla.")
    return redirect("ShoppingCart:detalle_orden_tienda", order_id=order_id)

@login_required
def marcar_enviado(request, order_id):
    tienda = request.user.storeprofile
    orden = get_object_or_404(Order, id=order_id, tienda=tienda)

    if orden.estado != "processing":
        messages.error(request, "La orden no está lista para enviarse.")
        return redirect("ShoppingCart:detalle_orden_tienda", order_id=order_id)

    orden.estado = "shipped"
    orden.save()

    messages.success(request, "Orden marcada como enviada.")
    return redirect("ShoppingCart:detalle_orden_tienda", order_id=order_id)

@login_required
def marcar_entregada(request, order_id):
    tienda = request.user.storeprofile
    orden = get_object_or_404(Order, id=order_id, tienda=tienda)

    if orden.estado != "shipped":
        messages.error(request, "La orden aún no está en camino.")
        return redirect("ShoppingCart:detalle_orden_tienda", order_id=order_id)

    orden.estado = "delivered"
    orden.save()

    messages.success(request, "Orden marcada como entregada.")
    return redirect("ShoppingCart:detalle_orden_tienda", order_id=order_id)

@login_required
def rechazar_orden(request, order_id):
    tienda = request.user.storeprofile
    orden = get_object_or_404(Order, id=order_id, tienda=tienda)

    orden.estado = "rechazada"
    orden.save()

    messages.error(request, "Orden rechazada.")
    return redirect("ShoppingCart:detalle_orden_tienda", order_id=order_id)


from django.utils import timezone
from ShoppingCart.mp_payour import liberar_fondos

@login_required
def confirmar_entrega_usuario(request, order_id):
    orden = get_object_or_404(Order, id=order_id, user=request.user)

    if orden.estado != "delivered":
        messages.error(request, "La orden aún no puede marcarse como recibida.")
        return redirect("mis_ordenes")

    # Cambiar estado final
    orden.estado = "completed"

    # Si aún no se liberaron fondos internamente
    if not orden.fondos_liberados:
        tienda = orden.tienda

        # Sumamos el saldo pendiente
        tienda.saldo_pendiente += orden.total
        tienda.save()

        # Marcamos como liberados
        orden.fondos_liberados = False  # sigue en espera
        orden.fecha_liberacion = None   # aún sin liberar

    orden.save()

    messages.success(request, "¡Gracias! Hemos confirmado la entrega del pedido.")
    return redirect("User:mis_ordenes")

@login_required
def saldo_tienda(request):
    tienda = request.user.storeprofile

    ordenes = Order.objects.filter(
        tienda=tienda,
        fondos_liberados=True
    ).order_by("-fecha_liberacion")

    return render(request, "saldo.html", {
        "tienda": tienda,
        "ordenes": ordenes
    })



def progreso(self):
    estados = ["paid", "processing", "shipped", "delivered", "received"]
    return estados.index(self.estado) + 1 if self.estado in estados else 1

from django import forms
from Store.models import StoreProfile
from .forms import StoreMPConfigForm
@login_required
def configurar_mp(request):
    tienda = StoreProfile.objects.get(user=request.user)

    if request.method == "POST":
        form = StoreMPConfigForm(request.POST, instance=tienda)
        if form.is_valid():
            form.save()
            tienda.mp_connected = True
            tienda.save()

            messages.success(request, "Mercado Pago configurado correctamente.")
            return redirect("User:dashboard_tienda")
    else:
        form = StoreMPConfigForm(instance=tienda)

    return render(request, "configurar_mp.html", {"form": form})



from django import forms
from Store.models import StoreProfile
from django.contrib.auth.decorators import login_required


import mercadopago

def crear_preferencia_mp(tienda, order):
    sdk = mercadopago.SDK(tienda.mp_access_token)

    items = []
    for item in order.items.all():
        items.append({
            "title": item.producto.nombre,
            "quantity": int(item.cantidad),
            "unit_price": float(item.precio_unitario),
            "currency_id": "CLP"
        })

    preference_data = {
        "items": items,
        "external_reference": str(order.id),
        "back_urls": {
            "success": "https://TU_DOMINIO/ShoppingCart/pago/success/",
            "failure": "https://TU_DOMINIO/ShoppingCart/pago/failure/",
            "pending": "https://TU_DOMINIO/ShoppingCart/pago/pending/",
        },
        "auto_return": "approved",
        "notification_url": "https://TU_DOMINIO/ShoppingCart/webhook/",
    }

    preference = sdk.preference().create(preference_data)

    return preference["response"]["init_point"]




#####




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

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Order, DisputeAppeal
from django.http import HttpResponseForbidden
from .models import Dispute
#reclamos
@login_required
def crear_reclamo(request, order_id):
    orden = get_object_or_404(Order, id=order_id)

    # solo comprador o tienda pueden abrirlo
    if request.user != orden.user and request.user != orden.tienda.user:
        return HttpResponseForbidden("No puedes reclamar esta orden.")

    # si ya tiene reclamo → redirigir
    if hasattr(orden, "dispute"):
        messages.error(request, "Esta orden ya tiene un reclamo abierto.")

        # redirigir según quién es
        if request.user == orden.user:
            return redirect("User:detalle_orden_usuario", order_id=order_id)
        else:
            return redirect("ShoppingCart:detalle_orden_tienda", order_id=order_id)

    if request.method == "POST":
        motivo = request.POST.get("motivo")
        evidencia = request.FILES.get("evidencia")

        disputa = Dispute.objects.create(
            order=orden,
            creado_por=request.user,
            motivo=motivo,
            evidencia=evidencia
        )

        orden.estado = "dispute"
        orden.save()

        messages.success(request, "Reclamo enviado correctamente. Un administrador revisará el caso.")

        # redirigir según quién es
        if request.user == orden.user:
            return redirect("User:detalle_orden_usuario", order_id=order_id)
        else:
            return redirect("ShoppingCart:detalle_orden_tienda", order_id=order_id)

    return render(request, "crear_reclamo.html", {"orden": orden})

@login_required
def crear_apelacion(request, dispute_id):
    disputa = get_object_or_404(Dispute, id=dispute_id)

    # No permitir apelar a quien creó el reclamo
    if disputa.creado_por == request.user:
        return HttpResponseForbidden("No puedes apelar tu propio reclamo.")

    # Solo comprador o vendedor involucrado pueden apelar
    if request.user != disputa.order.user and request.user != disputa.order.tienda.user:
        return HttpResponseForbidden("No tienes permiso para apelar este reclamo.")

    if request.method == "POST":
        comentario = request.POST.get("comentario")
        evidencia = request.FILES.get("evidencia")

        DisputeAppeal.objects.create(
            dispute=disputa,
            usuario=request.user,
            comentario=comentario,
            evidencia=evidencia
        )

        messages.success(request, "Tu apelación fue enviada correctamente.")
        return redirect("MarketplaceAdmin:detalle_disputa", dispute_id=disputa.id)

    return render(request, "crear_apelacion.html", {"disputa": disputa})


@login_required
def apelar_reclamo(request, dispute_id):
    disputa = get_object_or_404(Dispute, id=dispute_id)

    # --- Reglas ---
    # Solo puede apelar quien NO creó el reclamo
    if request.user == disputa.creado_por:
        return HttpResponseForbidden("No puedes apelar tu propio reclamo.")

    # Solo 1 apelación por usuario
    if disputa.appeals.filter(usuario=request.user).exists():
        messages.error(request, "Ya enviaste una apelación para este reclamo.")
        return redirect("User:detalle_orden_usuario", order_id=disputa.order.id)

    if request.method == "POST":
        comentario = request.POST.get("comentario")
        evidencia = request.FILES.get("evidencia")

        DisputeAppeal.objects.create(
            dispute=disputa,
            usuario=request.user,
            comentario=comentario,
            evidencia=evidencia
        )

        # Cambiar estado → ahora esperando al admin
        disputa.estado = "waiting_admin"
        disputa.save()

        messages.success(request, "Tu apelación ha sido enviada al administrador.")
        return redirect("User:detalle_orden_usuario", order_id=disputa.order.id)

    return render(request, "apelar_reclamo.html", {"d": disputa})


import io
from django.http import FileResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Order
from decimal import Decimal


@login_required
def descargar_comprobante(request, order_id):
    orden = get_object_or_404(Order, id=order_id, user=request.user)

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)

    # --- Estilos ---
    titulo_color = HexColor("#6c2bd9")
    texto_color = HexColor("#222222")

    pdf.setTitle(f"Comprobante Orden #{orden.id}")

    # --- Encabezado ---
    pdf.setFont("Helvetica-Bold", 18)
    pdf.setFillColor(titulo_color)
    pdf.drawString(30, 760, f"Comprobante de Compra - Orden #{orden.id}")

    pdf.setFillColor(texto_color)
    pdf.setFont("Helvetica", 12)
    pdf.drawString(30, 740, f"Fecha: {orden.fecha_creacion.strftime('%d/%m/%Y %H:%M')}")

    # --- Datos del comprador ---
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(30, 710, "Datos del comprador:")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(40, 690, f"Usuario: {orden.user.username}")
    pdf.drawString(40, 675, f"Email: {orden.user.email}")

    # --- Datos de la tienda ---
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(30, 645, "Tienda:")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(40, 625, f"{orden.tienda.nombre_tienda}")
    pdf.drawString(40, 610, f"Correo: {orden.tienda.email}")

    # --- Productos ---
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(30, 580, "Productos:")

    y = 560
    pdf.setFont("Helvetica", 12)

    for item in orden.items.all():
        pdf.drawString(40, y, f"{item.producto.nombre} (x{item.cantidad}) - ${item.subtotal}")
        y -= 20
        if y < 80:  # Salto de página si se acaba el espacio
            pdf.showPage()
            y = 750
            pdf.setFont("Helvetica", 12)

    # --- Totales ---
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(30, y - 10, "Totales:")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(40, y - 30, f"Subtotal: ${orden.subtotal}")
    pdf.drawString(40, y - 50, f"Envío: ${orden.costo_envio}")
    pdf.drawString(40, y - 70, f"Total pagado: ${orden.total}")

    # --- Información de pago ---
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(30, y - 110, "Información de pago:")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(40, y - 130, f"MP Payment ID: {orden.mp_payment_id or 'N/A'}")
    pdf.drawString(40, y - 150, f"Referencia externa: {orden.external_reference or 'N/A'}")

    # Finalizar PDF
    pdf.showPage()
    pdf.save()

    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename=f"comprobante_orden_{orden.id}.pdf")

@login_required
def rechazar_orden(request, order_id):
    orden = get_object_or_404(Order, id=order_id)

    # Solo el dueño de la tienda puede rechazar
    if request.user != orden.tienda.user:
        return HttpResponseForbidden("No puedes rechazar esta orden.")

    if orden.estado != "paid":
        messages.error(request, "Solo puedes rechazar órdenes recién pagadas.")
        return redirect("ShoppingCart:ordenes_tienda")

    # Cambiar estado
    orden.estado = "rejected"
    orden.save()

    # Refund simulado → si usas MercadoPago, aquí debes integrar refund real
    messages.success(request, "La orden fue rechazada y se notificó al comprador.")

    return redirect("ShoppingCart:ordenes_tienda")


@login_required
def marcar_listo_retiro(request, order_id):
    orden = get_object_or_404(Order, id=order_id, tienda__user=request.user)

    if orden.estado != "processing":
        messages.error(request, "No puedes marcar esta orden como lista para retiro.")
        return redirect("ShoppingCart:detalle_orden_tienda", order_id=order_id)

    orden.estado = "ready_pickup"
    orden.save()

    messages.success(request, "La orden fue marcada como LISTA PARA RETIRAR.")
    return redirect("ShoppingCart:detalle_orden_tienda", order_id=order_id)


@login_required
def marcar_entregado_retiro(request, order_id):
    orden = get_object_or_404(Order, id=order_id, tienda__user=request.user)

    # Solo permitir si la orden está lista para retirar
    if orden.metodo_entrega == "retiro" and orden.estado == "ready_pickup":
        orden.estado = "delivered"
        orden.save()
        messages.success(request, "La orden ha sido marcada como entregada.")
    else:
        messages.error(request, "No puedes marcar esta orden como entregada.")

    return redirect("ShoppingCart:detalle_orden_tienda", order_id=order_id)

@login_required
def confirmar_retiro(request, order_id):
    orden = get_object_or_404(Order, id=order_id, user=request.user)

    if orden.estado != "ready_pickup":
        messages.error(request, "Esta orden aún no está lista para retiro.")
        return redirect("User:detalle_orden_usuario", order_id=order_id)

    orden.estado = "delivered"
    orden.save()

    messages.success(request, "Confirmaste que retiraste el producto correctamente.")
    return redirect("User:detalle_orden_usuario", order_id=order_id)
