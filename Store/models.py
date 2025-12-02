from django.db import models
from User.models import StoreProfile
from django.contrib.auth.models import User
from User.models import StoreProfile

class StoreVisit(models.Model):
    store = models.ForeignKey(StoreProfile, on_delete=models.CASCADE, related_name="visitas")
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    ip = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Visita a {self.store.nombre_tienda} - {self.timestamp}"

class StoreFollower(models.Model):
    store = models.ForeignKey(StoreProfile, on_delete=models.CASCADE, related_name="seguidores")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("store", "user")

    def __str__(self):
        return f"{self.user.username} sigue {self.store.nombre_tienda}"


class Product(models.Model):

    CATEGORIAS = [
        ("beyblade", "Beyblades"),
        ("accesorios", "Accesorios"),
        ("estadios", "Estadios / Beystadiums"),
        ("lanzadores", "Lanzadores / Launchers"),
        ("repuestos", "Repuestos / Parts"),
    ]

    SUBCATEGORIAS = [
        # BEYBLADES
        ("burst", "Burst"),
        ("metal_fight", "Metal Fight"),
        ("plastic", "Plastic Generation"),
        ("hms", "HMS"),

        # ACCESORIOS
        ("grips", "Grips"),
        ("string_launcher", "String Launchers"),
        ("ripcord", "Ripcord Launchers"),
        ("custom_kit", "Custom Kits"),

        # ESTADIOS
        ("estadio_burst", "Estadio Burst"),
        ("estadio_metal", "Estadio Metal"),
        ("arena", "Arena / Bowl"),

        # REPUESTOS
        ("layer", "Layer / Energy Layer"),
        ("disk", "Disk / Forge Disk"),
        ("driver", "Driver / Performance Tip"),
        ("other_parts", "Otras piezas"),
    ]

    tienda = models.ForeignKey(StoreProfile, on_delete=models.CASCADE, related_name="productos")

    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)

    categoria = models.CharField(max_length=40, choices=CATEGORIAS)
    subcategoria = models.CharField(max_length=40, choices=SUBCATEGORIAS)

    imagen = models.ImageField(upload_to="productos/", blank=True)

    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} ({self.tienda.nombre_tienda})"

from django.db import models
from django.conf import settings

class Competencia(models.Model):
    tienda = models.ForeignKey(
        "User.StoreProfile",
        on_delete=models.CASCADE,
        related_name="competencias"
    )

    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    cupo_maximo = models.PositiveIntegerField(default=0)
    precio_inscripcion = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    estado = models.CharField(
        max_length=20,
        choices=[
            ("pendiente", "Pendiente"),
            ("abierta", "Inscripciones Abiertas"),
            ("cerrada", "Inscripciones Cerradas"),
            ("finalizada", "Finalizada"),
        ],
        default="pendiente"
    )
    creada_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

# Store/models.py
from django.db import models
from User.models import UserProfile
from django.utils import timezone

class Participacion(models.Model):
    competencia = models.ForeignKey(
        "Store.Competencia",
        on_delete=models.CASCADE,
        related_name="participaciones"
    )
    usuario = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        related_name="participaciones"
    )
    fecha = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ("competencia", "usuario")

    def __str__(self):
        return f"{self.usuario.user.username} en {self.competencia.nombre}"
