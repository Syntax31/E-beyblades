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


from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .models import UserProfile, StoreProfile
from .forms import EditUserProfileForm


from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import UserProfile
from .forms import EditUserProfileForm


@login_required
def editar_perfil(request):

    profile = request.user.userprofile

    if request.method == "POST":
        form = EditUserProfileForm(request.POST, request.FILES, instance=profile)

        if form.is_valid():
            data = form.cleaned_data
            
            # JSONFields deben guardarse como listas reales
            profile.tipos_favoritos = data["tipos_favoritos"]
            profile.generaciones_favoritas = data["generaciones_favoritas"]

            form.save()
            profile.save()

            messages.success(request, "Perfil actualizado correctamente.")
            return redirect("User:editar_perfil")
    else:
        form = EditUserProfileForm(
            instance=profile,
            initial={
                "tipos_favoritos": profile.tipos_favoritos,
                "generaciones_favoritas": profile.generaciones_favoritas,
            }
        )

    return render(request, "editar_perfil.html", {
        "form": form,
        "profile": profile,
    })

@login_required
def ver_ofertas(request, trade_id):
    # Obtenemos el trade
    trade = get_object_or_404(Trade, id=trade_id)
    
    # SEGURIDAD: Solo el dueño puede ver sus ofertas
    if trade.usuario != request.user:
        messages.error(request, "No tienes permiso para ver esto.")
        return redirect('User:lista_intercambios')
        
    # Obtenemos las ofertas relacionadas
    ofertas = trade.ofertas.all().order_by('-fecha_creacion')
    
    return render(request, "ver_ofertas.html", {
        "trade": trade,
        "ofertas": ofertas
    })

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
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Trade, TradeOffer
from django.contrib.auth.decorators import login_required


@login_required
def aceptar_oferta(request, oferta_id):
    oferta = get_object_or_404(TradeOffer, id=oferta_id)

    # Seguridad: solo el dueño del trade puede aceptar
    if oferta.trade.usuario != request.user:
        messages.error(request, "No puedes aceptar ofertas de un trade que no es tuyo.")
        return redirect("User:lista_intercambios")

    # Cambiar estados
    oferta.trade.estado = "acordado"
    oferta.trade.save()

    messages.success(request, "¡Oferta aceptada! Contacta al usuario para coordinar el intercambio.")
    return redirect("User:ver_ofertas", trade_id=oferta.trade.id)



@login_required
def rechazar_oferta(request, oferta_id):
    oferta = get_object_or_404(TradeOffer, id=oferta_id)

    # Solo el dueño del trade puede rechazar ofertas
    if oferta.trade.usuario != request.user:
        messages.error(request, "No puedes rechazar esta oferta.")
        return redirect("User:lista_intercambios")

    # ❌ NO BORRAR trade
    # trade = oferta.trade  <-- no tocarlo

    oferta.delete()  # Solo borrar la oferta
 
    messages.success(request, "Oferta rechazada correctamente.")
    return redirect("User:ver_ofertas", trade_id=oferta.trade.id)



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
        form = RegisterStoreForm(request.POST, request.FILES)

        if form.is_valid():
            try:
                user = form.save(commit=False)
                user.email = form.cleaned_data["email"]
                user.save()

                StoreProfile.objects.create(
                    user=user,
                    email=form.cleaned_data["email"],
                    tipo_cuenta="tienda",
                    nombre_tienda=form.cleaned_data["nombre_tienda"],
                    descripcion=form.cleaned_data["descripcion"],
                    direccion=form.cleaned_data["direccion"],
                    telefono=form.cleaned_data["telefono"],
                    sitio_web=form.cleaned_data["sitio_web"],
                    foto_tienda=form.cleaned_data.get("foto_tienda"),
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

    # Normalizar valores vacíos
    if not perfil.estilo_beyblade:
        perfil.estilo_beyblade = "no_definido"

    if not perfil.localidad:
        perfil.localidad = "No definida"

    if perfil.tipos_favoritos == []:
        perfil.tipos_favoritos = ["No elegido"]

    if perfil.generaciones_favoritas == []:
        perfil.generaciones_favoritas = ["No elegido"]

    # 🔥 Obtener solo colecciones PUBLICAS del usuario
    colecciones_publicas = user.colecciones.filter(privacidad="publica")

    context = {
        "user": user,
        "perfil": perfil,
        "colecciones_publicas": colecciones_publicas,  # ← ÉSTAS SE USAN EN EL HTML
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

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.models import User
from Coleccion.models import Collection
from User.models import UserProfile

def buscar_usuario(request):
    q = request.GET.get("q", "").strip()

    resultados = []
    if q:
        resultados = User.objects.filter(username__icontains=q)

    return render(request, "buscar_usuario.html", {
        "q": q,
        "resultados": resultados
    })
    
# exchange/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import TradeForm

# exchange/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import TradeForm
from Coleccion.models import CollectionItem

@login_required
def publicar_intercambio(request):

    # Items que pertenecen a colecciones del usuario
    items_usuario = CollectionItem.objects.filter(coleccion__owner=request.user)

    if request.method == "POST":
        form = TradeForm(request.POST, request.FILES)
        form.fields["item_ofrecido"].queryset = items_usuario

        if form.is_valid():
            trade = form.save(commit=False)
            trade.usuario = request.user
            trade.save()

            messages.success(request, "Intercambio publicado correctamente 🎉")
            return redirect("Exchange:lista_intercambios")

    else:
        form = TradeForm()
        form.fields["item_ofrecido"].queryset = items_usuario

    return render(request, "publicar_intercambio.html", {"form": form})
from .models import Trade


from django.db.models import Count # <--- IMPORTANTE: Importar Count

# 1. ACTUALIZA ESTA VISTA EXISTENTE
from .forms import TradeForm, TradeOfferForm
from django.db.models import Count

@login_required
def lista_intercambios(request):
    trades = Trade.objects.filter(estado="abierto").annotate(
        num_ofertas=Count('ofertas')
    ).order_by("-fecha")

    # 👉 Formulario correcto para el modal de crear intercambio
    form = TradeForm()

    # Limitamos el queryset para que solo aparezcan items del usuario
    form.fields["item_ofrecido"].queryset = CollectionItem.objects.filter(
        coleccion__owner=request.user
    )

    return render(request, "lista_intercambios.html", {
        "trades": trades,
        "form": form  # <<--- EL FORM REAL
    })




from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Trade
from .forms import TradeOfferForm

@login_required
def contactar_trade(request, trade_id):
    trade = get_object_or_404(Trade, id=trade_id)
    
    if request.method == 'POST':
        form = TradeOfferForm(request.POST)
        if form.is_valid():
            oferta = form.save(commit=False)
            oferta.trade = trade
            oferta.interesado = request.user
            oferta.save()
            
            # Cambiamos estado del trade a "pendiente" si quieres indicar actividad
            # trade.estado = 'pendiente'
            # trade.save()
            
            messages.success(request, f"¡Tu oferta ha sido enviada a {trade.usuario.username}!")
            return redirect('User:lista_intercambios')
    
    return redirect('User:lista_intercambios')

@login_required
def crear_intercambio(request):

    if request.method == "POST":
        form = TradeForm(request.POST, request.FILES)

        if form.is_valid():
            trade = form.save(commit=False)
            trade.usuario = request.user
            trade.estado = "abierto"
            trade.save()

            messages.success(request, "Intercambio publicado correctamente.")
            return redirect("User:lista_intercambios")

        else:
            messages.error(request, "Corrige los errores del formulario.")

    return redirect("User:lista_intercambios")



from django.shortcuts import render, get_object_or_404
from django.db.models import Count # Importante importar esto
from .models import UserProfile # Asegúrate de importar tus modelos

def perfil_publico(request, username):
    usuario = get_object_or_404(User, username=username)
    
    try:
        perfil = usuario.userprofile
    except UserProfile.DoesNotExist:
        perfil = None

    # Colecciones públicas + Conteo de items (Count)
    colecciones_publicas = usuario.colecciones.filter(privacidad="publica").annotate(
        total_items=Count('items')
    )

    return render(request, "perfil_publico.html", {
        "usuario": usuario,
        "perfil": perfil,
        "colecciones": colecciones_publicas
    })