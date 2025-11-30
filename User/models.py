from django.db import models
from django.contrib.auth.models import User
import json
# MODELO USUARIO, ID SE GENERA SOLA POR DJANGO
# IMPORTAMOS USER DE DJANGO

from django.db import models
from django.contrib.auth.models import User

from django.db import models
from django.contrib.auth.models import User

# -------------------------
# PERFIL BASE (ABSTRACTO)
# -------------------------
class BaseProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    email = models.EmailField(unique=True)
    tipo_cuenta = models.CharField(
        max_length=20,
        choices=[("usuario", "Usuario"), ("tienda", "Tienda")],
        default="usuario"
    )
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True


# -------------------------
# PERFIL USUARIO (Jugadores/Coleccionistas)
# -------------------------
class UserProfile(BaseProfile):
    
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)

    bio = models.TextField(
        max_length=300,
        blank=True,
        default="Aún no has escrito tu biografía."
    )

    localidad = models.CharField(
        max_length=120,
        blank=True,
        default="No definida"
    )

    tipo_blader = models.CharField(
        max_length=50,
        choices=[
            ("agresivo", "Agresivo"),
            ("tecnico", "Técnico"),
            ("competitivo", "Competitivo"),
            ("coleccionista", "Coleccionista"),
            ("casual", "Casual")
        ],
        default="casual"
    )

    estilo_beyblade = models.CharField(
        max_length=50,
        choices=[
            ("ataque", "Ataque"),
            ("defensa", "Defensa"),
            ("resistencia", "Resistencia"),
            ("equilibrio", "Equilibrio"),
            ("no_definido", "No definido")
        ],
        default="no_definido"
    )

    tipos_favoritos = models.JSONField(
        default=list,    # ["Ataque", "Defensa", ...]
        blank=True
    )

    generaciones_favoritas = models.JSONField(
        default=list,    # ["Burst", "X", "Metal Fight"]
        blank=True
    )

    instagram = models.CharField(max_length=120, blank=True, default="")
    tiktok = models.CharField(max_length=120, blank=True, default="")

    def __str__(self):
        return f"Usuario: {self.user.username}"



class StoreProfile(BaseProfile):
    nombre_tienda = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True)
    direccion = models.CharField(max_length=250, blank=True)
    telefono = models.CharField(max_length=25, blank=True)
    sitio_web = models.URLField(blank=True)

    # Atributos del marketplace
    ofrece_delivery = models.BooleanField(default=True)
    ofrece_retiro_en_tienda = models.BooleanField(default=True)
    costo_envio_base = models.DecimalField(max_digits=10, decimal_places=2, default=3000)

    # Marketplace Opción B (SPLIT)
    mp_collector_id = models.CharField(max_length=50, blank=True, null=True)
    mp_connected = models.BooleanField(default=False)

    verificada = models.BooleanField(default=False)
    saldo_pendiente = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    saldo_pagado = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return f"Tienda: {self.nombre_tienda}"
    

    
