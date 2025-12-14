from django import forms
from cuentas.models import Usuario

class UsuarioCreateForm(forms.ModelForm):
    password = forms.CharField(label="Contraseña", widget=forms.PasswordInput)

    class Meta:
        model = Usuario
        fields = ["username", "nombre", "apellidoP", "apellidoM", "numero", "correo", "tipo", "password"]

class UsuarioUpdateForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ["nombre", "apellidoP", "apellidoM", "numero", "correo", "tipo"]
