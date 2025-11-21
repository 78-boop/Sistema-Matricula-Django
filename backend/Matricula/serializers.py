from rest_framework import serializers
from .models import Alumno, Profesor, Matricula 
class AlumnoNestedSerializer(serializers.ModelSerializer):
    nombre_completo = serializers.SerializerMethodField()
    
    class Meta:
        model = Alumno
        fields = ['id', 'nombre', 'apellido', 'codigo', 'nombre_completo']
    def get_nombre_completo(self, obj):
        return f"{obj.nombre} {obj.apellido} ({obj.codigo})"

class ProfesorNestedSerializer(serializers.ModelSerializer):
    nombre_completo = serializers.SerializerMethodField()
    
    class Meta:
        model = Profesor
        fields = ['id', 'nombre', 'apellido', 'identificacion', 'nombre_completo']
    def get_nombre_completo(self, obj):
        return f"Prof. {obj.nombre} {obj.apellido}"
class MatriculaSerializer(serializers.ModelSerializer):
    alumno_data = AlumnoNestedSerializer(source='alumno', read_only=True)
    profesor_data = ProfesorNestedSerializer(source='profesor', read_only=True)

    class Meta:
        model = Matricula
        fields = ['id', 'alumno', 'profesor', 'curso', 'fecha_Matricula', 'alumno_data', 'profesor_data']
        read_only_fields = ['fecha_Matricula']