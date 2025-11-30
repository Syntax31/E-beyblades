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



    
    # Cambio de contraseña
    path('recover/', views.password_reset_request, name='password_reset'),
    path('recover/done/', views.password_reset_done, name='password_reset_done'),
    path('recover/confirm/<uidb64>/<token>/', views.password_reset_confirm, name='password_reset_confirm'),
    path('recover/complete/', views.password_reset_complete, name='password_reset_complete'),
    
    # ELIMINAR_PUBLICACION
     path('eliminar_publicacion/<int:publicacion_id>/', views.eliminar_publicacion, name='eliminar_publicacion'),
     
    #  CREAR GRUPO
    path('create_group/', views.create_group, name='create_group'),
    
    path('eliminar_publicacion_grupo/<int:publicacion_id>/', views.eliminar_publicacion_grupo, name='eliminar_publicacion_grupo'),
    path('editar_grupo/<int:group_id>/', views.editar_grupo, name='editar_grupo'),

    
    # PERFIL DEL GRUPO
    
    path('group/<int:group_id>/', views.group_detail, name='group_detail'),
    
    # Administrar GRUPO
    path('administrar_grupos/', views.administrar_grupos, name='administrar_grupos'),
    path('eliminar_miembro/<int:group_id>/<int:member_id>/', views.eliminar_miembro, name='eliminar_miembro'),
    # ENVIAR INVITACIOENS 
    # urls.py
    path('enviar_invitacion_grupo/<int:group_id>/', views.enviar_invitacion_grupo, name='enviar_invitacion_grupo'),
    path('group_members/<int:group_id>/', views.group_members, name='group_members'),

    path('aceptar_invitacion/<int:invitation_id>/', views.aceptar_invitacion, name='aceptar_invitacion'),
    path('rechazar_invitacion/<int:invitation_id>/', views.rechazar_invitacion, name='rechazar_invitacion'),
    path('abandonar_grupo/<int:group_id>/', views.abandonar_grupo, name='abandonar_grupo'),]
