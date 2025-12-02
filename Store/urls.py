from django.urls import path
from . import views

app_name = "Store"

urlpatterns = [
    path("productos/crear/", views.crear_producto, name="crear_producto"),
    path("productos/", views.productos_list, name="productos_list"),
    path("mercado/", views.mercado, name="mercado"),
    path("tienda/<int:id>/", views.ver_tienda, name="ver_tienda"),
    path("tienda/<int:tienda_id>/seguir/", views.toggle_follow, name="seguir_tienda"),
    path("producto/<int:product_id>/editar/", views.editar_producto, name="editar_producto"),
    path("producto/<int:product_id>/eliminar/", views.eliminar_producto, name="eliminar_producto"),
    path("competencias/", views.gestionar_competencias, name="gestionar_competencias"),
    path("competencia/<int:comp_id>/participantes/", views.competencia_participantes,name="competencia_participantes"),
    path("tienda/<int:tienda_id>/competencias/",views.competencias_tienda_publica, name="competencias_tienda_publica"),
    # Store/urls.py
    path('competencia/<int:comp_id>/participar/', views.participar_competencia, name='participar_competencia'),
    path('competencia/<int:comp_id>/participantes/', views.competencia_participantes, name='competencia_participantes'),
    path("competencia/<int:comp_id>/participante/<int:part_id>/eliminar/", 
        views.eliminar_participante, 
        name="eliminar_participante"),





]