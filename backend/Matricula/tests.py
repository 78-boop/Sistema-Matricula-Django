from django.test import TestCase, override_settings
from django.db import IntegrityError
from django.contrib.admin.sites import AdminSite
from django.urls import reverse, resolve
from rest_framework.test import APITestCase, APIClient
from rest_framework import status

from .models import Alumno, Profesor, Matricula
from .serializers import AlumnoNestedSerializer, ProfesorNestedSerializer, MatriculaSerializer
from .admin import admin


# ---------------------------------------------------------------------------
# Model tests
# ---------------------------------------------------------------------------

class AlumnoModelTest(TestCase):
    def setUp(self):
        self.alumno = Alumno.objects.create(
            nombre="Juan",
            apellido="Pérez",
            codigo="A001",
        )

    def test_create_alumno(self):
        self.assertEqual(self.alumno.nombre, "Juan")
        self.assertEqual(self.alumno.apellido, "Pérez")
        self.assertEqual(self.alumno.codigo, "A001")

    def test_codigo_unique(self):
        with self.assertRaises(IntegrityError):
            Alumno.objects.create(nombre="María", apellido="López", codigo="A001")

    def test_str_representation(self):
        expected = "Alumno object (1)"
        self.assertEqual(str(self.alumno), expected)

    def test_max_length_nombre(self):
        field = Alumno._meta.get_field("nombre")
        self.assertEqual(field.max_length, 100)

    def test_max_length_apellido(self):
        field = Alumno._meta.get_field("apellido")
        self.assertEqual(field.max_length, 100)

    def test_max_length_codigo(self):
        field = Alumno._meta.get_field("codigo")
        self.assertEqual(field.max_length, 20)


class ProfesorModelTest(TestCase):
    def setUp(self):
        self.profesor = Profesor.objects.create(
            nombre="Carlos",
            apellido="García",
        )

    def test_create_profesor(self):
        self.assertEqual(self.profesor.nombre, "Carlos")
        self.assertEqual(self.profesor.apellido, "García")

    def test_str_representation(self):
        expected = "Profesor object (1)"
        self.assertEqual(str(self.profesor), expected)


class MatriculaModelTest(TestCase):
    def setUp(self):
        self.alumno = Alumno.objects.create(
            nombre="Juan", apellido="Pérez", codigo="A001"
        )
        self.profesor = Profesor.objects.create(
            nombre="Carlos", apellido="García"
        )
        self.matricula = Matricula.objects.create(
            alumno=self.alumno,
            profesor=self.profesor,
            curso="Matemáticas",
        )

    def test_create_matricula(self):
        self.assertEqual(self.matricula.curso, "Matemáticas")
        self.assertEqual(self.matricula.alumno, self.alumno)
        self.assertEqual(self.matricula.profesor, self.profesor)
        self.assertIsNotNone(self.matricula.fecha_matricula)

    def test_str_representation(self):
        expected = "Juan matriculado en Matemáticas con Carlos"
        self.assertEqual(str(self.matricula), expected)

    def test_unique_together_alumno_curso(self):
        with self.assertRaises(IntegrityError):
            Matricula.objects.create(
                alumno=self.alumno,
                profesor=self.profesor,
                curso="Matemáticas",
            )

    def test_same_alumno_different_curso_allowed(self):
        m = Matricula.objects.create(
            alumno=self.alumno,
            profesor=self.profesor,
            curso="Física",
        )
        self.assertEqual(m.curso, "Física")

    def test_cascade_delete_alumno(self):
        self.alumno.delete()
        self.assertEqual(Matricula.objects.count(), 0)

    def test_cascade_delete_profesor(self):
        self.profesor.delete()
        self.assertEqual(Matricula.objects.count(), 0)

    def test_fecha_matricula_auto_now_add(self):
        field = Matricula._meta.get_field("fecha_matricula")
        self.assertTrue(field.auto_now_add)


# ---------------------------------------------------------------------------
# Serializer tests
# ---------------------------------------------------------------------------

class AlumnoNestedSerializerTest(TestCase):
    def setUp(self):
        self.alumno = Alumno.objects.create(
            nombre="Ana", apellido="Martínez", codigo="A002"
        )

    def test_serialized_fields(self):
        serializer = AlumnoNestedSerializer(self.alumno)
        data = serializer.data
        self.assertEqual(set(data.keys()), {"id", "nombre", "apellido", "codigo", "nombre_completo"})

    def test_nombre_completo(self):
        serializer = AlumnoNestedSerializer(self.alumno)
        self.assertEqual(serializer.data["nombre_completo"], "Ana Martínez (A002)")

    def test_deserialization_create(self):
        payload = {"nombre": "Luis", "apellido": "Díaz", "codigo": "A003"}
        serializer = AlumnoNestedSerializer(data=payload)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        alumno = serializer.save()
        self.assertEqual(alumno.nombre, "Luis")

    def test_deserialization_invalid_missing_codigo(self):
        payload = {"nombre": "Luis", "apellido": "Díaz"}
        serializer = AlumnoNestedSerializer(data=payload)
        self.assertFalse(serializer.is_valid())
        self.assertIn("codigo", serializer.errors)


class ProfesorNestedSerializerTest(TestCase):
    def setUp(self):
        self.profesor = Profesor.objects.create(
            nombre="Elena", apellido="Torres"
        )

    def test_serialized_fields(self):
        serializer = ProfesorNestedSerializer(self.profesor)
        data = serializer.data
        self.assertEqual(set(data.keys()), {"id", "nombre", "apellido", "nombre_completo"})

    def test_nombre_completo(self):
        serializer = ProfesorNestedSerializer(self.profesor)
        self.assertEqual(serializer.data["nombre_completo"], "Prof. Elena Torres")

    def test_deserialization_create(self):
        payload = {"nombre": "Mario", "apellido": "Ruiz"}
        serializer = ProfesorNestedSerializer(data=payload)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        profesor = serializer.save()
        self.assertEqual(profesor.apellido, "Ruiz")


class MatriculaSerializerTest(TestCase):
    def setUp(self):
        self.alumno = Alumno.objects.create(
            nombre="Juan", apellido="Pérez", codigo="A001"
        )
        self.profesor = Profesor.objects.create(
            nombre="Carlos", apellido="García"
        )

    def test_serialized_fields(self):
        matricula = Matricula.objects.create(
            alumno=self.alumno, profesor=self.profesor, curso="Química"
        )
        serializer = MatriculaSerializer(matricula)
        data = serializer.data
        expected_keys = {"id", "alumno", "profesor", "curso", "fecha_matricula", "alumno_data", "profesor_data"}
        self.assertEqual(set(data.keys()), expected_keys)

    def test_nested_alumno_data(self):
        matricula = Matricula.objects.create(
            alumno=self.alumno, profesor=self.profesor, curso="Química"
        )
        serializer = MatriculaSerializer(matricula)
        self.assertEqual(serializer.data["alumno_data"]["nombre"], "Juan")

    def test_nested_profesor_data(self):
        matricula = Matricula.objects.create(
            alumno=self.alumno, profesor=self.profesor, curso="Química"
        )
        serializer = MatriculaSerializer(matricula)
        self.assertEqual(serializer.data["profesor_data"]["nombre_completo"], "Prof. Carlos García")

    def test_deserialization_create(self):
        payload = {
            "alumno": self.alumno.pk,
            "profesor": self.profesor.pk,
            "curso": "Historia",
        }
        serializer = MatriculaSerializer(data=payload)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        matricula = serializer.save()
        self.assertEqual(matricula.curso, "Historia")

    def test_fecha_matricula_read_only(self):
        payload = {
            "alumno": self.alumno.pk,
            "profesor": self.profesor.pk,
            "curso": "Arte",
            "fecha_matricula": "2020-01-01T00:00:00Z",
        }
        serializer = MatriculaSerializer(data=payload)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        matricula = serializer.save()
        self.assertNotEqual(str(matricula.fecha_matricula), "2020-01-01 00:00:00+00:00")


# ---------------------------------------------------------------------------
# Admin tests
# ---------------------------------------------------------------------------

class AdminRegistrationTest(TestCase):
    def test_alumno_registered(self):
        self.assertIn(Alumno, admin.site._registry)

    def test_profesor_registered(self):
        self.assertIn(Profesor, admin.site._registry)

    def test_matricula_registered(self):
        self.assertIn(Matricula, admin.site._registry)


# ---------------------------------------------------------------------------
# URL / routing tests
# ---------------------------------------------------------------------------

class URLRoutingTest(TestCase):
    def test_alumnos_list_url(self):
        url = reverse("alumno-list")
        self.assertEqual(url, "/api/alumnos/")

    def test_profesores_list_url(self):
        url = reverse("profesor-list")
        self.assertEqual(url, "/api/profesores/")

    def test_matricula_list_url(self):
        url = reverse("matricula-list")
        self.assertEqual(url, "/api/Matricular/")

    def test_alumno_detail_url(self):
        url = reverse("alumno-detail", args=[1])
        self.assertEqual(url, "/api/alumnos/1/")


# ---------------------------------------------------------------------------
# ViewSet / API integration tests
# ---------------------------------------------------------------------------

class AlumnoViewSetTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.alumno = Alumno.objects.create(
            nombre="Juan", apellido="Pérez", codigo="A001"
        )

    def test_list_alumnos(self):
        response = self.client.get(reverse("alumno-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_retrieve_alumno(self):
        response = self.client.get(reverse("alumno-detail", args=[self.alumno.pk]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["nombre"], "Juan")

    def test_create_alumno(self):
        payload = {"nombre": "María", "apellido": "López", "codigo": "A002"}
        response = self.client.post(reverse("alumno-list"), payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Alumno.objects.count(), 2)

    def test_update_alumno(self):
        payload = {"nombre": "Juan Carlos", "apellido": "Pérez", "codigo": "A001"}
        response = self.client.put(
            reverse("alumno-detail", args=[self.alumno.pk]), payload, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.alumno.refresh_from_db()
        self.assertEqual(self.alumno.nombre, "Juan Carlos")

    def test_partial_update_alumno(self):
        response = self.client.patch(
            reverse("alumno-detail", args=[self.alumno.pk]),
            {"nombre": "Pedro"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.alumno.refresh_from_db()
        self.assertEqual(self.alumno.nombre, "Pedro")

    def test_delete_alumno(self):
        response = self.client.delete(reverse("alumno-detail", args=[self.alumno.pk]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Alumno.objects.count(), 0)

    def test_create_alumno_duplicate_codigo(self):
        payload = {"nombre": "Otro", "apellido": "Alumno", "codigo": "A001"}
        response = self.client.post(reverse("alumno-list"), payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ProfesorViewSetTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.profesor = Profesor.objects.create(
            nombre="Carlos", apellido="García"
        )

    def test_list_profesores(self):
        response = self.client.get(reverse("profesor-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_retrieve_profesor(self):
        response = self.client.get(reverse("profesor-detail", args=[self.profesor.pk]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["nombre"], "Carlos")

    def test_create_profesor(self):
        payload = {"nombre": "Elena", "apellido": "Torres"}
        response = self.client.post(reverse("profesor-list"), payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Profesor.objects.count(), 2)

    def test_update_profesor(self):
        payload = {"nombre": "Carlos Alberto", "apellido": "García"}
        response = self.client.put(
            reverse("profesor-detail", args=[self.profesor.pk]), payload, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.profesor.refresh_from_db()
        self.assertEqual(self.profesor.nombre, "Carlos Alberto")

    def test_delete_profesor(self):
        response = self.client.delete(reverse("profesor-detail", args=[self.profesor.pk]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Profesor.objects.count(), 0)


class MatriculaViewSetTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.alumno = Alumno.objects.create(
            nombre="Juan", apellido="Pérez", codigo="A001"
        )
        self.profesor = Profesor.objects.create(
            nombre="Carlos", apellido="García"
        )
        self.matricula = Matricula.objects.create(
            alumno=self.alumno, profesor=self.profesor, curso="Matemáticas"
        )

    def test_list_matriculas(self):
        response = self.client.get(reverse("matricula-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_retrieve_matricula(self):
        response = self.client.get(reverse("matricula-detail", args=[self.matricula.pk]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["curso"], "Matemáticas")

    def test_create_matricula(self):
        payload = {
            "alumno": self.alumno.pk,
            "profesor": self.profesor.pk,
            "curso": "Física",
        }
        response = self.client.post(reverse("matricula-list"), payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Matricula.objects.count(), 2)

    def test_create_duplicate_matricula(self):
        payload = {
            "alumno": self.alumno.pk,
            "profesor": self.profesor.pk,
            "curso": "Matemáticas",
        }
        response = self.client.post(reverse("matricula-list"), payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_matricula(self):
        payload = {
            "alumno": self.alumno.pk,
            "profesor": self.profesor.pk,
            "curso": "Álgebra",
        }
        response = self.client.put(
            reverse("matricula-detail", args=[self.matricula.pk]), payload, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.matricula.refresh_from_db()
        self.assertEqual(self.matricula.curso, "Álgebra")

    def test_delete_matricula(self):
        response = self.client.delete(reverse("matricula-detail", args=[self.matricula.pk]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Matricula.objects.count(), 0)

    def test_matricula_response_includes_nested_data(self):
        response = self.client.get(reverse("matricula-detail", args=[self.matricula.pk]))
        self.assertIn("alumno_data", response.data)
        self.assertIn("profesor_data", response.data)
        self.assertEqual(response.data["alumno_data"]["nombre"], "Juan")

    def test_matriculas_ordered_by_fecha_desc(self):
        alumno2 = Alumno.objects.create(nombre="Ana", apellido="Ruiz", codigo="A002")
        Matricula.objects.create(alumno=alumno2, profesor=self.profesor, curso="Química")
        response = self.client.get(reverse("matricula-list"))
        dates = [item["fecha_matricula"] for item in response.data]
        self.assertEqual(dates, sorted(dates, reverse=True))
