from rest_framework import serializers
from .models import Alumno, Profesor, Matricula
from .mixins import NombreCompletoSerializerMixin


class AlumnoNestedSerializer(NombreCompletoSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Alumno
        fields = ['id', 'nombre', 'apellido', 'codigo', 'nombre_completo']

    def get_nombre_completo(self, obj):
        return f"{obj.nombre} {obj.apellido} ({obj.codigo})"


class ProfesorNestedSerializer(NombreCompletoSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Profesor
        fields = ['id', 'nombre', 'apellido', 'identificacion', 'nombre_completo']

    def get_nombre_completo(self, obj):
        return f"Prof. {obj.nombre_completo}"


class MatriculaSerializer(serializers.ModelSerializer):
    alumno_data = AlumnoNestedSerializer(source='alumno', read_only=True)
    profesor_data = ProfesorNestedSerializer(source='profesor', read_only=True)

    class Meta:
        model = Matricula
        fields = ['id', 'alumno', 'profesor', 'curso', 'fecha_Matricula', 'alumno_data', 'profesor_data']
        read_only_fields = ['fecha_Matricula']
