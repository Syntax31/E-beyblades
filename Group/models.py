from django.db import models


from django.db import models
from django.contrib.auth.models import User

class Group(models.Model):
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField()
    administrador = models.ForeignKey(User, on_delete=models.CASCADE, related_name='grupos_administrados')
    miembros = models.ManyToManyField(User, related_name='grupos_pertenecientes')

    def __str__(self):
        return self.nombre
from django.db import models
from django.contrib.auth.models import User
from .models import Group

class GroupInvitation(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    sender = models.ForeignKey(User, related_name='sent_invitations', on_delete=models.CASCADE)
    nombre_de_usuario = models.CharField(max_length=150)  # Cambiado a "nombre_de_usuario" para mayor claridad
    message = models.TextField(blank=True)
    accepted = models.BooleanField(default=False)
