from django.db import models
from django.contrib.auth.models import User




class Post(models.Model):
    autor = models.ForeignKey(User, on_delete=models.CASCADE)
    titulo = models.CharField(max_length=255, default="")  # Agrega un valor predeterminado
    contenido = models.TextField()
    archivo_adjunto = models.FileField(upload_to='uploads/', blank=True, null=True)
    nombre_archivo = models.CharField(max_length=255, default="Nombre de archivo por defecto")
    fecha_publicacion = models.DateTimeField(auto_now=True)




    
