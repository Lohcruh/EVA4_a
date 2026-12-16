from django.urls import path
from . import views
from django.conf import settings
from django.contrib.staticfiles.urls import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('catalogo', views.catalogo, name='catalogo'),
    path('pianos/crear', views.crear, name='crear'),
    path('pianos/editar/<int:id>', views.editar, name='editar'),
    path('eliminar/<int:id>', views.eliminar, name='eliminar'),
    path('login', views.login_view, name='login'),
    path('logout', views.logout_view, name='logout'),
    path('registro', views.registro_view, name='registro'),
    path('pianos/comprar/<int:id>', views.comprar_piano, name='comprar_piano'),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/pianos/', views.PianoListAPIView.as_view(), name='api_pianos'),
    path('api/pianos/<int:pk>/', views.PianoDetailAPIView.as_view(), name='api_piano_detail'),
    path('api/ventas/', views.VentaListAPIView.as_view(), name='api_ventas'),
    path('api/ventas/<int:pk>/', views.VentaDetailAPIView.as_view(), name='api_venta_detail'),
    path('api/detalle-ventas/', views.DetalleVentaListAPIView.as_view(), name='api_detalle_ventas'),
    path(
        'api/detalle-ventas/<int:pk>/',
        views.DetalleVentaDetailAPIView.as_view(),
        name='api_detalle_venta_detail',
    ),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)