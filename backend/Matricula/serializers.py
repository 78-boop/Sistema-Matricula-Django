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

    def validate_alumno(self, value):
        if value is None:
            raise serializers.ValidationError("Alumno is required.")
        return value

    def validate_profesor(self, value):
        if value is None:
            raise serializers.ValidationError("Profesor is required.")
        return value

    def validate(self, attrs):
        alumno = attrs.get('alumno')
        curso = attrs.get('curso')

        if alumno and curso:
            existing = Matricula.objects.filter(alumno=alumno, curso=curso)
            if self.instance:
                existing = existing.exclude(pk=self.instance.pk)
            if existing.exists():
                raise serializers.ValidationError(
                    {'curso': f'El alumno ya está matriculado en el curso "{curso}".'}
                )
        return attrs
