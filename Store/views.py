from django.shortcuts import render

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .forms import ProductForm
from .models import Product
from User.models import StoreProfile
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.http import HttpResponseForbidden


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def editar_producto(request, product_id):
    tienda = request.user.storeprofile
    producto = get_object_or_404(Product, id=product_id, tienda=tienda)

    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, "Producto editado correctamente.")
            return redirect("Store:productos_list")
        else:
            return render(request, "editar_producto_form.html", {
                "form": form,
                "producto": producto
            })

    else:
        form = ProductForm(instance=producto)

    return render(request, "editar_producto_form.html", {
        "form": form,
        "producto": producto
    })




@login_required
def eliminar_producto(request, product_id):
    producto = get_object_or_404(Product, id=product_id)

    if producto.tienda.user != request.user:
        return HttpResponseForbidden("No puedes eliminar este producto.")

    producto.delete()
    messages.success(request, "Producto eliminado correctamente.")
    return redirect("Store:productos_list")



@login_required
def crear_producto(request):

    try:
        tienda = request.user.storeprofile
    except StoreProfile.DoesNotExist:
        messages.error(request, "Solo las tiendas pueden registrar productos.")
        return redirect("User:dashboard")

    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)

        if form.is_valid():
            nuevo = form.save(commit=False)
            nuevo.tienda = tienda
            nuevo.save()

            messages.success(request, "¡Producto creado exitosamente!")
            return redirect("Store:productos_list")

    else:
        form = ProductForm()

    return render(request, "producto_create.html", {"form": form})

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from User.models import StoreProfile
from .models import Product


@login_required
def productos_list(request):
    tienda = request.user.storeprofile

    # --- FILTROS ---
    categoria_filtro = request.GET.get("categoria", "")
    subcategoria_filtro = request.GET.get("subcategoria", "")
    search = request.GET.get("search", "")

    productos = Product.objects.filter(tienda=tienda)

    if categoria_filtro:
        productos = productos.filter(categoria=categoria_filtro)

    if subcategoria_filtro:
        productos = productos.filter(subcategoria=subcategoria_filtro)

    if search:
        productos = productos.filter(nombre__icontains=search)

    # Agrupar por categorías
    productos_por_categoria = {}
    for prod in productos:
        productos_por_categoria.setdefault(prod.categoria, []).append(prod)

    context = {
        "productos_por_categoria": productos_por_categoria,
        "form": ProductForm(),
        "categorias": Product.CATEGORIAS,
        "subcategorias": Product.SUBCATEGORIAS,
        "categoria_filtro": categoria_filtro,
        "subcategoria_filtro": subcategoria_filtro,
        "search": search,
    }

    return render(request, "productos_list.html", context)

from .models import StoreVisit

def registrar_visita(request, tienda):
    ip = request.META.get('REMOTE_ADDR')

    StoreVisit.objects.create(
        store=tienda,
        user=request.user if request.user.is_authenticated else None,
        ip=ip
    )

from django.shortcuts import render
from User.models import StoreProfile
from django.db.models import Count

def mercado(request):
    # 1. Obtener tiendas
    tiendas = StoreProfile.objects.all()

    # 2. Búsqueda
    q = request.GET.get("q")
    if q:
        tiendas = tiendas.filter(nombre_tienda__icontains=q)

    # 3. Ordenamiento
    sort = request.GET.get("sort")

    if sort == "visitas":
        tiendas = tiendas.annotate(total_visitas=Count("visitas")).order_by("-total_visitas")

    elif sort == "productos":
        tiendas = tiendas.annotate(total_productos=Count("productos")).order_by("-total_productos")

    elif sort == "nuevas":
        tiendas = tiendas.order_by("-id")  # o por fecha de creación si existe

    # 4. Solo verificadas
    if request.GET.get("verificadas") == "1":
        tiendas = tiendas.filter(verificada=True)

    return render(request, "mercado.html", {
        "tiendas": tiendas,
        "q": q,
        "sort": sort,
    })

from django.shortcuts import render, get_object_or_404
from User.models import StoreProfile
from .models import StoreVisit, Product


from django.utils import timezone
from datetime import timedelta

@login_required
def ver_tienda(request, id):
    tienda = get_object_or_404(StoreProfile, id=id)

    user = request.user
    ip = request.META.get('REMOTE_ADDR')
    # Contador total de seguidores
    seguidores_total = tienda.seguidores.count()
    
    # Parámetros de búsqueda / filtro
    q = request.GET.get("q", "").strip()
    categoria_filtro = request.GET.get("categoria", "")
    subcategoria_filtro = request.GET.get("subcategoria", "")
    
     # Query base de productos de esta tienda
    productos_qs = Product.objects.filter(tienda=tienda).order_by("-id")

    if q:
        productos_qs = productos_qs.filter(nombre__icontains=q)

    if categoria_filtro:
        productos_qs = productos_qs.filter(categoria=categoria_filtro)

    if subcategoria_filtro:
        productos_qs = productos_qs.filter(subcategoria=subcategoria_filtro)
    
    siguiendo = False
    if request.user.is_authenticated:
        siguiendo = StoreFollower.objects.filter(store=tienda, user=request.user).exists()
        
    # Construir lista de categorías disponibles en esta tienda
    categorias_presentes = Product.objects.filter(tienda=tienda).values_list("categoria", flat=True).distinct()
    if categorias_presentes:
        categorias = [(c, dict(Product.CATEGORIAS).get(c, c)) for c in categorias_presentes]
    else:
        # fallback: mostrar todas las categories definidas en el modelo
        categorias = Product.CATEGORIAS

    # Construir subcategorías según categoría seleccionada (o todas si no hay selección)
    if categoria_filtro:
        subcats_qs = Product.objects.filter(tienda=tienda, categoria=categoria_filtro)
    else:
        subcats_qs = Product.objects.filter(tienda=tienda)
    subcategorias_presentes = subcats_qs.values_list("subcategoria", flat=True).distinct()
    if subcategorias_presentes:
        subcategorias = [(s, dict(Product.SUBCATEGORIAS).get(s, s)) for s in subcategorias_presentes]
    else:
        subcategorias = []

    hace_24h = timezone.now() - timedelta(hours=24)

    # Verificar si este usuario ya la visitó en las últimas 24 horas
    visita_reciente = StoreVisit.objects.filter(
        store=tienda,
        user=user,
        timestamp__gte=hace_24h
    ).exists()

    if not visita_reciente:
            StoreVisit.objects.create(
            store=tienda,
            user=user,
            ip=ip
        )

    # Usar la queryset filtrada (productos_qs) en lugar de todos los productos
    productos = productos_qs

    return render(request, "ver_tienda.html", {
        "tienda": tienda,
        "productos": productos,
        "seguidores_total": seguidores_total,
        "siguiendo": siguiendo,
        "categoria_filtro": categoria_filtro,
        "subcategoria_filtro": subcategoria_filtro,
        "subcategorias": subcategorias,
        "q": q,
        "categorias": categorias,
    })

from Store.models import StoreFollower
@login_required
def toggle_follow(request, tienda_id):
    store = get_object_or_404(StoreProfile, id=tienda_id)
    user = request.user

    follower = StoreFollower.objects.filter(store=store, user=user)

    if follower.exists():
        follower.delete()
        messages.info(request, "Has dejado de seguir esta tienda.")
    else:
        StoreFollower.objects.create(store=store, user=user)
        messages.success(request, "Ahora sigues esta tienda.")

    return redirect("Store:ver_tienda", id=tienda_id)

