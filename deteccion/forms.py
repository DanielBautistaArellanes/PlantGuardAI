from django import forms
from catalogo.models import Cultivo

class DeteccionForm(forms.Form):
    cultivo = forms.ModelChoiceField(
        queryset=Cultivo.objects.all(),
        label="Cultivo"
    )
    archivo = forms.FileField(
        label="Imagen o ZIP",
        help_text="Sube una imagen o archivo ZIP."
    )
