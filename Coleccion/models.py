# models.py
from django.db import models
from django.contrib.auth.models import User



#COLECCIÓN DEL USUARIO

# models.py
from django.db import models
from django.contrib.auth.models import User

class Collection(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="colecciones")
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    TIPO_COLECCION_CHOICES = [
        ("burst", "Beyblade Burst"),
        ("metal_fight", "Beyblade Metal Fight"),
        ("hms", "Beyblade HMS"),
        ("plastic_gen", "Beyblade Plastic Gen"),
        ("mixta", "Colección Mixta"),
        ("otra", "Otro tipo"),
    ]
    tipo_coleccion = models.CharField(max_length=20, choices=TIPO_COLECCION_CHOICES)
    PRIVACIDAD_CHOICES = [
        ("publica", "Pública"),
        ("privada", "Privada"),
    ]
    privacidad = models.CharField(max_length=10, choices=PRIVACIDAD_CHOICES, default="privada")

    imagen_portada = models.ImageField(
        upload_to="colecciones_portadas/",
        blank=True,
        null=True,
        max_length=100,
        error_messages={
            "max_length": "El nombre del archivo es demasiado largo. Máximo permitido: 100 caracteres."
        }
    )


    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} ({self.owner.username})"
    
    

class Beyblade(models.Model):
    nombre = models.CharField(max_length=120)
    GENERACION_CHOICES = [
        ("burst", "Burst"),
        ("metal_fight", "Metal Fight"),
        ("hms", "HMS"),
        ("plastic", "Plastic Gen"),
    ]
    generacion = models.CharField(max_length=20, choices=GENERACION_CHOICES)
    TIPO_CHOICES = [
        ("ataque", "Ataque"),
        ("defensa", "Defensa"),
        ("resistencia", "Resistencia"),
        ("equilibrio", "Equilibrio"),
    ]
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    fabricante = models.CharField(max_length=50, default="Takara Tomy")
    serie = models.CharField(max_length=100, blank=True, null=True)
    parte1 = models.CharField(max_length=100, blank=True)
    parte2 = models.CharField(max_length=100, blank=True)
    parte3 = models.CharField(max_length=100, blank=True)
    RAREZA_CHOICES = [
        ("comun", "Común"),
        ("raro", "Raro"),
        ("super_raro", "Super Raro"),
        ("edicion_limitada", "Edición Limitada"),
        ("premium", "Premium"),
    ]
    rareza = models.CharField(max_length=20, choices=RAREZA_CHOICES, blank=True, null=True)
    imagen = models.ImageField(upload_to="beyblades/", blank=True, null=True)

    def __str__(self):
        return self.nombre


# --------------------------------------------------
# 3. ÍTEM DENTRO DE UNA COLECCIÓN
# --------------------------------------------------
class CollectionItem(models.Model):
    coleccion = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name="items")
    beyblade = models.ForeignKey(Beyblade, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)
    CONDICION_CHOICES = [
        ("nuevo", "Nuevo"),
        ("casi_nuevo", "Casi nuevo"),
        ("usado", "Usado"),
        ("muy_usado", "Muy usado"),
    ]
    condicion = models.CharField(max_length=20, choices=CONDICION_CHOICES, default="nuevo")
    notas = models.TextField(blank=True, null=True)
    foto_personal = models.ImageField(upload_to="colecciones_items/", blank=True, null=True)
    fecha_agregado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.beyblade.nombre} en {self.coleccion.nombre}"
