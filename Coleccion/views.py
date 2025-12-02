from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Collection
from .forms import CollectionForm
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden, HttpResponse
from .models import Collection
from .forms import CollectionForm

from django.shortcuts import render, get_object_or_404
from .models import Collection
from django.shortcuts import render, get_object_or_404
from .models import Collection

def detalle_coleccion(request, coleccion_id):
    # Traemos la colección
    coleccion = get_object_or_404(Collection, id=coleccion_id)

    # OPTIMIZACIÓN: Usamos select_related('beyblade') para evitar el problema N+1
    # Traemos los datos del Beyblade en la misma consulta SQL.
    items = coleccion.items.select_related('beyblade').order_by('-fecha_agregado')

    # Detectar si el visitante es el dueño (para mostrar botones de editar en el futuro)
    is_owner = request.user == coleccion.owner

    return render(request, "detalle_coleccion.html", {
        "coleccion": coleccion,
        "items": items,
        "is_owner": is_owner,
        "total_items": items.count()
    })
@login_required
def list_colecciones(request):

    errores_lista = []

    if request.method == "POST" and request.POST.get("crear"):
        form = CollectionForm(request.POST, request.FILES)

        if form.is_valid():
            privacidad = form.cleaned_data.get("privacidad")

            # validacion de colecciones públicas
            if privacidad == "publica":
                public_count = Collection.objects.filter(
                    owner=request.user,
                    privacidad="publica"
                ).count()

                if public_count >= 5:
                    errores_lista.append((
                        "Privacidad",
                        "Solo puedes tener un máximo de 5 colecciones públicas."
                    ))

                    colecciones = Collection.objects.filter(owner=request.user).order_by("-fecha_creacion")
                    return render(request, "lista_colecciones.html", {
                        "colecciones": colecciones,
                        "form": form,
                        "errores_lista": errores_lista
                    })

            nueva = form.save(commit=False)
            nueva.owner = request.user
            nueva.save()

            messages.success(request, "Colección creada correctamente.")
            return redirect("Coleccion:list_colecciones")

        # erroes del formulario
        for field_name, field_errors in form.errors.items():
            label = form.fields[field_name].label
            for error in field_errors:
                errores_lista.append((label, error))

    else:
        form = CollectionForm()

    colecciones = Collection.objects.filter(owner=request.user).order_by("-fecha_creacion")

    return render(request, "lista_colecciones.html", {
        "colecciones": colecciones,
        "form": form,
        "errores_lista": errores_lista,
    })




@login_required
def editar_coleccion(request, id):
    coleccion = get_object_or_404(Collection, id=id, owner=request.user)

    bloqueado_publica = False

    # Cantidad de colecciones públicas actuales
    publicas = Collection.objects.filter(
        owner=request.user,
        privacidad="publica"
    ).exclude(id=coleccion.id).count()

    # si tenemos 5 públicas y la coleccion no es publica, bloqueamos
    if publicas >= 5 and coleccion.privacidad != "publica":
        bloqueado_publica = True

    if request.method == "POST":
        form = CollectionForm(request.POST, request.FILES, instance=coleccion)

        if form.is_valid():
            nueva_privacidad = form.cleaned_data.get("privacidad")

            # 🔒 Protección backend: impedir cambiar a pública aunque hackeen HTML
            if bloqueado_publica and nueva_privacidad == "publica":
                errores_lista = [(
                    "Privacidad",
                    "Ya tienes 5 colecciones públicas. No puedes añadir más."
                )]
                return render(request, "editar_coleccion_modal.html", {
                    "form": form,
                    "coleccion": coleccion,
                    "errores_lista": errores_lista,
                    "bloqueado_publica": True
                })

            # Guardamos normalmente
            form.save()
            messages.success(request, "Colección actualizada correctamente.")
            return redirect("Coleccion:list_colecciones")

        # errores normales
        errores_lista = []
        for field_name, errors in form.errors.items():
            for error in errors:
                errores_lista.append((form.fields[field_name].label, error))

        return render(request, "editar_coleccion_modal.html", {
            "form": form,
            "coleccion": coleccion,
            "errores_lista": errores_lista,
            "bloqueado_publica": bloqueado_publica
        })

    # GET
    form = CollectionForm(instance=coleccion)
    return render(request, "editar_coleccion_modal.html", {
        "form": form,
        "coleccion": coleccion,
        "bloqueado_publica": bloqueado_publica
    })






@login_required
def eliminar_coleccion(request, id):
    """
    Eliminar vía POST. Retorna 405 si no es POST.
    """
    if request.method != "POST":
        return HttpResponseForbidden("Método no permitido")

    coleccion = get_object_or_404(Collection, id=id, owner=request.user)
    coleccion.delete()
    messages.success(request, "Colección eliminada correctamente.")
    # Si quieres devolver JSON:
    return JsonResponse({"ok": True})
from .forms import BeybladeForm
from .models import Beyblade, CollectionItem
from django.http import HttpResponseBadRequest

@login_required
def crear_beyblade(request):
    if request.method == "POST":
        form = BeybladeForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Beyblade creado exitosamente.")
            return redirect("Coleccion:list_colecciones")
    else:
        form = BeybladeForm()

    return render(request, "crear_beyblade.html", {
        "form": form
    })

@login_required
def agregar_beyblade(request, id):
    coleccion = get_object_or_404(Collection, id=id, owner=request.user)

    if request.method == "POST":
        form = BeybladeForm(request.POST, request.FILES)
        if form.is_valid():
            bey = form.save()

            CollectionItem.objects.create(
                coleccion=coleccion,
                beyblade=bey,
                cantidad=1
            )

            messages.success(request, "Beyblade añadido a la colección.")
            return redirect("Coleccion:list_colecciones")

    else:
        form = BeybladeForm()

    return render(request, "crear_beyblade.html", {
        "form": form,
        "coleccion": coleccion
    })

@login_required
def ver_beyblades(request, id):
    coleccion = get_object_or_404(Collection, id=id, owner=request.user)
    items = coleccion.items.select_related("beyblade")  # Optimizado

    return render(request, "ver_beyblades.html", {
        "coleccion": coleccion,
        "items": items
    })
