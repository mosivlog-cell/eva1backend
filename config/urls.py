from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from inventarioApp import views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Autenticación y Dashboards
    path('login/', auth_views.LoginView.as_view(template_name='inventario/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Mantenedor de Productos
    path('productos/', views.producto_listar, name='producto_listar'),
    path('productos/crear/', views.producto_crear, name='producto_crear'),
    path('productos/editar/<int:pk>/', views.producto_editar, name='producto_editar'),
    path('productos/eliminar/<int:pk>/', views.producto_eliminar, name='producto_eliminar'),
    
    # Mantenedor de Categorías
    path('categorias/', views.categoria_listar, name='categoria_listar'),
    path('categorias/crear/', views.categoria_crear, name='categoria_crear'),
    path('categorias/editar/<int:pk>/', views.categoria_editar, name='categoria_editar'),
    path('categorias/eliminar/<int:pk>/', views.categoria_eliminar, name='categoria_eliminar'),
    
    # Vistas públicas
    path('', views.inicio, name='inicio'),
    path('inventario/', views.inventario, name='inventario'),
    path('novedades/', views.inventario, name='novedades'),
]
