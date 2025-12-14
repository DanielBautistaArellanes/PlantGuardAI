from django import forms
from entrenamiento.models import Modelo
from catalogo.models import Enfermedad

SEVERIDAD_CHOICES = (
    ("inicial", "Inicial"),
    ("intermedio", "Intermedio"),
    ("avanzado", "Avanzado"),
)


class EvaluacionForm(forms.Form):
    modelos_yolo8 = forms.ModelMultipleChoiceField(
        queryset=Modelo.objects.filter(arquitectura__icontains="8").order_by("-accuracy"),
        required=False,
        label="Modelos YOLOv8"
    )

    modelos_yolo11 = forms.ModelMultipleChoiceField(
        queryset=Modelo.objects.filter(arquitectura__icontains="11").order_by("-accuracy"),
        required=False,
        label="Modelos YOLOv11"
    )

    archivo = forms.FileField(
        label="Imagen o ZIP de imágenes",
        required=True
    )


class OpinionExpertoForm(forms.Form):
    enfermedad = forms.ModelChoiceField(
        queryset=Enfermedad.objects.all(),
        required=False,
        label="Enfermedad (experto)"
    )
    severidad = forms.ChoiceField(
        choices=SEVERIDAD_CHOICES,
        required=False,
        label="Severidad (experto)"
    )