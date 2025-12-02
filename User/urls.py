from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
app_name = 'User' 

urlpatterns = [
    
    path('', views.pagina_inicio, name='pagina_inicio'),
    # register and login 
    path('login/', views.custom_login, name='login'),  
    path('register/', views.register, name='register'),
    path("register_store/", views.register_store, name="register_store"),
    path('logout/', views.custom_logout, name='logout'),

    # Perfil
    path('dashboard/', views.dashboard, name='dashboard'),
    # Perfil Tienda
    path("dashboard_tienda/", views.dashboard_tienda, name="dashboard_tienda"),
    path("mis-ordenes/", views.mis_ordenes, name="mis_ordenes"),
    path("mis-ordenes/<int:order_id>/", views.detalle_orden_usuario, name="detalle_orden_usuario"),
    path("editar-perfil/", views.editar_perfil, name="editar_perfil"),
    
    path("buscar/", views.buscar_usuario, name="buscar_usuario"),
    path("perfil/<str:username>/", views.perfil_publico, name="perfil_publico"),
    
    path("publicar/", views.publicar_intercambio, name="publicar_intercambio"),
    path("lista/", views.lista_intercambios, name="lista_intercambios"),
    path("intercambios/crear/", views.crear_intercambio, name="crear_intercambio"),
    path('contactar/<int:trade_id>/', views.contactar_trade, name='contactar_trade'),
    path('mis-ofertas/<int:trade_id>/', views.ver_ofertas, name='ver_ofertas'),




    
    # Cambio de contraseña
    path('recover/', views.password_reset_request, name='password_reset'),
    path('recover/done/', views.password_reset_done, name='password_reset_done'),
    path('recover/confirm/<uidb64>/<token>/', views.password_reset_confirm, name='password_reset_confirm'),
    path('recover/complete/', views.password_reset_complete, name='password_reset_complete'),
    path("oferta/aceptar/<int:oferta_id>/", views.aceptar_oferta, name="aceptar_oferta"),
    path("oferta/rechazar/<int:oferta_id>/", views.rechazar_oferta, name="rechazar_oferta"),


    

]
