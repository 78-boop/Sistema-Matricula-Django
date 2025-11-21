from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AlumnoViewSet, ProfesorViewSet, MatriculaViewSet 

router = DefaultRouter()
router.register(r'alumnos', AlumnoViewSet)
router.register(r'profesores', ProfesorViewSet)
router.register(r'Matricular', MatriculaViewSet) 

urlpatterns = [
    path('', include(router.urls)),
]