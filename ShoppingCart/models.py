from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class ShoppingCart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="carrito")
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    def total_items(self):
        return sum(item.cantidad for item in self.items.all())

    def total_precio(self):
        return sum(item.subtotal() for item in self.items.all())
    
from Store.models import Product

class CartItem(models.Model):
    carrito = models.ForeignKey(ShoppingCart, on_delete=models.CASCADE, related_name="items")
    producto = models.ForeignKey(Product, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)

    fecha_agregado = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("carrito", "producto")  # Evita duplicados

    def subtotal(self):
        return self.producto.precio * self.cantidad

class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="cart")
    created_at = models.DateTimeField(auto_now_add=True)

    def total_items(self):
        return sum(item.quantity for item in self.items.all())

    def __str__(self):
        return f"Carrito de {self.user.username}"

from User.models import StoreProfile
from decimal import Decimal

class Order(models.Model):
    
    ESTADOS = [
        ("pending", "Pendiente"),
        ("paid", "Pagada"),
        ("processing", "Preparando"),
        ("shipped", "Enviada"),
        ("delivered", "Entregada"),
        ("cancelled", "Cancelada"),
        ("refunded", "Reembolsada"),
        ("dispute", "En reclamo"),
        ("received", "Recibida"),
        ("rejected", "Rechazada por la tienda"),
        ("ready_for_pickup", "Listo para retiro"),
        ("picked_up", "Retirado en tienda"),



    ]

    # Usuario comprador
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    # Tienda que vende
    tienda = models.ForeignKey(StoreProfile, on_delete=models.CASCADE)

    # Datos del proceso
    metodo_entrega = models.CharField(max_length=20)  # delivery / retiro

    # Costos
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    costo_envio = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    # Datos del envío
    nombre_receptor = models.CharField(max_length=120, blank=True)
    direccion_envio = models.CharField(max_length=250, blank=True)
    localidad = models.CharField(max_length=120, blank=True)
    referencias_envio = models.TextField(blank=True)
    external_reference = models.CharField(max_length=255, blank=True, null=True)
    mp_payment_id = models.CharField(max_length=255, blank=True, null=True)
    fondos_liberados = models.BooleanField(default=False)
    fecha_liberacion = models.DateTimeField(blank=True, null=True)
    
    #reclamos
   
    reclamo_abierto = models.BooleanField(default=False)
    motivo_reclamo = models.TextField(blank=True, null=True)

    


    # Estado del pedido
    estado = models.CharField(max_length=20, choices=ESTADOS, default="pending")

    # Trazabilidad
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    def monto_vendedor(self):
        """Monto final que recibirá la tienda (sin comisión marketplace)."""
        return self.total * Decimal("0.90")

    def __str__(self):
        return f"Orden #{self.id} - {self.user.username}"



class OrderItem(models.Model):
    orden = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    producto = models.ForeignKey(Product, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.producto.nombre} x {self.cantidad}"

class Dispute(models.Model):
    ESTADOS = [
        ("open", "Abierto"),
        ("waiting_admin", "Esperando resolución admin"),
        ("resolved_buyer", "Resuelto a favor del comprador"),
        ("resolved_seller", "Resuelto a favor del vendedor"),
        ("cancelled", "Cancelado"),
    ]

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="dispute")
    creado_por = models.ForeignKey(User, on_delete=models.CASCADE)
    motivo = models.TextField()
    evidencia = models.ImageField(upload_to="disputas/", blank=True, null=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default="open")
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_resolucion = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Reclamo #{self.id} - Orden {self.order.id}"


class DisputeAppeal(models.Model):   
    dispute = models.ForeignKey("Dispute", on_delete=models.CASCADE, related_name="appeals")
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    comentario = models.TextField()
    evidencia = models.ImageField(upload_to="disputas/appeals/", blank=True, null=True)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Apelación de {self.usuario.username} en reclamo #{self.dispute.id}"
