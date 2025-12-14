from django import forms
from .models import Usuario
from django.contrib.auth.hashers import make_password

class LoginForm(forms.Form):
    username = forms.CharField(label="Usuario", max_length=25)
    password = forms.CharField(label="Contraseña", widget=forms.PasswordInput)

class RegistroForm(forms.Form):
    username  = forms.CharField(max_length=25, label="Usuario")
    nombre    = forms.CharField(max_length=45)
    apellidoP = forms.CharField(max_length=45)
    apellidoM = forms.CharField(max_length=45)
    numero    = forms.CharField(max_length=12, label="Teléfono")
    correo    = forms.EmailField(max_length=50)
    password  = forms.CharField(widget=forms.PasswordInput, label="Contraseña")

class ResetByUsernameForm(forms.Form):
    username = forms.CharField(max_length=25, label="Usuario")
class PerfilUsuarioForm(forms.ModelForm):
    """
    Formulario para editar la información personal del usuario logeado.
    No permite cambiar tipo ni username.
    """
    password1 = forms.CharField(
        label='Nueva contraseña',
        required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Dejar en blanco para mantener actual'})
    )
    password2 = forms.CharField(
        label='Confirmar contraseña',
        required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Repetir nueva contraseña'})
    )

    class Meta:
        model = Usuario
        fields = ['nombre', 'apellidoP', 'apellidoM', 'correo', 'numero']
        labels = {
            'nombre': 'Nombre',
            'apellidoP': 'Apellido paterno',
            'apellidoM': 'Apellido materno',
            'correo': 'Correo electrónico',
            'numero': 'Número telefónico',
        }
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 45}),
            'apellidoP': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 45}),
            'apellidoM': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 45}),
            'correo': forms.EmailInput(attrs={'class': 'form-control', 'maxlength': 50}),
            'numero': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 12}),
        }

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 or p2:
            if p1 != p2:
                raise forms.ValidationError("Las contraseñas no coinciden.")
        return cleaned

    def save(self, commit=True):
        usuario = super().save(commit=False)
        p1 = self.cleaned_data.get('password1')
        if p1:
            usuario.password = make_password(p1)
        if commit:
            usuario.save()
        return usuario