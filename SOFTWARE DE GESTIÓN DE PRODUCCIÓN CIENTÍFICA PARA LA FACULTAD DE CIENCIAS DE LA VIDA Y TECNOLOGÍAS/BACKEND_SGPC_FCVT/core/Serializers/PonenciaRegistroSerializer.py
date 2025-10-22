from rest_framework import serializers
from django.db import transaction
from ..models import (
    Publicacion, Ponencia, Autor, PublicacionAutor, Proyecto,
    AreaConocimiento, Subarea, Pais, Ciudad, TipoPublicacion
)


# ======================================================
# 🔹 SERIALIZERS BÁSICOS PARA LISTAS (selects del frontend)
# ======================================================

class ProyectoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Proyecto
        fields = "__all__"


class PaisSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pais
        fields = "__all__"




class CiudadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ciudad
        fields = ["id", "nombre", "pais"]



class AutorSerializer(serializers.ModelSerializer):
    nombre_completo = serializers.SerializerMethodField()

    class Meta:
        model = Autor
        fields = ["id", "nombre", "apellido", "nombre_completo"]

    def get_nombre_completo(self, obj):
        return f"{obj.nombre} {obj.apellido}"


class AreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = AreaConocimiento
        fields = "__all__"


class SubareaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subarea
        fields = "__all__"


# ======================================================
# 🔹 RELACIÓN MUCHOS-A-MUCHOS (Autores de Publicaciones)
# ======================================================

class PublicacionAutorSerializer(serializers.ModelSerializer):
    autor_id = serializers.PrimaryKeyRelatedField(
        queryset=Autor.objects.all(), source="autor", write_only=True
    )
    autor_nombre = serializers.CharField(source="autor.__str__", read_only=True)

    class Meta:
        model = PublicacionAutor
        fields = ["autor_id", "autor_nombre", "tipo_participacion"]


# ======================================================
# 🔹 REGISTRO COMPLETO DE PONENCIA
# ======================================================

class PonenciaRegistroSerializer(serializers.ModelSerializer):
    # --- Campos de Publicacion
    proyecto = serializers.PrimaryKeyRelatedField(queryset=Proyecto.objects.all())
    area = serializers.PrimaryKeyRelatedField(queryset=AreaConocimiento.objects.all())
    subarea = serializers.PrimaryKeyRelatedField(queryset=Subarea.objects.all())
    fecha_publicacion = serializers.DateField()
    extension = serializers.CharField(required=False, allow_blank=True)

    # --- Campos específicos de Ponencia
    nombre_evento = serializers.CharField()
    nombre_ponencia = serializers.CharField()
    pais = serializers.PrimaryKeyRelatedField(queryset=Pais.objects.all())
    ciudad = serializers.PrimaryKeyRelatedField(queryset=Ciudad.objects.all())
    codigo_issn_isbn = serializers.CharField(required=False, allow_blank=True)

    # --- Autores
    autores = PublicacionAutorSerializer(many=True, write_only=True)

    class Meta:
        model = Ponencia
        fields = [
            # Publicacion
            "proyecto", "area", "subarea", "fecha_publicacion", "extension",
            # Ponencia
            "nombre_evento", "nombre_ponencia", "pais", "ciudad", "codigo_issn_isbn",
            # Autores
            "autores",
        ]

    def create(self, validated_data):
        """
        Crea una nueva ponencia asociada al usuario autenticado (extraído de la cookie JWT).
        """
        autores_data = validated_data.pop("autores", [])
        proyecto = validated_data.pop("proyecto")
        area = validated_data.pop("area")
        subarea = validated_data.pop("subarea")
        fecha_publicacion = validated_data.pop("fecha_publicacion")
        extension = validated_data.pop("extension", "")
        usuario = self.context["request"].user  # ✅ Usuario autenticado mediante CookieJWTAuthentication

        with transaction.atomic():
            # Crear o asignar tipo "Ponencia"
            tipo, _ = TipoPublicacion.objects.get_or_create(nombre="Ponencia")

            # Crear publicación
            publicacion = Publicacion.objects.create(
                proyecto=proyecto,
                tipo=tipo,
                usuario=usuario,
                area=area,
                subarea=subarea,
                fecha_publicacion=fecha_publicacion,
                extension=extension
            )

            # Crear ponencia
            ponencia = Ponencia.objects.create(
                publicacion=publicacion,
                nombre_evento=validated_data["nombre_evento"],
                nombre_ponencia=validated_data["nombre_ponencia"],
                pais=validated_data["pais"],
                ciudad=validated_data["ciudad"],
                codigo_issn_isbn=validated_data.get("codigo_issn_isbn", "")
            )

            # Asignar autores
            for autor_data in autores_data:
                PublicacionAutor.objects.create(
                    publicacion=publicacion,
                    autor=autor_data["autor"],
                    tipo_participacion=autor_data["tipo_participacion"]
                )

        return ponencia


from rest_framework import serializers
from ..models import Carrera, Ponencia

class CarreraSerializer(serializers.ModelSerializer):
    class Meta:
        model = Carrera
        fields = ["id", "nombre"]

# Este es opcional, solo si vas a listar ponencias como “eventos” en el frontend:
class EventoSerializer(serializers.ModelSerializer):
    nombre_evento = serializers.CharField(source="nombre_evento")
    nombre_ponencia = serializers.CharField(source="nombre_ponencia")

    class Meta:
        model = Ponencia
        fields = ["id", "nombre_evento", "nombre_ponencia", "pais", "ciudad"]
