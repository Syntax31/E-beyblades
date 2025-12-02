# colecciones/urls.py

from django.urls import path
from . import views

app_name = "ShoppingCart"

urlpatterns = [
    path("carrito/add/<int:producto_id>/", views.add_to_cart, name="add_to_cart"),
    path("carrito/", views.ver_carrito, name="ver_carrito"),
    path("carrito/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("carrito/update/<int:item_id>/", views.update_cart_item, name="update_cart_item"),
    path("carrito/remove/<int:item_id>/", views.remove_cart_item, name="remove_cart_item"),
    

    path("checkout/pagar/", views.checkout_pago, name="checkout_pago"),
    path("configurar_mp/", views.configurar_mp, name="configurar_mp"),
    path("saldo/", views.saldo_tienda, name="saldo_tienda"),



    path("webhook/", views.mp_webhook, name="mp_webhook"),
    
    path("ordenes/", views.ordenes_tienda, name="ordenes_tienda"),
    path("orden/<int:order_id>/", views.detalle_orden_tienda, name="detalle_orden_tienda"),
    path("orden/<int:order_id>/aceptar/", views.aceptar_orden, name="aceptar_orden"),
    path("orden/<int:order_id>/rechazar/", views.rechazar_orden, name="rechazar_orden"),

    path("orden/<int:order_id>/enviar/", views.marcar_enviado, name="marcar_enviado"),
    path("orden/<int:order_id>/entregada/", views.marcar_entregada, name="marcar_entregada"),
    

    path("orden/<int:order_id>/confirmar-recepcion/", views.confirmar_entrega_usuario, name="confirmar_recepcion"),
    path("orden/<int:order_id>/rechazar/", views.rechazar_orden, name="rechazar_orden"),


    #Order Checkout
    path("checkout/", views.checkout, name="checkout"),
    path("checkout/pago/<int:order_id>/", views.checkout_pago, name="checkout_pago"),
    path("mercadopago/conectar/", views.mp_connect, name="mp_connect"),
    path("mercadopago/callback/", views.mp_callback, name="mp_callback"),
    

    
    path("tienda/config-mp/", views.tienda_config_mp, name="tienda_config_mp"),
    path("checkout/success/", views.checkout_success, name="checkout_success"),
    path("checkout/failure/", views.checkout_failure, name="checkout_failure"),
    path("checkout/pending/", views.checkout_pending, name="checkout_pending"),
    path("pago/success/", views.pago_success, name="pago_success"),
    path("orden/<int:order_id>/listo-retiro/", views.marcar_listo_retiro, name="marcar_listo_retiro"),
    
    path("orden/<int:order_id>/confirmar-retiro/", views.confirmar_retiro, name="confirmar_retiro"),


        
    #reclamos
    path("orden/<int:order_id>/abrir-reclamo/", views.crear_reclamo, name="abrir_reclamo"),
    path("reclamo/<int:dispute_id>/apelar/", views.apelar_reclamo, name="apelar_reclamo"),
    
    path("orden/<int:order_id>/apelar/", views.crear_apelacion, name="crear_apelacion"),
    path("orden/<int:order_id>/comprobante/", views.descargar_comprobante, name="descargar_comprobante"),
    path("orden/<int:order_id>/marcar-entregado-retiro/", views.marcar_entregado_retiro, name="marcar_entregado_retiro"),




 
    






]
