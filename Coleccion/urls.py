# colecciones/urls.py

from django.urls import path
from . import views

app_name = "Coleccion"

urlpatterns = [
   path("", views.list_colecciones, name="list_colecciones"),
    path("editar/<int:id>/", views.editar_coleccion, name="editar_coleccion"),
    path("eliminar/<int:id>/", views.eliminar_coleccion, name="eliminar_coleccion"),
    path("agregar_beyblade/<int:id>/", views.agregar_beyblade, name="agregar_beyblade"),
    path('beyblades/<int:id>/', views.ver_beyblades, name='ver_beyblades'),
    path("detalle/<int:coleccion_id>/", views.detalle_coleccion, name="detalle_coleccion"),


]
