from rest_framework import viewsets
from .models import Alumno, Profesor, Matricula 
from .serializers import AlumnoNestedSerializer, ProfesorNestedSerializer, MatriculaSerializer 
class AlumnoViewSet(viewsets.ModelViewSet):
    queryset = Alumno.objects.all()
    serializer_class = AlumnoNestedSerializer

class ProfesorViewSet(viewsets.ModelViewSet):
    queryset = Profesor.objects.all()
    serializer_class = ProfesorNestedSerializer
class MatriculaViewSet(viewsets.ModelViewSet):
    queryset = Matricula.objects.all().order_by('-fecha_Matricula') 
    serializer_class = MatriculaSerializer