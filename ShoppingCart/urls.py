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
    
    #Order Checkout
    path("checkout/", views.checkout, name="checkout"),
    path("checkout/pago/<int:order_id>/", views.checkout_pago, name="checkout_pago"),
    path("mercadopago/conectar/", views.mp_connect, name="mp_connect"),
    path("mercadopago/callback/", views.mp_callback, name="mp_callback"),
    

    
    path("tienda/config-mp/", views.tienda_config_mp, name="tienda_config_mp"),
    path("checkout/success/", views.checkout_success, name="checkout_success"),
    path("checkout/failure/", views.checkout_failure, name="checkout_failure"),
    path("checkout/pending/", views.checkout_pending, name="checkout_pending"),




]
