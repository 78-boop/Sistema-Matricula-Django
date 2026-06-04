import logging

from rest_framework import viewsets, status
from rest_framework.response import Response

from .models import Alumno, Profesor, Matricula
from .serializers import AlumnoNestedSerializer, ProfesorNestedSerializer, MatriculaSerializer

logger = logging.getLogger(__name__)


class AlumnoViewSet(viewsets.ModelViewSet):
    queryset = Alumno.objects.all()
    serializer_class = AlumnoNestedSerializer

    def create(self, request, *args, **kwargs):
        logger.info("Creating Alumno with data: %s", request.data)
        return super().create(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        logger.info("Deleting Alumno id=%s (%s %s)", instance.id, instance.nombre, instance.apellido)
        self.perform_destroy(instance)
        return Response(
            {'detail': f'Alumno {instance.nombre} {instance.apellido} eliminado correctamente.'},
            status=status.HTTP_200_OK,
        )


class ProfesorViewSet(viewsets.ModelViewSet):
    queryset = Profesor.objects.all()
    serializer_class = ProfesorNestedSerializer

    def create(self, request, *args, **kwargs):
        logger.info("Creating Profesor with data: %s", request.data)
        return super().create(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        logger.info("Deleting Profesor id=%s (%s %s)", instance.id, instance.nombre, instance.apellido)
        self.perform_destroy(instance)
        return Response(
            {'detail': f'Profesor {instance.nombre} {instance.apellido} eliminado correctamente.'},
            status=status.HTTP_200_OK,
        )


class MatriculaViewSet(viewsets.ModelViewSet):
    queryset = Matricula.objects.all().order_by('-fecha_Matricula')
    serializer_class = MatriculaSerializer

    def create(self, request, *args, **kwargs):
        logger.info("Creating Matricula with data: %s", request.data)
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        logger.info("Updating Matricula id=%s with data: %s", kwargs.get('pk'), request.data)
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        logger.info("Deleting Matricula id=%s (alumno=%s, curso=%s)", instance.id, instance.alumno, instance.curso)
        self.perform_destroy(instance)
        return Response(
            {'detail': f'Matrícula en "{instance.curso}" eliminada correctamente.'},
            status=status.HTTP_200_OK,
        )
