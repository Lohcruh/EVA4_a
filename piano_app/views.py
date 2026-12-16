from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.admin.views.decorators import staff_member_required
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Piano, Venta, DetalleVenta
from .forms import PianoForm
from .serializers import DetalleVentaSerializer, PianoSerializer, VentaSerializer

# Create your views here.

# VISTAS CRUD

def inicio(request):
    return render(request, "index.html")

def catalogo(request):
    pianos = Piano.objects.all()
    return render(request, 'catalogo.html', {'pianos': pianos})

@staff_member_required
def crear(request):
    formulario = PianoForm(request.POST or None, request.FILES or None)
    if formulario.is_valid():
        formulario.save()
        return redirect('catalogo')
    return render(request, 'agregarPiano.html', {'formulario': formulario})

@staff_member_required
def editar(request, id):
    piano = Piano.objects.get(id=id)
    formulario = PianoForm(request.POST or None, request.FILES or None, instance=piano)
    if formulario.is_valid() and request.POST:
        formulario.save()
        return redirect('catalogo')
    return render(request, 'agregarPiano.html', {'formulario': formulario})

@staff_member_required
def eliminar(request, id):
    piano = Piano.objects.get(id=id)
    piano.delete()
    return redirect('catalogo')

# VISTAS USUARIO 

def registro_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Inicia sesión automáticamente tras registrarse
            return redirect('catalogo')
    else:
        form = UserCreationForm()
    return render(request, 'registro.html', {'form': form})

# Vista de Login
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('catalogo')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

# Vista de Logout
def logout_view(request):
    logout(request)
    return redirect('inicio')

# Vista del Catálogo (exige login)
@login_required(login_url='login')  # Si no está logueado, redirige al login
def catalogo_view(request):
    return render(request, 'catalogo.html') # Mostrar los pianos

@login_required(login_url='login')
def comprar_piano(request, id):
    piano = get_object_or_404(Piano, id=id)

    # 1-. Obtenemos la cantidad enviada desde el formulario
    cantidad = int(request.POST.get('cantidad', 1))
    
    # 2-. Calculamos el total y subtotal según la cantidad elegida
    subtotal_calculado = piano.precio * cantidad
    
    # 3-. Creamos el registro en Venta usando el total calculado
    nueva_venta = Venta.objects.create(
        usuario=request.user,
        total=subtotal_calculado
    )
    
    # 4-. Creamos el registro en DetalleVenta
    DetalleVenta.objects.create(
        venta=nueva_venta,
        piano=piano,
        cantidad=cantidad,
        subtotal=subtotal_calculado 
    )
    
    # 3. Renderizamos la página de éxito
    return render(request, 'compra_exitosa.html', {'piano': piano, 'venta': nueva_venta})


# API REST
class PianoListAPIView(APIView):
    """
    Gestiona la colección de pianos con GET y POST. GET es público; POST
    requiere autenticación JWT mediante `Authorization: Bearer <access_token>`.
    POST acepta JSON o form-data con Marca, Modelo, precio, descripcion e
    Imagen (Imagen es opcional). Respuestas: 200, 201, 400 y 401.
    """

    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_permissions(self):
        permission_class = AllowAny if self.request.method == 'GET' else IsAuthenticated
        return [permission_class()]

    def get(self, request):
        pianos = Piano.objects.all()
        serializer = PianoSerializer(pianos, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = PianoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PianoDetailAPIView(APIView):
    """
    Gestiona un piano por ID con GET, PUT y DELETE. GET es público; PUT y
    DELETE requieren autenticación JWT mediante `Authorization: Bearer
    <access_token>`. PUT acepta JSON o form-data con Marca, Modelo, precio,
    descripcion e Imagen (opcionales según el cambio). Respuestas: 200, 204,
    400, 401 y 404.
    """

    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_permissions(self):
        permission_class = AllowAny if self.request.method == 'GET' else IsAuthenticated
        return [permission_class()]

    def get(self, request, pk):
        try:
            piano = Piano.objects.get(pk=pk)
        except Piano.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = PianoSerializer(piano)
        return Response(serializer.data)

    def put(self, request, pk):
        try:
            piano = Piano.objects.get(pk=pk)
        except Piano.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = PianoSerializer(piano, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        try:
            piano = Piano.objects.get(pk=pk)
        except Piano.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        piano.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class VentaListAPIView(APIView):
    """
    Gestiona la colección de ventas con GET y POST. Ambas operaciones requieren
    autenticación JWT mediante `Authorization: Bearer <access_token>`. El
    cuerpo POST usa JSON con total y puede incluir el ID usuario; fecha_venta
    es de solo lectura. Respuestas: 200, 201, 400 y 401.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        ventas = Venta.objects.all()
        serializer = VentaSerializer(ventas, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = VentaSerializer(data=request.data)
        if serializer.is_valid():
            if 'usuario' in serializer.validated_data:
                venta = serializer.save()
            else:
                venta = serializer.save(usuario=request.user)
            return Response(VentaSerializer(venta).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class VentaDetailAPIView(APIView):
    """
    Gestiona una venta por ID con GET, PUT y DELETE. Todas requieren
    autenticación JWT mediante `Authorization: Bearer <access_token>`. PUT usa
    JSON con total y puede incluir el ID usuario. Respuestas: 200, 204, 400,
    401 y 404.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            venta = Venta.objects.get(pk=pk)
        except Venta.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = VentaSerializer(venta)
        return Response(serializer.data)

    def put(self, request, pk):
        try:
            venta = Venta.objects.get(pk=pk)
        except Venta.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = VentaSerializer(venta, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        try:
            venta = Venta.objects.get(pk=pk)
        except Venta.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        venta.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class DetalleVentaListAPIView(APIView):
    """
    Gestiona la colección de detalles de venta con GET y POST. Ambas operaciones
    requieren autenticación JWT mediante `Authorization: Bearer <access_token>`.
    POST usa JSON con venta (ID), piano (ID) y cantidad; subtotal se calcula.
    Respuestas: 200, 201, 400 y 401.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        detalles = DetalleVenta.objects.all()
        serializer = DetalleVentaSerializer(detalles, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = DetalleVentaSerializer(data=request.data)
        if serializer.is_valid():
            detalle = serializer.save()
            return Response(
                DetalleVentaSerializer(detalle).data,
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DetalleVentaDetailAPIView(APIView):
    """
    Gestiona un detalle de venta por ID con GET, PUT y DELETE. Todas requieren
    autenticación JWT mediante `Authorization: Bearer <access_token>`. PUT usa
    JSON con venta (ID), piano (ID) y cantidad; subtotal se recalcula.
    Respuestas: 200, 204, 400, 401 y 404.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            detalle = DetalleVenta.objects.get(pk=pk)
        except DetalleVenta.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = DetalleVentaSerializer(detalle)
        return Response(serializer.data)

    def put(self, request, pk):
        try:
            detalle = DetalleVenta.objects.get(pk=pk)
        except DetalleVenta.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = DetalleVentaSerializer(detalle, data=request.data)
        if serializer.is_valid():
            detalle = serializer.save()
            return Response(DetalleVentaSerializer(detalle).data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        try:
            detalle = DetalleVenta.objects.get(pk=pk)
        except DetalleVenta.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        detalle.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)