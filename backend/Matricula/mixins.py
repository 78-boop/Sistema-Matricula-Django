from django.db import models
from rest_framework import serializers


class PersonaBase(models.Model):
    """Abstract base model for entities that have nombre and apellido."""
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)

    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"

    class Meta:
        abstract = True


class NombreCompletoSerializerMixin:
    """Mixin for serializers that expose a nombre_completo computed field."""
    nombre_completo = serializers.SerializerMethodField()

    def get_nombre_completo(self, obj):
        return obj.nombre_completo
