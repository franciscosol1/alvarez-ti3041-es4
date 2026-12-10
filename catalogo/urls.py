from django.urls import path

from . import views


app_name = 'catalogo'

urlpatterns = [
    path('api/productos/', views.ProductoListAPIView.as_view(), name='api_productos'),
    path('api/productos/<int:pk>/', views.ProductoDetailAPIView.as_view(), name='api_producto_detalle'),
    path('', views.landing, name='landing'),
    path('catalogo/', views.lista_productos, name='lista'),
    path('reportes/categorias/', views.reporte_categorias, name='reporte_categorias'),
    path('reportes/stock-critico/', views.reporte_stock_critico, name='reporte_stock_critico'),
    path('contacto/', views.consulta_cliente, name='consulta_cliente'),
    path('catalogo/producto/<int:producto_id>/', views.detalle_producto, name='detalle'),
    path('catalogo/producto/crear/', views.crear_producto, name='crear_producto'),
    path('catalogo/producto/<int:producto_id>/editar/', views.editar_producto, name='editar_producto'),
    path('catalogo/producto/<int:producto_id>/eliminar/', views.eliminar_producto, name='eliminar_producto'),
    path('catalogo/producto/<int:producto_id>/comprar/', views.simular_compra, name='compra'),
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-logout/', views.admin_logout, name='admin_logout'),
    path('panel-admin/', views.panel_admin, name='panel_admin'),
    path('panel-admin/crear/', views.crear_producto, name='panel_crear_producto'),
    path('panel-admin/stock/<int:producto_id>/', views.actualizar_stock, name='actualizar_stock'),
]