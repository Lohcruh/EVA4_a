from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Piano(models.Model):
    id = models.AutoField(primary_key=True)
    Marca = models.CharField(max_length=100, verbose_name='Marca del Piano')
    Modelo = models.CharField(max_length=100, verbose_name='Modelo del Piano')
    precio = models.IntegerField(verbose_name='Precio del Piano', default=0)
    Imagen = models.ImageField(upload_to='imagenes/', verbose_name='Imagen del Piano', null=True, blank=True)
    descripcion = models.TextField(verbose_name='Descripción del Piano', null=True, blank=True)

    def __str__(self):
        fila = 'Marca:' + self.Marca + ' - ' + 'Modelo:' + self.Modelo + ' - ' + 'Descripcion:' + str(self.descripcion)
        return fila

    def delete(self, using=None, keep_parents=False):
        if self.Imagen:
            self.Imagen.storage.delete(self.Imagen.name)
        super().delete()


# Tabla de Ventas/Pedidos asociada al usuario registrado
class Venta(models.Model):
    id = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Usuario')
    fecha_venta = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Venta')
    total = models.IntegerField(verbose_name='Total de la Venta')

    def __str__(self):
        fila = f"Venta #{self.id} - Usuario: {self.usuario.username} - Total: ${self.total}"
        return fila


# Tabla Detalle de Venta (para relacionar qué pianos compró el usuario en cada venta)
class DetalleVenta(models.Model):
    id = models.AutoField(primary_key=True)
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, verbose_name='Venta')
    piano = models.ForeignKey(Piano, on_delete=models.CASCADE, verbose_name='Piano')
    cantidad = models.IntegerField(default=1, verbose_name='Cantidad')
    subtotal = models.IntegerField(verbose_name='Subtotal')

    def __str__(self):
        fila = f"{self.cantidad} x {self.piano.Modelo} (Venta #{self.venta.id})"
        return fila