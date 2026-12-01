from rest_framework import permissions


class EsAdminOSoloLectura(permissions.BasePermission):
    """
    - Administradores (is_staff): Acceso total (GET, POST, PUT, PATCH, DELETE).
    - Usuarios autenticados estándar: Solo lectura (GET).
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_staff


class PermisoTransaccionVenta(permissions.BasePermission):
    """
    - Administradores: GET, POST, PUT, PATCH, DELETE.
    - Usuarios estándar: Pueden consultar (GET) y registrar ventas (POST),
      pero no pueden modificar ni eliminar ventas históricas (403 Forbidden).
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in ('GET', 'HEAD', 'OPTIONS', 'POST'):
            return True
        return request.user.is_staff
