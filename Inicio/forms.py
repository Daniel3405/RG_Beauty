import re

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import PerfilCliente


class RegistroClienteForm(forms.Form):
    nombre = forms.CharField(
        label="Nombre completo",
        max_length=150,
        widget=forms.TextInput(attrs={
            "autocomplete": "name",
            "data-validation": "name",
        }),
    )
    telefono = forms.CharField(
        label="Número de teléfono",
        max_length=30,
        widget=forms.TelInput(attrs={
            "autocomplete": "tel",
            "inputmode": "numeric",
            "data-validation": "digits",
        }),
    )
    correo = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )
    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    confirmar_password = forms.CharField(
        label="Confirmar contraseña",
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )

    def clean_nombre(self):
        nombre = self.cleaned_data["nombre"].strip()
        partes = re.split(r" +|[-'’]", nombre)

        if not all(parte.isalpha() for parte in partes):
            raise ValidationError(
                "Usa solo letras, espacios, guiones o apóstrofes."
            )

        return nombre

    def clean_telefono(self):
        telefono = self.cleaned_data["telefono"].strip()

        if not re.fullmatch(r"[0-9]+", telefono):
            raise ValidationError("Ingresa solo números.")

        return telefono

    def clean_correo(self):
        correo = self.cleaned_data["correo"].strip().lower()
        if User.objects.filter(email__iexact=correo).exists():
            raise ValidationError("Ya existe una cuenta con este correo.")
        return correo

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirmar_password = cleaned_data.get("confirmar_password")

        if password and confirmar_password and password != confirmar_password:
            self.add_error("confirmar_password", "Las contraseñas no coinciden.")

        if password and "correo" in cleaned_data and "nombre" in cleaned_data:
            usuario = User(
                username=cleaned_data["correo"],
                email=cleaned_data["correo"],
                first_name=cleaned_data["nombre"],
            )
            try:
                validate_password(password, user=usuario)
            except ValidationError as error:
                self.add_error("password", error)

        return cleaned_data

    def save(self):
        correo = self.cleaned_data["correo"]
        usuario = User.objects.create_user(
            username=correo,
            email=correo,
            first_name=self.cleaned_data["nombre"],
            password=self.cleaned_data["password"],
        )
        PerfilCliente.objects.create(
            usuario=usuario,
            telefono=self.cleaned_data["telefono"],
        )
        return usuario


class InicioSesionForm(forms.Form):
    correo = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )
    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )
