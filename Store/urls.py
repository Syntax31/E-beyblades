from django.urls import path
from . import views

app_name = "Store"

urlpatterns = [
    path("productos/crear/", views.crear_producto, name="crear_producto"),
    path("productos/", views.productos_list, name="productos_list"),
    path("mercado/", views.mercado, name="mercado"),
    path("tienda/<int:id>/", views.ver_tienda, name="ver_tienda"),
    path("tienda/<int:tienda_id>/seguir/", views.toggle_follow, name="seguir_tienda"),


]