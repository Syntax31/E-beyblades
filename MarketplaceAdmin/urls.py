from django.urls import path
from . import views

app_name = "MarketplaceAdmin"

urlpatterns = [
    path("login/", views.admin_login, name="login"), 
    path("dashboard/", views.admin_dashboard, name="dashboard"),
    path("pagos-pendientes/", views.admin_pagos_pendientes, name="admin_pagos_pendientes"),
    path("liberar/<int:order_id>/", views.liberar_fondos_admin, name="liberar_fondos"),
    path("historial-pagos/", views.historial_pagos, name="historial_pagos"),
    path("historial-reclamos/", views.admin_historial_reclamos, name="historial_reclamos"),


    path("tienda/<int:store_id>/", views.ver_tienda_admin, name="ver_tienda_admin"),
    path("reporte/tienda/<int:store_id>.pdf", views.reporte_tienda_pdf, name="reporte_tienda_pdf"),
    path("reporte/ventas-tienda2.pdf", views.reporte_ventas_tiendas_pdf, name="reporte_ventas_tiendas_pdf"),
    path("reclamos/", views.admin_reclamos, name="admin_reclamos"),
    path("reclamo/<int:order_id>/resolver/", views.resolver_reclamo_admin, name="resolver_reclamo_admin"),
    
    path("disputas/", views.lista_disputas, name="lista_disputas"),
    path("disputas/<int:dispute_id>/", views.detalle_disputa, name="detalle_disputa"),
    path("disputas/<int:dispute_id>/resolver-buyer/", views.resolver_buyer, name="resolver_buyer"),
    path("disputas/<int:dispute_id>/resolver-seller/", views.resolver_seller, name="resolver_seller"),
    path("reportes/", views.gestionar_reportes, name="gestionar_reportes"),
    path("reclamo/orden/<int:order_id>/pdf/", views.reporte_orden_pdf, name="reporte_orden_pdf"),





    

]
