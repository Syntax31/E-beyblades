from django.shortcuts import render

# Create your views here.
from django.contrib.auth.decorators import login_required
from ShoppingCart.models import Order
from User.models import StoreProfile
from django.db.models import Sum
from django.http import HttpResponseForbidden


from django.shortcuts import render, redirect
from django.contrib import messages
from .models import AdminUser
from django.http import HttpResponseForbidden


def admin_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        try:
            admin = AdminUser.objects.get(username=username)
        except AdminUser.DoesNotExist:
            messages.error(request, "Usuario no encontrado.")
            return redirect("MarketplaceAdmin:login")

        if not admin.check_password(password):
            messages.error(request, "Contraseña incorrecta.")
            return redirect("MarketplaceAdmin:login")

        # guardar sesión personalizada
        request.session["admin_id"] = admin.id
        return redirect("MarketplaceAdmin:dashboard")

    return render(request, "admin_login.html")

def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.session.get("admin_id"):
            return redirect("MarketplaceAdmin:login")
        return view_func(request, *args, **kwargs)
    return wrapper

from django.db.models import Sum
from ShoppingCart.models import Order
from Store.models import StoreProfile
from django.shortcuts import render, redirect
from django.http import HttpResponseForbidden
from django.db.models import Sum
from MarketplaceAdmin.models import AdminUser
from Store.models import StoreProfile
from ShoppingCart.models import Order

@admin_required
def admin_dashboard(request):
    admin_id = request.session.get("admin_id")

    if not admin_id:
        return redirect("MarketplaceAdmin:login")

    # Obtén el admin real
    admin_user = AdminUser.objects.get(id=admin_id)

    total_ordenes = Order.objects.count()
    total_ventas = Order.objects.aggregate(total=Sum("total"))["total"] or 0
    saldo_retenido = StoreProfile.objects.aggregate(total=Sum("saldo_pendiente"))["total"] or 0
    saldo_pagado = StoreProfile.objects.aggregate(total=Sum("saldo_pagado"))["total"] or 0

    tiendas = StoreProfile.objects.all()

    return render(request, "dashboardad.html", {
        "total_ordenes": total_ordenes,
        "total_ventas": total_ventas,
        "saldo_retenido": saldo_retenido,
        "saldo_pagado": saldo_pagado,
        "tiendas": tiendas,
        "admin": admin_user,
    })

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import HttpResponseForbidden
from User.models import StoreProfile
from django.db.models import Sum

from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.utils import timezone

from ShoppingCart.models import Order
from Store.models import StoreProfile




@admin_required
def admin_pagos_pendientes(request):
    ordenes = Order.objects.filter(
        estado="completed",
        fondos_liberados=False
    ).order_by("-fecha_creacion")

    return render(request, "admin_pagos_pendientes.html", {
        "ordenes": ordenes
    })
    
from django.conf import settings

def agregar_fondos_integrador(monto):
    settings.MARKETPLACE_BALANCE["integrador"] += float(monto)

def descontar_fondos_integrador(monto):
    if settings.MARKETPLACE_BALANCE["integrador"] < float(monto):
        return False
    settings.MARKETPLACE_BALANCE["integrador"] -= float(monto)
    return True

def saldo_integrador():
    return settings.MARKETPLACE_BALANCE["integrador"]


@admin_required
def liberar_fondos_admin(request, order_id):
    orden = get_object_or_404(Order, id=order_id, estado="completed")

    if orden.fondos_liberados:
        messages.error(request, "Los fondos de esta orden ya fueron liberados.")
        return redirect("MarketplaceAdmin:admin_pagos_pendientes")

    tienda = orden.tienda

    # Actualizamos contabilidad interna (simulación)
    tienda.saldo_pendiente -= orden.total
    tienda.saldo_pagado += orden.total
    tienda.save()

    orden.fondos_liberados = True
    orden.fecha_liberacion = timezone.now()
    orden.save()

    messages.success(request, f"Fondos de la orden #{orden.id} liberados correctamente (simulación test).")
    return redirect("MarketplaceAdmin:admin_pagos_pendientes")

from django.db import models
from Store.models import StoreProfile

class LogFinanciero(models.Model):
    tienda = models.ForeignKey(StoreProfile, on_delete=models.CASCADE)
    orden = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True)
    monto = models.DecimalField(max_digits=12, decimal_places=2)
    tipo = models.CharField(max_length=50)  # "liberacion", "bloqueo", "desbloqueo"
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.tipo} - {self.monto} - {self.fecha}"





from django.db import models
from Store.models import StoreProfile

class MovimientoFinanciero(models.Model):
    TIPO = [
        ("pago_tienda", "Pago a tienda"),
        ("ajuste", "Ajuste contable"),
    ]

    tienda = models.ForeignKey(StoreProfile, on_delete=models.CASCADE)
    order_id = models.IntegerField(null=True, blank=True)
    monto = models.DecimalField(max_digits=12, decimal_places=2)
    tipo = models.CharField(max_length=20, choices=TIPO)
    fecha = models.DateTimeField(auto_now_add=True)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return f"{self.tipo} - ${self.monto} - {self.tienda.nombre_tienda}"

import requests
from django.conf import settings

def generar_card_token_test():
    url = "https://api.mercadopago.com/v1/card_tokens"
    headers = {
        "Authorization": f"Bearer {settings.MP_PLATFORM_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "card_number": "4509953566233704",
        "expiration_month": 11,
        "expiration_year": 2025,
        "security_code": "123",
        "cardholder": {
            "name": "APRO"
        }
    }

    r = requests.post(url, json=payload, headers=headers)
    data = r.json()

    if "id" not in data:
        raise Exception(f"Error generando card_token: {data}")

    return data["id"]

def pagar_a_tienda_mp(orden):
    tienda = orden.tienda
    monto = float(orden.total)

    # 1) Crear card token de test
    card_token = generar_card_token_test()

    url = "https://api.mercadopago.com/v1/payments"
    headers = {
        "Authorization": f"Bearer {settings.MP_PLATFORM_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "transaction_amount": monto,
        "token": card_token,
        "description": f"Pago a tienda {tienda.nombre_tienda} por orden {orden.id}",
        "installments": 1,
        "payment_method_id": "visa",
        "payer": {
            "email": "test_user_123@testuser.com"
        },
        "collector_id": tienda.mp_collector_id,
        "external_reference": str(orden.id)
    }

    r = requests.post(url, json=payload, headers=headers)
    data = r.json()

    if data.get("status") != "approved":
        raise Exception(f"Error al pagar a tienda: {data}")

    return data

@admin_required
def historial_pagos(request):
    ordenes = Order.objects.filter(
        fondos_liberados=True
    ).order_by("-fecha_liberacion")

    return render(request, "admin_historial_pagos.html", {
        "ordenes": ordenes
    })

import io
from decimal import Decimal
from django.http import HttpResponse
from django.db.models import Sum

import matplotlib
matplotlib.use("Agg")  # Para que funcione sin entorno gráfico
import matplotlib.pyplot as plt

from ShoppingCart.models import Order
from User.models import StoreProfile



@admin_required
def ver_tienda_admin(request, store_id):
    tienda = get_object_or_404(StoreProfile, id=store_id)

    # Métricas
    total_productos = tienda.productos.count()
    total_ordenes = Order.objects.filter(tienda=tienda).count()

    ventas_totales = (
        Order.objects.filter(
            tienda=tienda,
            estado__in=["paid", "processing", "shipped", "delivered", "received", "completed"]
        ).aggregate(total=Sum("total"))["total"] or 0
    )

    ventas_mes = (
        Order.objects.filter(
            tienda=tienda,
            fecha_creacion__year=timezone.now().year,
            fecha_creacion__month=timezone.now().month
        ).aggregate(total=Sum("total"))["total"] or 0
    )

    # Seguidores y visitas
    seguidores = tienda.seguidores.count()
    visitas = tienda.visitas.count()

    # Últimas órdenes
    ultimas_ordenes = (
        Order.objects.filter(tienda=tienda)
        .order_by("-fecha_creacion")[:10]
    )

    # Productos
    productos = tienda.productos.all()

    return render(request, "admin_ver_tienda.html", {
        "tienda": tienda,
        "total_productos": total_productos,
        "total_ordenes": total_ordenes,
        "ventas_totales": ventas_totales,
        "ventas_mes": ventas_mes,
        "seguidores": seguidores,
        "visitas": visitas,
        "ultimas_ordenes": ultimas_ordenes,
        "productos": productos,
    })

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from django.http import HttpResponse

@admin_required
def reporte_tienda_pdf(request, store_id):
    tienda = get_object_or_404(StoreProfile, id=store_id)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="Reporte_{tienda.nombre_tienda}.pdf"'
    
    

    p = canvas.Canvas(response, pagesize=letter)
    p.setFont("Helvetica-Bold", 18)
    p.drawString(50, 750, f"Reporte de tienda: {tienda.nombre_tienda}")

    p.setFont("Helvetica", 12)
    y = 710
    p.drawString(50, y, f"Email dueño: {tienda.user.email}")

    y -= 20
    p.drawString(50, y, f"Saldo pendiente: ${tienda.saldo_pendiente}")
    y -= 20
    p.drawString(50, y, f"Saldo pagado: ${tienda.saldo_pagado}")

    y -= 40
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, "Últimas 10 órdenes")

    p.setFont("Helvetica", 12)
    y -= 30

    ordenes = (
        Order.objects.filter(tienda=tienda)
        .order_by("-fecha_creacion")[:10]
    )

    for o in ordenes:
        p.drawString(50, y, f"Orden {o.id} - ${o.total} - {o.estado}")
        y -= 18
        if y < 80:
            p.showPage()
            y = 750

    p.showPage()
    p.save()

    return response


@admin_required
def reporte_ventas_tiendas_pdf(request):
    # 1) Obtener top tiendas por monto liberado (fondos_liberados=True)
    datos = (
        Order.objects
        .filter(fondos_liberados=True)
        .values("tienda__nombre_tienda")
        .annotate(total_pagado=Sum("total"))
        .order_by("-total_pagado")[:10]  # top 10
    )

    if not datos:
        # Si no hay datos, devolvemos un PDF simple
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas

        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4

        p.setFont("Helvetica-Bold", 16)
        p.drawString(50, height - 80, "Reporte de Ventas por Tienda")

        p.setFont("Helvetica", 12)
        p.drawString(50, height - 120, "No hay pagos liberados aún para generar el gráfico.")
        p.showPage()
        p.save()
        buffer.seek(0)

        response = HttpResponse(buffer, content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="reporte_ventas_tiendas.pdf"'
        return response

    labels = [d["tienda__nombre_tienda"] for d in datos]
    valores = [float(d["total_pagado"]) for d in datos]

    # 2) Crear gráfico con matplotlib
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(labels, valores)
    ax.set_title("Top tiendas por ventas con fondos liberados")
    ax.set_ylabel("Monto total ($ CLP)")
    ax.set_xticklabels(labels, rotation=45, ha="right")

    plt.tight_layout()

    # Guardar gráfico en memoria como PNG
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format="png")
    plt.close(fig)
    img_buffer.seek(0)

    # 3) Crear PDF con ReportLab e incrustar la imagen
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Título
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, height - 60, "Reporte de Ventas por Tienda")

    # Resumen numérico
    total_global = sum(valores)
    p.setFont("Helvetica", 11)
    p.drawString(50, height - 90, f"Total liberado (todas las tiendas): $ {int(total_global):,}".replace(",", "."))

    # Insertar imagen del gráfico
    image = ImageReader(img_buffer)
    # dejar espacio debajo del título
    p.drawImage(image, 40, 180, width=520, height=300, preserveAspectRatio=True, mask="auto")

    # Tabla pequeña con top tiendas
    y = 160
    p.setFont("Helvetica-Bold", 11)
    p.drawString(50, y, "Tienda")
    p.drawString(320, y, "Total liberado ($)")
    y -= 15
    p.setFont("Helvetica", 10)

    for d in datos:
        p.drawString(50, y, d["tienda__nombre_tienda"][:35])
        monto = int(d["total_pagado"])
        p.drawString(320, y, f"$ {monto:,}".replace(",", "."))
        y -= 14
        if y < 60:
            p.showPage()
            y = height - 80

    p.showPage()
    p.save()

    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="reporte_ventas_tiendas.pdf"'
    return response




@admin_required
def resolver_reclamo_admin(request, order_id):
    orden = get_object_or_404(Order, id=order_id)

    if request.method == "POST":
        accion = request.POST.get("accion")

        tienda = orden.tienda

        if accion == "reembolsar":
            # marketplace se queda con la pérdida → no sumar nada al vendedor
            orden.estado = "refunded"
            orden.fondos_liberados = False
            messages.success(request, "Reembolso aplicado al cliente.")
        
        elif accion == "liberar":
            # Liberar fondos aunque haya reclamo
            tienda.saldo_pagado += orden.total
            tienda.save()

            orden.estado = "completed"
            orden.fondos_liberados = True
            orden.fecha_liberacion = timezone.now()
            messages.success(request, "Fondos liberados a la tienda.")
        
        elif accion == "resolver":
            # Reclamo cerrado sin cambios
            orden.estado = "delivered"
            messages.success(request, "Reclamo marcado como resuelto.")

        orden.reclamo_abierto = False
        orden.save()

        return redirect("MarketplaceAdmin:admin_reclamos")

    return render(request, "resolver_reclamo_admin.html", {"orden": orden})



@admin_required
def resolver_buyer(request, dispute_id):
    d = get_object_or_404(Dispute, id=dispute_id)
    orden = d.order

    # si ya estaba liberado, revertir saldos
    if orden.fondos_liberados:
        tienda = orden.tienda
        tienda.saldo_pagado -= orden.total
        tienda.saldo_pendiente += orden.total
        tienda.save()

    orden.estado = "refunded"
    orden.save()

    d.estado = "resolved_buyer"
    d.fecha_resolucion = timezone.now()
    d.save()

    messages.success(request, "Reclamo resuelto a favor del comprador.")
    return redirect("MarketplaceAdmin:lista_disputas")

@admin_required
def resolver_seller(request, dispute_id):
    d = get_object_or_404(Dispute, id=dispute_id)
    orden = d.order

    orden.estado = "completed"
    orden.save()

    d.estado = "resolved_seller"
    d.fecha_resolucion = timezone.now()
    d.save()

    messages.success(request, "Reclamo resuelto a favor del vendedor.")
    return redirect("MarketplaceAdmin:lista_disputas")




#vista reclamos
from ShoppingCart.models import Dispute
@admin_required
def lista_disputas(request):
    disputas = Dispute.objects.filter(
        estado__in=["open", "waiting_admin"]
    ).order_by("-fecha_creacion")

    return render(request, "lista_disputas.html", {"disputas": disputas})

from django.db.models import Q

@admin_required
def gestionar_reportes(request):
    q = request.GET.get("q", "").strip()

    disputas = Dispute.objects.select_related("order", "creado_por")

    if q:
        disputas = disputas.filter(
            Q(id__icontains=q) |
            Q(order__id__icontains=q) |
            Q(creado_por__username__icontains=q) |
            Q(creado_por__email__icontains=q) |
            Q(order__tienda__nombre_tienda__icontains=q) |
            Q(motivo__icontains=q)
        )

    disputas = disputas.order_by("-fecha_creacion")

    return render(request, "admin_reclamos.html", {
        "disputas": disputas,
        "q": q
    })

    

@admin_required
def detalle_disputa(request, dispute_id):
    disputa = get_object_or_404(Dispute, id=dispute_id)

    apelaciones = disputa.appeals.select_related("usuario").order_by("-fecha")

    return render(request, "detalle_disputa.html", {
        "d": disputa,
        "apelaciones": apelaciones,
    })


@admin_required
def admin_reclamos(request):
    disputas = Dispute.objects.select_related("order", "creado_por").order_by("-fecha_creacion")

    return render(request, "admin_reclamos.html", {
        "disputas": disputas
    })


#detalle orden reclamo
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
import io
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from ShoppingCart.models import Order

@admin_required
def reporte_orden_pdf(request, order_id):
    orden = get_object_or_404(Order, id=order_id)

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)

    p.setFont("Helvetica-Bold", 18)
    p.drawString(50, 750, f"Detalle de Orden #{orden.id}")

    y = 720
    p.setFont("Helvetica", 12)

    # -------- DATOS DE ORDEN --------
    p.drawString(50, y, f"Estado: {orden.estado}")
    y -= 20
    p.drawString(50, y, f"Fecha creación: {orden.fecha_creacion.strftime('%d/%m/%Y %H:%M')}")
    y -= 20
    p.drawString(50, y, f"Total: ${orden.total}")
    y -= 30

    # -------- COMPRADOR --------
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, "Comprador:")
    y -= 18
    p.setFont("Helvetica", 12)

    p.drawString(50, y, f"Nombre usuario: {orden.user.username}")
    y -= 20
    p.drawString(50, y, f"Email: {orden.user.email}")
    y -= 30

    # -------- TIENDA --------
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, "Tienda vendedora:")
    y -= 18
    p.setFont("Helvetica", 12)
    p.drawString(50, y, f"Tienda: {orden.tienda.nombre_tienda}")
    y -= 20
    p.drawString(50, y, f"Email dueño: {orden.tienda.user.email}")
    y -= 30

    # -------- ITEMS --------
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, "Productos incluidos:")
    y -= 25
    p.setFont("Helvetica", 12)

    for item in orden.items.all():
        p.drawString(50, y, f"- {item.producto.nombre}  x{item.cantidad}  (${item.subtotal})")
        y -= 18
        if y < 60:
            p.showPage()
            y = 750

    # -------- EVIDENCIA DE DISPUTA --------
    if hasattr(orden, "dispute") and orden.dispute.evidencia:
        y -= 30
        p.setFont("Helvetica-Bold", 14)
        p.drawString(50, y, "Evidencia adjunta:")
        y -= 30

        try:
            evidencia_path = orden.dispute.evidencia.path
            evidencia_img = ImageReader(evidencia_path)
            p.drawImage(evidencia_img, 50, y - 200, width=200, height=200)
            y -= 220
        except:
            p.drawString(50, y, "⚠ No se pudo cargar la imagen de evidencia.")
            y -= 20

    p.showPage()
    p.save()

    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="Orden_{orden.id}.pdf"'
    return response
