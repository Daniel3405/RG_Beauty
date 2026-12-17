import re

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import PerfilCliente


# ==========================================
# FORMULARIO DE REGISTRO DE CLIENTES
# ==========================================

class RegistroClienteForm(forms.Form):

    nombre = forms.CharField(
        label="Nombre completo",
        max_length=150,
        strip=True,
        widget=forms.TextInput(attrs={
            "autocomplete": "name",
            "data-validation": "name",
        }),
    )

    telefono = forms.CharField(
        label="Número de teléfono",
        max_length=30,
        strip=True,
        widget=forms.TelInput(attrs={
            "autocomplete": "tel",
            "inputmode": "numeric",
            "data-validation": "digits",
        }),
    )

    correo = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={
            "autocomplete": "email",
        }),
    )

    password = forms.CharField(
        label="Contraseña",
        strip=False,
        widget=forms.PasswordInput(attrs={
            "autocomplete": "new-password",
        }),
    )

    confirmar_password = forms.CharField(
        label="Confirmar contraseña",
        strip=False,
        widget=forms.PasswordInput(attrs={
            "autocomplete": "new-password",
        }),
    )

    # ======================================
    # VALIDAR NOMBRE
    # ======================================

    def clean_nombre(self):

        nombre = self.cleaned_data["nombre"].strip()

        nombre = re.sub(r"\s+", " ", nombre)

        partes = re.split(r"[ -]+", nombre)

        if not all(
            parte
            and re.fullmatch(
                r"[^\W\d_]+(?:['’][^\W\d_]+)*",
                parte,
                re.UNICODE
            )
            for parte in partes
        ):
            raise ValidationError(
                "Ingresa un nombre válido. "
                "Usa letras, espacios, guiones o apóstrofes."
            )

        return nombre

    # ======================================
    # VALIDAR TELEFONO
    # ======================================

    def clean_telefono(self):

        telefono = self.cleaned_data["telefono"].strip()

        if not re.fullmatch(r"[0-9]+", telefono):
            raise ValidationError(
                "Ingresa solamente números en el teléfono."
            )

        return telefono

    # ======================================
    # VALIDAR CORREO
    # ======================================

    def clean_correo(self):

        correo = self.cleaned_data["correo"].strip().lower()

        if User.objects.filter(
            email__iexact=correo
        ).exists():

            raise ValidationError(
                "Ya existe una cuenta registrada con este correo."
            )

        if User.objects.filter(
            username__iexact=correo
        ).exists():

            raise ValidationError(
                "Este correo ya está asociado a una cuenta."
            )

        return correo

    # ======================================
    # VALIDACIONES GENERALES
    # ======================================

    def clean(self):

        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        confirmar_password = cleaned_data.get("confirmar_password")

        correo = cleaned_data.get("correo")
        nombre = cleaned_data.get("nombre")

        # COMPROBAR CONTRASEÑAS

        if (
            password
            and confirmar_password
            and password != confirmar_password
        ):

            self.add_error(
                "confirmar_password",
                "Las contraseñas no coinciden."
            )

        # VALIDAR CONTRASEÑA CON DJANGO

        if password and correo and nombre:

            usuario = User(
                username=correo,
                email=correo,
                first_name=nombre,
            )

            try:

                validate_password(
                    password,
                    user=usuario,
                )

            except ValidationError as error:

                self.add_error(
                    "password",
                    error,
                )

        return cleaned_data

    # ======================================
    # GUARDAR CLIENTE
    # ======================================

    @transaction.atomic
    def save(self):

        if not self.is_valid():
            raise ValueError(
                "No se puede guardar un formulario inválido."
            )

        correo = self.cleaned_data["correo"]

        # Crear usuario.
        usuario = User.objects.create_user(
            username=correo,
            email=correo,
            first_name=self.cleaned_data["nombre"],
            password=self.cleaned_data["password"],
        )

        # Crear perfil del cliente.
        PerfilCliente.objects.create(
            usuario=usuario,
            telefono=self.cleaned_data["telefono"],
        )

        return usuario


# ==========================================
# FORMULARIO DE INICIO DE SESIÓN
# ==========================================

class InicioSesionForm(forms.Form):

    correo = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={
            "autocomplete": "email",
        }),
    )

    password = forms.CharField(
        label="Contraseña",
        strip=False,
        widget=forms.PasswordInput(attrs={
            "autocomplete": "current-password",
        }),
    )