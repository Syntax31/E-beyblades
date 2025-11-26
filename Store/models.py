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

