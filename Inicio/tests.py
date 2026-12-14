from django.test import TestCase

from .forms import RegistroClienteForm


class RegistroClienteFormValidationTests(TestCase):
    def build_form(self, nombre, telefono):
        return RegistroClienteForm({
            "nombre": nombre,
            "telefono": telefono,
            "correo": "validacion@example.test",
            "password": "LunarQuartz!7082",
            "confirmar_password": "LunarQuartz!7082",
        })

    def test_nombre_rechaza_numeros(self):
        form = self.build_form("Ana2 María", "56912345678")

        self.assertFalse(form.is_valid())
        self.assertIn("nombre", form.errors)

    def test_telefono_rechaza_caracteres_no_numericos(self):
        form = self.build_form("Ana María", "+56 9 1234 5678")

        self.assertFalse(form.is_valid())
        self.assertIn("telefono", form.errors)

    def test_nombre_con_tildes_y_telefono_numerico_son_validos(self):
        form = self.build_form("María-José O'Connor", "005691234567")

        self.assertTrue(form.is_valid(), form.errors)
