from django.contrib.auth.views import LoginView
from django.forms import ValidationError
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from User.forms import CustomUserCreationForm
from User.forms import UserProfile
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.contrib import messages
from django.contrib.auth.views import LoginView, PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView 
from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth.forms import UserCreationForm
from User.forms import CustomUserCreationForm
from User.forms import UserProfile
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, SetPasswordForm
from django.contrib.auth import login, get_user_model
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.contrib import messages
from django.contrib.sites.shortcuts import get_current_site
from django.shortcuts import render, redirect
from Post.models import Post
from Post.forms import PostForm
import os
from django.shortcuts import render, redirect
from django.contrib import messages
from Group.forms import EditGroupForm


def pagina_inicio(request):
    
    # Si ya inició sesión → redirigir según tipo de cuenta
    if request.user.is_authenticated:

        # Intentar detectar si es tienda
        try:
            tienda = request.user.storeprofile
            return redirect("User:dashboard_tienda")
        except:
            pass

        # Intentar detectar si es usuario normal
        try:
            perfil = request.user.userprofile
            return redirect("User:dashboard")
        except:
            pass

        # Si por algún motivo no tiene perfil (raro)
        return redirect("User:login")

    # Si NO está autenticado → mostrar homepage normal
    return render(request, "Homepage.html", {"is_homepage": True})



from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login
from django.shortcuts import redirect, render
from .models import UserProfile

from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login
from django.contrib import messages
from django.shortcuts import redirect, render
from .models import UserProfile

from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login
from django.contrib import messages
from django.shortcuts import redirect, render
from .models import UserProfile

def custom_login(request):
    
    if request.user.is_authenticated:
        # Ya está logueado → detectar perfil
        return redirect_user_dashboard(request, request.user)

    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            # Redirección automática según tipo de cuenta
            return redirect_user_dashboard(request, user)

        else:
            messages.error(request, " Usuario o contraseña incorrectos.")
            return render(request, "login.html", {"form": form})

    else:
        form = AuthenticationForm()

    return render(request, "login.html", {"form": form})



def redirect_user_dashboard(request, user):
    """Detecta si el usuario es TIENDA o JUGADOR y redirige."""

    # 1) Intentar usuario normal
    try:
        perfil_usuario = user.userprofile

        if perfil_usuario.tipo_cuenta == "usuario":
            messages.success(request, "Inicio de sesión correcto como JUGADOR ")
            return redirect("User:dashboard")

    except UserProfile.DoesNotExist:
        pass

    # 2) Intentar tienda
    try:
        perfil_tienda = user.storeprofile

        if perfil_tienda.tipo_cuenta == "tienda":
            messages.success(request, "Inicio de sesión correcto como TIENDA ")
            return redirect("User:dashboard_tienda")

    except StoreProfile.DoesNotExist:
        pass

    # 3) Si no tiene ningún perfil
    messages.error(request, "No se encontró un perfil asociado a esta cuenta.")
    return redirect("User:login")

##Redireccionar si ya está autenticado

def redirect_if_authenticated(request):
    """Si el usuario ya inició sesión, redirige según su perfil."""
    if request.user.is_authenticated:
        try:
            # PERFIL TIENDA
            if hasattr(request.user, "storeprofile"):
                return redirect("User:dashboard_tienda")
        except:
            pass

        try:
            # PERFIL USUARIO
            if hasattr(request.user, "userprofile"):
                return redirect("User:dashboard")
        except:
            pass

        # Si no tiene perfil
        return redirect("User:dashboard")

    return None  # Si no está logeado, continuar normalmente


# FUNCION DE REGISTRO
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages

from .forms import RegisterUserForm, RegisterStoreForm
from .models import UserProfile, StoreProfile

from User.forms import CustomUserCreationForm


from django.contrib import messages
from django.contrib.auth.models import User
from django.db import IntegrityError

def register(request):
    
    # Si ya inició sesión -> redirigir según perfil (tienda o usuario)
    if request.user.is_authenticated:
        try:
            # Si tiene perfil de tienda, enviar a dashboard_tienda
            _ = request.user.storeprofile
            return redirect("User:dashboard_tienda")
        except StoreProfile.DoesNotExist:
            pass

        try:
            # Si tiene perfil de usuario, enviar a dashboard
            _ = request.user.userprofile
            return redirect("User:dashboard")
        except UserProfile.DoesNotExist:
            pass

        # Fallback
        return redirect("User:dashboard")

    tipo = request.GET.get("tipo", "usuario")

    if request.method == "POST":

        # Elegimos formulario según el tipo de cuenta
        if request.POST.get("tipo_cuenta") == "tienda":
            form = RegisterStoreForm(request.POST)
        else:
            form = RegisterUserForm(request.POST)

        if form.is_valid():

            email = form.cleaned_data["email"]

            # --- VALIDAR SI EL EMAIL YA EXISTE ---
            if User.objects.filter(email=email).exists():
                messages.error(request, "❌ El correo ya está registrado.")
                return render(request, "register.html", {"form": form, "tipo": tipo})

            try:
                user = form.save()

                # Crear perfiles
                if request.POST.get("tipo_cuenta") == "tienda":
                    StoreProfile.objects.create(
                        user=user,
                        email=email,
                        tipo_cuenta="tienda",
                        nombre_tienda=form.cleaned_data["nombre_tienda"],
                        descripcion=form.cleaned_data["descripcion"],
                        direccion=form.cleaned_data["direccion"],
                        telefono=form.cleaned_data["telefono"],
                        sitio_web=form.cleaned_data["sitio_web"]
                    )
                else:
                    UserProfile.objects.create(
                        user=user,
                        email=email,
                        tipo_cuenta="usuario",
                        estilo_beyblade=form.cleaned_data["estilo_beyblade"],
                    )

            except IntegrityError:
                messages.error(request, " Este correo ya está asociado a otra cuenta.")
                return render(request, "register.html", {"form": form, "tipo": tipo})

            login(request, user)
            return redirect("User:dashboard")

    else:
        form = RegisterUserForm() if tipo == "usuario" else RegisterStoreForm()

    return render(request, "register.html", {"form": form, "tipo": tipo})


##REGISTO TIENDA - CREACION DE PERFIL TIENDA Y USUARIO


def register_store(request):
    if request.method == "POST":
        form = RegisterStoreForm(request.POST)

        if form.is_valid():
            try:
                # Crear usuario
                user = form.save(commit=False)
                user.email = form.cleaned_data["email"]
                user.save()

                # Crear perfil de tienda
                StoreProfile.objects.create(
                    user=user,
                    email=form.cleaned_data["email"],
                    tipo_cuenta="tienda",
                    nombre_tienda=form.cleaned_data["nombre_tienda"],
                    descripcion=form.cleaned_data["descripcion"],
                    direccion=form.cleaned_data["direccion"],
                    telefono=form.cleaned_data["telefono"],
                    sitio_web=form.cleaned_data["sitio_web"],
                )

                messages.success(request, "¡Tienda registrada correctamente!")
                return redirect("User:login")

            except IntegrityError:
                messages.error(request, "Este correo ya está registrado.")
        
        else:
            messages.error(request, "Por favor corrige los errores del formulario.")

    else:
        form = RegisterStoreForm()

    return render(request, "registerStore.html", {"form": form})





@login_required
def dashboard(request):
    user = request.user

    try:
        perfil = user.userprofile
    except UserProfile.DoesNotExist:
        messages.error(request, "No se encontró un perfil asociado.")
        return redirect("User:login")

    # Normalizar valores vacíos (fallbacks)
    if not perfil.estilo_beyblade:
        perfil.estilo_beyblade = "no_definido"

    if not perfil.localidad:
        perfil.localidad = "No definida"

    if perfil.tipos_favoritos == []:
        perfil.tipos_favoritos = ["No elegido"]

    if perfil.generaciones_favoritas == []:
        perfil.generaciones_favoritas = ["No elegido"]

    context = {
        "user": user,
        "perfil": perfil,
        "navbar_open": True,
    }
    return render(request, "dashboard.html", context)

#dashboard tienda
from Store.models import Product
from ShoppingCart.models import Order, OrderItem
from django.db.models import Sum
@login_required
def dashboard_tienda(request):
    try:
        tienda = request.user.storeprofile
    except StoreProfile.DoesNotExist:
        messages.error(request, "Esta cuenta no tiene un perfil de tienda.")
        return redirect("User:dashboard")

    # función interna para agregar separadores
    def con_puntos(numero):
        try:
            numero = int(numero)
            return f"{numero:,}".replace(",", ".")
        except:
            return numero

    # Productos listados
    productos = Product.objects.filter(tienda=tienda)

    # Todas las órdenes
    ordenes = Order.objects.filter(tienda=tienda)

    total_ordenes = ordenes.count()

    from django.utils import timezone
    ahora = timezone.now()

    ordenes_mes = ordenes.filter(
        fecha_creacion__year=ahora.year,
        fecha_creacion__month=ahora.month
    ).count()

    ventas_totales_raw = ordenes.filter(
        estado__in=["paid", "processing", "shipped", "delivered", "completed"]
    ).aggregate(total=Sum("total"))["total"] or 0

    ventas_mes_raw = ordenes.filter(
        estado__in=["paid", "processing", "shipped", "delivered", "completed"],
        fecha_creacion__year=ahora.year,
        fecha_creacion__month=ahora.month
    ).aggregate(total=Sum("total"))["total"] or 0

    # Finanzas
    saldo_disponible_raw = tienda.saldo_pagado
    saldo_bloqueado_raw = tienda.saldo_pendiente
    saldo_total_raw = saldo_disponible_raw + saldo_bloqueado_raw

    # convertir a formato con puntos
    ventas_totales = con_puntos(ventas_totales_raw)
    ventas_mes = con_puntos(ventas_mes_raw)
    saldo_disponible = con_puntos(saldo_disponible_raw)
    saldo_bloqueado = con_puntos(saldo_bloqueado_raw)
    saldo_total = con_puntos(saldo_total_raw)

    top_vendidos = (
        OrderItem.objects
        .filter(orden__tienda=tienda)
        .values("producto__nombre")
        .annotate(total_vendidos=Sum("cantidad"))
        .order_by("-total_vendidos")[:3]
    )

    return render(request, "dashboard_tienda.html", {
        "tienda": tienda,
        "productos": productos,
        "total_ordenes": total_ordenes,
        "ordenes_mes": ordenes_mes,

        "ventas_totales": ventas_totales,
        "ventas_mes": ventas_mes,

        "saldo_disponible": saldo_disponible,
        "saldo_bloqueado": saldo_bloqueado,
        "saldo_total": saldo_total,

        "top_vendidos": top_vendidos,
    })



    
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from ShoppingCart.models import Order

@login_required
def mis_ordenes(request):
    ordenes = Order.objects.filter(user=request.user).order_by("-fecha_creacion")

    return render(request, "mis_ordenes.html", {"ordenes": ordenes})


@login_required
def detalle_orden_usuario(request, order_id):
    orden = get_object_or_404(Order, id=order_id, user=request.user)

    disputa = getattr(orden, "dispute", None)

    ya_apelo = False
    puede_apelar = False

    if disputa:
        # si el usuario ya apeló
        ya_apelo = disputa.appeals.filter(usuario=request.user).exists()

        # solo puede apelar SI:
        # 1) existe disputa
        # 2) el usuario no creó la disputa
        # 3) el usuario aún no apeló
        if disputa.creado_por != request.user and not ya_apelo:
            puede_apelar = True

    return render(request, "detalle_orden_usuario.html", {
        "orden": orden,
        "disputa": disputa,
        "ya_apelo": ya_apelo,
        "puede_apelar": puede_apelar,
    })





# FUNCION DE PERFIL ############
@login_required
def dashboardANTIGUO(request):
    # Obtener el usuario que hizo la solicitud al iniciar sesión
    user = request.user
    # Obtener el perfil de usuario asociado
    user_profile = user.userprofile

    try:
        # Intenta cargar el nivel de dominio del usuario desde JSON
        dominions = json.loads(user_profile.nivel_de_dominio)
    except (json.JSONDecodeError, TypeError):
        # Si hay un error al cargar JSON, establece un diccionario vacío
        dominions = {}

    # Publicacion formulario
    if request.method == 'POST' and 'publicar' in request.POST:
        post_form = PostForm(request.POST, request.FILES)

        if post_form.is_valid():
            # Si el formulario de publicación es válido
            new_post = post_form.save(commit=False)
            new_post.autor = user

            if 'archivo_adjunto' in request.FILES:
                archivo_adjunto = request.FILES['archivo_adjunto']

                # Validar la extensión del archivo
                allowed_extensions = ['.xlsx', '.xls', '.doc', '.docx', '.pdf','.pptx','.mpp']
                file_extension = os.path.splitext(archivo_adjunto.name)[1]

                if file_extension not in allowed_extensions:
            # Agrega un mensaje de error al formulario
                    post_form.add_error('archivo_adjunto', "Tipo de archivo no permitido. Solo se permiten archivos de Excel, Word, PDF, PPTX y project")
                else:
                    new_post.nombre_archivo = archivo_adjunto.name
                    new_post.save()
                    messages.success(request, 'La publicación se ha subido exitosamente.')
                    post_form = PostForm()
            else:
                pass
        else:
            pass  # Hacer algo si el formulario no es válido, como mostrar un mensaje de error

    else:
        post_form = PostForm()

    # Filtrar las publicaciones del usuario actual
    posts = Post.objects.filter(autor=user).order_by('-fecha_publicacion')

    # Preparar el contexto para la plantilla
    context = {
        'user': user,
        'dominions': dominions,
        'post_form': post_form,
        'posts': posts,
    }

    # Renderizar la plantilla 'dashboard.html' con el contexto y devolver la respuesta
    return render(request, 'dashboard.html', context)

from django.shortcuts import get_object_or_404, redirect

from django.contrib import messages

def eliminar_publicacion(request, publicacion_id):
    # Obtén la publicación que deseas eliminar
    publicacion = get_object_or_404(Post, id=publicacion_id)

    # Verifica si el usuario actual es el autor de la publicación o tiene permisos adecuados
    if request.user == publicacion.autor:
        # Elimina la publicación
        publicacion.delete()

        # Agrega un mensaje de éxito
        messages.success(request, 'Publicación eliminada correctamente.')

        # Redirige a la página de perfil o a donde desees después de eliminar
        return redirect('User:dashboard')  # Reemplaza 'User:perfil' con la URL correcta
    else:
        # Maneja el caso en el que el usuario no está autorizado para eliminar la publicación
        return redirect('User:dashboard')  # Puedes redirigir a la página de perfil o mostrar un mensaje de error
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from PostGroup.models import PostGroup

def eliminar_publicacion_grupo(request, publicacion_id):
    # Obtén la publicación que deseas eliminar
    publicacion = get_object_or_404(PostGroup, id=publicacion_id)
    
    # Obten el ID del grupo al que pertenece la publicación
    group_id = publicacion.grupo.id

    # Verifica si el usuario actual es el autor de la publicación o un administrador del grupo
    if request.user == publicacion.autor or request.user == publicacion.grupo.administrador:
        # Elimina la publicación
        publicacion.delete()

        # Agrega un mensaje de éxito
        messages.success(request, 'Publicación eliminada correctamente.')

        # Redirige al grupo desde el que se eliminó la publicación
        return redirect('User:group_detail', group_id=group_id)
    else:
        # Maneja el caso en el que el usuario no está autorizado para eliminar la publicación
        return redirect('User:dashboard')   # Puedes redirigir a la página de perfil o mostrar un mensaje de error


# Logout cutomizado con contrib.auth 
from django.contrib.auth import logout
def custom_logout(request):
    logout(request)
    return redirect('User:login') 



from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

import json
@login_required


# vistas de recuperar contraseña
def password_reset_request(request):
    if request.method == 'POST':
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            user_model = get_user_model()
            email = form.cleaned_data['email']
            try:
                user = user_model.objects.get(email=email)
            except user_model.DoesNotExist:
             
                return render(request, 'recover.html', {'form': form, 'success_message': True})
            
            # Genera un token único para el usuario
            token = default_token_generator.make_token(user)

            # Crea el enlace de restablecimiento de contraseña
            uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
            domain = get_current_site(request).domain
            reset_url = f'http://{domain}/recover/confirm/{uidb64}/{token}/'


            # Construye el mensaje de correo electrónico
            subject = 'Restablecer contraseña'
            message = render_to_string('reset_password_email.html', {
                'user': user,
                'reset_url': reset_url,
                
            })
# Construye el mensaje de correo electrónico
        subject = 'Restablecer contraseña'
        message = '''
    <html>
    <body>
        <p>Hola {0},</p>
        <p>Recibiste este correo electrónico porque solicitaste restablecer tu contraseña en nuestro sitio web.</p>
        <p>Para cambiar tu contraseña, haz clic en el siguiente enlace:</p>
        <p><a href="{1}">Restablecer Contraseña</a></p>
        <p>Si no solicitaste este restablecimiento, puedes ignorar este correo electrónico y tu contraseña seguirá siendo la misma.</p>
        <p>Gracias,<br>El equipo de nuestro sitio web</p>
    </body>
    </html>
    '''.format(user.username, reset_url)

            # Envía el correo electrónico
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email], html_message=message)

            # Puedes mostrar un mensaje de éxito o redirigir a una página de éxito
        return render(request, 'recover_done.html')


    else:
        form = PasswordResetForm()

    return render(request, 'recover.html', {'form': form})
  
def password_reset_done(request):
    
    return render(request, 'recover_done.html')

def password_reset_confirm(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = get_user_model().objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, get_user_model().DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                # Actualizar la contraseña del usuario
                form.save()

               # Redirigir a la página de éxito después de restablecer la contraseña
                return render(request, 'recover_complete.html')
        else:
            form = SetPasswordForm(user)

        return render(request, 'recover_confirm.html', {'form': form, 'uidb64': uidb64, 'token': token})
    else:
        return render(request, 'recover_confirm_invalid.html')

def password_reset_complete(request):
   
    return render(request, 'recover_complete.html')

# Vistas de Creacion de grupo

from django.shortcuts import render, redirect
from Group.forms import GroupCreationForm
from Group.models import Group


# CREACION DE GRUPOS

def create_group(request):
    if request.method == 'POST':
        form = GroupCreationForm(request.POST)
        if form.is_valid():
            group = form.save(commit=False)
            group.administrador = request.user  # Asignar el administrador del grupo
            group.save()
            form.save_m2m()  # Guardar los miembros del grupo
            return redirect('Group:group_detail', group_id=group.pk)  # Redirigir a la página de detalles del grupo
    else:
        form = GroupCreationForm()

    return render(request, 'create_group.html', {'form': form})

# PERFIL DEL
from django.shortcuts import render, get_object_or_404
from PostGroup.models import PostGroup
from PostGroup.forms import PostGroupForm



def group_detail(request, group_id):
    group = get_object_or_404(Group, pk=group_id)
    
    # Obtén las publicaciones del grupo
    posts = PostGroup.objects.filter(grupo=group)
    
    if request.method == 'POST' and 'publicar' in request.POST:
        post_form = PostGroupForm(request.POST, request.FILES)
        
        if post_form.is_valid():
            new_post = post_form.save(commit=False)
            new_post.autor = request.user
            new_post.grupo = group  # Actualiza el campo de grupo
            new_post.save()
            messages.success(request, 'La publicación se ha subido exitosamente.')
            post_form = PostGroupForm()
    
    else:
        post_form = PostGroupForm()
    
    return render(request, 'group_detail.html', {'group': group, 'post_form': post_form, 'posts': posts})



# ADMINISTRACION DE GRUPOS 

from django.shortcuts import render, redirect
from Group.models import Group
from django.db.models import Q


from django.shortcuts import render, redirect
from Group.models import Group, GroupInvitation

def administrar_grupos(request):
    # Obtener grupos que el usuario administra
    grupos_administrados = Group.objects.filter(administrador=request.user)

    # Obtener grupos a los que el usuario pertenece y no administra
    grupos_pertenecientes = Group.objects.filter(miembros=request.user).exclude(administrador=request.user)

    # Obtener las invitaciones pendientes del usuario
    invitations = GroupInvitation.objects.filter(nombre_de_usuario=request.user, accepted=False)

    if request.method == 'POST':
        buscar_grupo = request.POST.get('buscar_grupo', None)
        if buscar_grupo:
            # Realizar la búsqueda de grupos por nombre
            grupos_encontrados = Group.objects.filter(nombre__icontains=buscar_grupo)
        else:
            grupos_encontrados = None
    else:
        grupos_encontrados = None

    return render(request, 'administrar_grupos.html', {
        'grupos_administrados': grupos_administrados,
        'grupos_pertenecientes': grupos_pertenecientes,
        'grupos_encontrados': grupos_encontrados,
        'invitations': invitations,  # Agrega las invitaciones pendientes al contexto
    })


# Invitaciones

from django import forms
from Group.models import GroupInvitation
from Group.forms import GroupInvitationForm


from django.shortcuts import render, redirect, get_object_or_404
from Group.models import Group
from Group.forms import GroupInvitationForm

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.models import User
from Group.models import Group, GroupInvitation

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.models import User
from Group.models import Group, GroupInvitation

def enviar_invitacion_grupo(request, group_id):
    group = get_object_or_404(Group, pk=group_id)

    if request.method == 'POST':
        form = GroupInvitationForm(request.POST)
        if form.is_valid():
            nombre_usuario = form.cleaned_data['nombre_de_usuario']
            try:
                user_to_invite = User.objects.get(username=nombre_usuario)

                if user_to_invite in group.miembros.all():
                    messages.error(request, 'El usuario ya es miembro del grupo.', extra_tags='alert-danger')
                else:
                    if user_to_invite == group.administrador:
                        messages.error(request, 'No puedes invitarte a ti mismo, ya eres el administrador del grupo.', extra_tags='alert-danger')
                    else:
                        existing_invitation = GroupInvitation.objects.filter(
                            group=group, nombre_de_usuario=nombre_usuario, accepted=False
                        )
                        if existing_invitation.exists():
                            messages.error(request, 'Ya existe una invitación pendiente para este usuario en el grupo.', extra_tags='alert-danger')
                        else:
                            invitation = form.save(commit=False)
                            invitation.group = group
                            invitation.sender = request.user
                            invitation.nombre_de_usuario = user_to_invite
                            invitation.save()
                            messages.success(request, 'Invitación enviada correctamente.')

                return redirect('User:group_detail', group_id)
            except User.DoesNotExist:
                form.add_error('nombre_de_usuario', 'Usuario no encontrado')

    else:
        form = GroupInvitationForm()

    return render(request, 'enviar_invitacion_grupo.html', {'form': form, 'group': group})




from django.contrib import messages

def aceptar_invitacion(request, invitation_id):
    invitation = get_object_or_404(GroupInvitation, pk=invitation_id)
    group = invitation.group

    # Agregar al usuario al grupo
    group.miembros.add(request.user)
    invitation.accepted = True
    invitation.save()

    # Agregar un mensaje de éxito con el nombre del grupo
    messages.success(request, f'Te has unido al grupo "{group.nombre}" correctamente.')

    return redirect('User:group_detail', group_id=group.id)



def rechazar_invitacion(request, invitation_id):
    invitation = get_object_or_404(GroupInvitation, pk=invitation_id)
    invitation.delete()  # Elimina la invitación de la base de datos
    messages.success(request, 'Invitación rechazada correctamente.')  # Agrega un mensaje de éxito
    return redirect('User:administrar_grupos')  # Redirige al usuario a donde prefieras

def abandonar_grupo(request, group_id):
    # Obtén el grupo al que el usuario desea salir
    group = get_object_or_404(Group, pk=group_id)

    # Verifica si el usuario es un miembro del grupo
    if request.user in group.miembros.all():
        # Quita al usuario del grupo
        group.miembros.remove(request.user)
        messages.success(request, f'Te has retirado del grupo "{group.nombre}" correctamente.')
    else:
        messages.error(request, 'No eres miembro de este grupo.')

    return redirect('User:administrar_grupos')

def group_members(request, group_id):
    group = get_object_or_404(Group, id=group_id)
    members = group.miembros.all()
    return render(request, 'group_members.html', {'group': group, 'members': members})


@login_required
def eliminar_miembro(request, group_id, member_id):
    group = Group.objects.get(id=group_id)
    member = group.miembros.get(id=member_id)
    
    if request.user == group.administrador:
        # Verificar que el usuario actual sea el administrador del grupo
        group.miembros.remove(member)
        return redirect('User:group_members', group_id=group_id)
    else:
        # Manejar el caso en el que el usuario no esté autorizado para eliminar al miembro
        return redirect('User:dashboard')


@login_required
def editar_grupo(request, group_id):
    group = Group.objects.get(id=group_id)

    if request.method == 'POST':
        form = EditGroupForm(request.POST, instance=group)
        if form.is_valid():
            form.save()
            messages.success(request, 'Grupo actualizado correctamente.')
            return redirect('User:group_detail', group_id=group.id)
    else:
        form = EditGroupForm(instance=group)

    return render(request, 'editar_grupo.html', {'form': form})

