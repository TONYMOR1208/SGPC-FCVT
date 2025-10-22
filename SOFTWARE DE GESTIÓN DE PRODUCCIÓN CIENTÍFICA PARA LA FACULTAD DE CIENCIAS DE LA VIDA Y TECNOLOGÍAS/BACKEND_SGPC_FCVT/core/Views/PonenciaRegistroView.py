from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication  # ✅ Nueva autenticación estándar

from ..models import (
    Proyecto, Pais, Autor, AreaConocimiento, Subarea, Ciudad
)
from ..Serializers.PonenciaRegistroSerializer import (
    ProyectoSerializer, PaisSerializer, AutorSerializer,
    AreaSerializer, SubareaSerializer, CiudadSerializer,  PonenciaRegistroSerializer
)

# ======================================================
# 🔹 VIEWSETS PARA SELECTS DEL FRONTEND
# ======================================================

class ProyectoViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Devuelve la lista de proyectos activos.
    Autenticación: JWT mediante encabezado Authorization.
    """
    authentication_classes = [JWTAuthentication]  # ✅ Actualizado
    permission_classes = [permissions.IsAuthenticated]

    queryset = Proyecto.objects.filter(estado=True).order_by("nombre")
    serializer_class = ProyectoSerializer


class PaisViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Devuelve todos los países registrados.
    """
    authentication_classes = [JWTAuthentication]  # ✅ Actualizado
    permission_classes = [permissions.IsAuthenticated]

    queryset = Pais.objects.all().order_by("nombre")
    serializer_class = PaisSerializer
    
    
class CiudadViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Devuelve las ciudades de un país.
    Permite filtrar con ?pais_id=X
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CiudadSerializer

    def get_queryset(self):
        pais_id = self.request.query_params.get("pais_id")
        if pais_id:
            return Ciudad.objects.filter(pais_id=pais_id).order_by("nombre")
        return Ciudad.objects.none()


class AutorViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Devuelve los autores disponibles para asignar en una ponencia.
    """
    authentication_classes = [JWTAuthentication]  # ✅ Actualizado
    permission_classes = [permissions.IsAuthenticated]

    queryset = Autor.objects.all().order_by("apellido", "nombre")
    serializer_class = AutorSerializer


class AreaViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Devuelve las áreas de conocimiento.
    """
    authentication_classes = [JWTAuthentication]  # ✅ Actualizado
    permission_classes = [permissions.IsAuthenticated]

    queryset = AreaConocimiento.objects.all().order_by("nombre")
    serializer_class = AreaSerializer


class SubareaViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Devuelve las subáreas de conocimiento.
    """
    authentication_classes = [JWTAuthentication]  # ✅ Actualizado
    permission_classes = [permissions.IsAuthenticated]

    queryset = Subarea.objects.all().order_by("nombre")
    serializer_class = SubareaSerializer


# ======================================================
# 🔹 REGISTRO DE PONENCIA (CREACIÓN COMPLETA)
# ======================================================

class PonenciaRegistroView(APIView):
    """
    Registra una nueva ponencia, asociando autores, proyecto y usuario autenticado.
    Autenticación: JWT mediante encabezado Authorization.
    """
    authentication_classes = [JWTAuthentication]  # ✅ Actualizado
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PonenciaRegistroSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            ponencia = serializer.save()
            return Response({
                "message": "Ponencia registrada correctamente",
                "ponencia": {
                    "id": ponencia.id,
                    "nombre_ponencia": ponencia.nombre_ponencia,
                    "numero": ponencia.numero,
                    "publicacion_id": ponencia.publicacion.id
                }
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

from ..models import Carrera, Ponencia
from ..Serializers.PonenciaRegistroSerializer import CarreraSerializer, EventoSerializer

# --- Carrera ---
class CarreraViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Devuelve la lista de carreras disponibles.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    queryset = Carrera.objects.all().order_by("nombre")
    serializer_class = CarreraSerializer

# --- Evento (alias de Ponencia, si el frontend lo usa así) ---
class EventoViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Devuelve los eventos (ponencias registradas) existentes.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    queryset = Ponencia.objects.all().order_by("nombre_evento")
    serializer_class = EventoSerializer
