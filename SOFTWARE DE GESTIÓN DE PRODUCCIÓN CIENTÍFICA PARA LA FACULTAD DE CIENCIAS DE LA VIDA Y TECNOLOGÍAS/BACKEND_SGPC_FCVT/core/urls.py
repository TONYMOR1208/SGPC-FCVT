from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RegisterView, LoginView, LogoutView, RefreshTokenView, ProfileView
from .Views.PonenciaRegistroView import (
    PonenciaRegistroView,
    ProyectoViewSet,
    PaisViewSet,
    AutorViewSet,
    AreaViewSet,
    SubareaViewSet,
    CiudadViewSet,
    CarreraViewSet, EventoViewSet# ✅ Importar el viewset de ciudades
)

# Router para los endpoints de listas desplegables
router = DefaultRouter()
router.register(r'proyectos', ProyectoViewSet, basename='proyecto')
router.register(r'paises', PaisViewSet, basename='pais')
router.register(r'autores', AutorViewSet, basename='autor')
router.register(r'areas', AreaViewSet, basename='area')
router.register(r'subareas', SubareaViewSet, basename='subarea')
router.register(r'ciudades', CiudadViewSet, basename='ciudad')  # ✅ Registrar ciudades
router.register(r'carreras', CarreraViewSet, basename='carrera')
router.register(r'eventos', EventoViewSet, basename='evento')


# URLs principales
urlpatterns = [
    # Auth
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/refresh/", RefreshTokenView.as_view(), name="auth-refresh"),
    path("auth/profile/", ProfileView.as_view(), name="auth-profile"),

    # Ponencias
    path("ponencias/registrar/", PonenciaRegistroView.as_view(), name="registrar_ponencia"),

    # Endpoints de listas desplegables
    path("", include(router.urls)),
]
