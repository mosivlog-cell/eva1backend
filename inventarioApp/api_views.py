from django.db import transaction
from rest_framework import viewsets, status
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from .models import Categoria, Producto, Cliente, Venta
from .serializers import (
    CategoriaSerializer,
    ProductoAdminSerializer, ProductoUsuarioSerializer,
    ClienteAdminSerializer, ClienteUsuarioSerializer,
    VentaAdminSerializer, VentaUsuarioSerializer,
)
from .permissions import EsAdminOSoloLectura, PermisoTransaccionVenta


@extend_schema(tags=['Mantenedor 1 - Categorías'])
class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all().order_by('id')
    serializer_class = CategoriaSerializer
    permission_classes = [EsAdminOSoloLectura]

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
            return Response(
                {'mensaje': f'Categoría "{instance.nombre}" eliminada correctamente.'},
                status=status.HTTP_200_OK
            )
        except Exception:
            return Response(
                {'error': 'No se puede eliminar la categoría porque tiene productos asociados.'},
                status=status.HTTP_400_BAD_REQUEST
            )


@extend_schema(tags=['Mantenedor 2 - Productos'])
class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.all().order_by('id')
    permission_classes = [EsAdminOSoloLectura]

    def get_serializer_class(self):
        if self.request.user.is_staff:
            return ProductoAdminSerializer
        return ProductoUsuarioSerializer

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
            return Response(
                {'mensaje': f'Producto "{instance.nombre}" eliminado correctamente.'},
                status=status.HTTP_200_OK
            )
        except Exception:
            return Response(
                {'error': 'No se puede eliminar el producto porque tiene ventas registradas.'},
                status=status.HTTP_400_BAD_REQUEST
            )


@extend_schema(tags=['Mantenedor 3 - Clientes (Datos Sensibles)'])
class ClienteViewSet(viewsets.ModelViewSet):
    queryset = Cliente.objects.all().order_by('id')
    permission_classes = [EsAdminOSoloLectura]

    def get_serializer_class(self):
        if self.request.user.is_staff:
            return ClienteAdminSerializer
        return ClienteUsuarioSerializer

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
            return Response(
                {'mensaje': f'Cliente "{instance.nombre}" eliminado correctamente.'},
                status=status.HTTP_200_OK
            )
        except Exception:
            return Response(
                {'error': 'No se puede eliminar el cliente porque tiene ventas asociadas.'},
                status=status.HTTP_400_BAD_REQUEST
            )


@extend_schema(tags=['Transacción del Negocio - Ventas'])
class VentaViewSet(viewsets.ModelViewSet):
    queryset = Venta.objects.all().order_by('-fecha_venta')
    permission_classes = [PermisoTransaccionVenta]

    def get_serializer_class(self):
        if self.request.user.is_staff:
            return VentaAdminSerializer
        return VentaUsuarioSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        producto = serializer.validated_data['producto']
        cantidad = serializer.validated_data.get('cantidad', 1)

        if cantidad <= 0:
            return Response(
                {'error': 'La cantidad debe ser mayor a 0.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if producto.stock < cantidad:
            return Response(
                {
                    'error': 'Stock insuficiente para procesar la venta.',
                    'producto': producto.nombre,
                    'stock_disponible': producto.stock,
                    'cantidad_solicitada': cantidad
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Descuento de inventario y cálculo financiero
        producto.stock -= cantidad
        producto.save()

        venta = serializer.save(
            precio_unitario=producto.precio,
            total=producto.precio * cantidad
        )

        output_serializer = self.get_serializer(venta)
        return Response(
            {
                'mensaje': f'Venta #{venta.id} registrada exitosamente.',
                'data': output_serializer.data
            },
            status=status.HTTP_201_CREATED
        )

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        cantidad_anterior = instance.cantidad
        producto_anterior = instance.producto

        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)

        nuevo_producto = serializer.validated_data.get('producto', producto_anterior)
        nueva_cantidad = serializer.validated_data.get('cantidad', cantidad_anterior)

        # Restaurar stock anterior temporalmente
        producto_anterior.stock += cantidad_anterior
        producto_anterior.save()
        nuevo_producto.refresh_from_db()

        if nuevo_producto.stock < nueva_cantidad:
            # Revertir si no alcanza stock
            producto_anterior.stock -= cantidad_anterior
            producto_anterior.save()
            return Response(
                {
                    'error': 'Stock insuficiente para actualizar la venta.',
                    'stock_disponible': nuevo_producto.stock
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        nuevo_producto.stock -= nueva_cantidad
        nuevo_producto.save()

        venta = serializer.save(
            precio_unitario=nuevo_producto.precio,
            total=nuevo_producto.precio * nueva_cantidad
        )

        output_serializer = self.get_serializer(venta)
        return Response(
            {
                'mensaje': f'Venta #{venta.id} actualizada correctamente.',
                'data': output_serializer.data
            },
            status=status.HTTP_200_OK
        )

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        producto = instance.producto
        producto.stock += instance.cantidad
        producto.save()

        venta_id = instance.id
        self.perform_destroy(instance)
        return Response(
            {'mensaje': f'Venta #{venta_id} anulada y stock devuelto al inventario.'},
            status=status.HTTP_200_OK
        )
