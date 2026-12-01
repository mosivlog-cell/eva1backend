from rest_framework import serializers
from .models import Categoria, Producto, Cliente, Venta


# --- MANTENEDOR 1: CATEGORÍAS ---
class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = '__all__'


# --- MANTENEDOR 2: PRODUCTOS ---
class ProductoAdminSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.ReadOnlyField(source='categoria.nombre')

    class Meta:
        model = Producto
        fields = '__all__'


class ProductoUsuarioSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.ReadOnlyField(source='categoria.nombre')

    class Meta:
        model = Producto
        # Oculta información comercial/financiera sensible al usuario estándar
        fields = ['id', 'nombre', 'categoria', 'categoria_nombre', 'stock', 'descripcion']


# --- MANTENEDOR 3: CLIENTES (PROTECCIÓN DE DATOS PERSONALES) ---
class ClienteAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        # Administrador accede a RUT, email, teléfono y dirección
        fields = '__all__'


class ClienteUsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        # Usuario estándar NO visualiza RUT, correo privado, teléfono ni dirección
        fields = ['id', 'nombre']


# --- TRANSACCIÓN DEL NEGOCIO: VENTAS (PROTECCIÓN DE DATOS FINANCIEROS) ---
class VentaAdminSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.ReadOnlyField(source='cliente.nombre')
    producto_nombre = serializers.ReadOnlyField(source='producto.nombre')

    class Meta:
        model = Venta
        # Administrador visualiza montos financieros (precio_unitario, total)
        fields = ['id', 'cliente', 'cliente_nombre', 'producto', 'producto_nombre', 'cantidad', 'precio_unitario', 'total', 'fecha_venta']
        read_only_fields = ['precio_unitario', 'total', 'fecha_venta']


class VentaUsuarioSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.ReadOnlyField(source='cliente.nombre')
    producto_nombre = serializers.ReadOnlyField(source='producto.nombre')

    class Meta:
        model = Venta
        # Usuario estándar NO visualiza datos financieros (precio_unitario ni total)
        fields = ['id', 'cliente', 'cliente_nombre', 'producto', 'producto_nombre', 'cantidad', 'fecha_venta']
        read_only_fields = ['fecha_venta']
