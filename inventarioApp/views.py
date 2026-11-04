from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from inventarioApp.models import Producto, Categoria
from inventarioApp.forms import ProductoForm, CategoriaForm

def inicio(request):
    productos = Producto.objects.all()
    destacados = productos[:3]
    contexto = {
        'titulo': 'Pixel Arcade',
        'total_titulos': productos.count(),
        'destacados': destacados,
    }
    return render(request, 'inventario/inicio.html', contexto)

def inventario(request):
    plataforma_filtro = request.GET.get('plataforma', '').strip()
    productos = Producto.objects.all()
    contexto = {
        'catalogo': productos,
        'total': productos.count(),
        'filtro': plataforma_filtro,
        'titulo': 'Catálogo'
    }
    return render(request, 'inventario/inventario.html', contexto)

@login_required
def dashboard(request):
    grupos = request.user.groups.values_list('name', flat=True)
    
    if request.user.is_superuser or 'Administrador' in grupos:
        return render(request, 'inventario/dash_admin.html')
    elif 'Supervisor' in grupos:
        return render(request, 'inventario/dash_super.html')
    else:
        return render(request, 'inventario/dash_adminis.html')

def logout_view(request):
    logout(request)
    return redirect('login')

# --- MANTENEDOR DE PRODUCTOS ---

@login_required
def producto_listar(request):
    query = request.GET.get('q', '')
    if query:
        productos = Producto.objects.filter(nombre__icontains=query)
    else:
        productos = Producto.objects.all()
    return render(request, 'inventario/producto_list.html', {'productos': productos, 'query': query})

@login_required
def producto_crear(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado exitosamente.')
            return redirect('producto_listar')
    else:
        form = ProductoForm()
    return render(request, 'inventario/producto_form.html', {'form': form, 'titulo_form': 'Nuevo Producto'})

@login_required
def producto_editar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado correctamente.')
            return redirect('producto_listar')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'inventario/producto_form.html', {'form': form, 'titulo_form': 'Editar Producto'})

@login_required
def producto_eliminar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        producto.delete()
        messages.success(request, 'Producto eliminado correctamente.')
        return redirect('producto_listar')
    return render(request, 'inventario/producto_confirm_delete.html', {'producto': producto})

# --- MANTENEDOR DE CATEGORÍAS ---

@login_required
def categoria_listar(request):
    query = request.GET.get('q', '')
    if query:
        categorias = Categoria.objects.filter(nombre__icontains=query)
    else:
        categorias = Categoria.objects.all()
    return render(request, 'inventario/categoria_list.html', {'categorias': categorias, 'query': query})

@login_required
def categoria_crear(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría creada exitosamente.')
            return redirect('categoria_listar')
    else:
        form = CategoriaForm()
    return render(request, 'inventario/categoria_form.html', {'form': form, 'titulo_form': 'Nueva Categoría'})

@login_required
def categoria_editar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría actualizada correctamente.')
            return redirect('categoria_listar')
    else:
        form = CategoriaForm(instance=categoria)
    return render(request, 'inventario/categoria_form.html', {'form': form, 'titulo_form': 'Editar Categoría'})

@login_required
def categoria_eliminar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        categoria.delete()
        messages.success(request, 'Categoría eliminada correctamente.')
        return redirect('categoria_listar')
    return render(request, 'inventario/categoria_confirm_delete.html', {'categoria': categoria})
