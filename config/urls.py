from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from inventarioApp import views

urlpatterns = [
    # Autenticación y Dashboards
    path('login/', auth_views.LoginView.as_view(template_name='inventario/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Recuperación de contraseña (Vistas nativas con tokens)
    path('password_reset/', auth_views.PasswordResetView.as_view(template_name='inventario/password_reset_form.html'), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='inventario/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='inventario/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='inventario/password_reset_complete.html'), name='password_reset_complete'),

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

# ==========================================
# RUTAS API RESTFUL, JWT Y SWAGGER
# ==========================================
from django.urls import include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from inventarioApp import api_views

router = DefaultRouter()
router.register(r'categorias', api_views.CategoriaViewSet, basename='api-categorias')
router.register(r'productos', api_views.ProductoViewSet, basename='api-productos')
router.register(r'clientes', api_views.ClienteViewSet, basename='api-clientes')
router.register(r'ventas', api_views.VentaViewSet, basename='api-ventas')

urlpatterns += [
    # Endpoints CRUD y Transacciones
    path('api/', include(router.urls)),

    # Autenticación JWT (Obtención y Renovación de Tokens)
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Documentación OpenAPI / Swagger UI
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]
