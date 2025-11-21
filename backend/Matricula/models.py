from django.db import models

class Alumno(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    codigo = models.CharField(max_length=20, unique=True)
class Profesor(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
class Matricula(models.Model):
    alumno = models.ForeignKey('Alumno', on_delete=models.CASCADE, related_name='matricula_alumno') 
    profesor = models.ForeignKey('Profesor', on_delete=models.CASCADE, related_name='matricula_profesor')
    curso = models.CharField(max_length=100)
    fecha_matricula = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.alumno.nombre} matriculado en {self.curso} con {self.profesor.nombre}'
    
    class Meta:
        # Esto previene matrículas duplicadas
        unique_together = ('alumno', 'curso')