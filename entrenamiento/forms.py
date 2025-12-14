from django import forms
from conjunto_datos.models import Dataset

class FormularioHiperparametros(forms.Form):

    nombre_modelo = forms.CharField(
        max_length=50,
        required=True,
        label="Nombre del modelo"
    )

    arquitectura = forms.ChoiceField(
        choices=[
            ("YOLOv8-cls", "YOLOv8 (Clasificación)"),
            ("YOLO11-cls", "YOLO11 (Clasificación)")
        ],
        label="Arquitectura"
    )

    dataset = forms.ModelChoiceField(
        queryset=Dataset.objects.all(),
        label="Dataset"
    )

    epocas = forms.IntegerField(min_value=1, max_value=100, initial=20, label="Épocas")
    batch_size = forms.IntegerField(min_value=1, max_value=32, initial=8, label="Batch Size")
    lr = forms.FloatField(min_value=0.00001, initial=0.001, label="Learning Rate")
    optimizador = forms.ChoiceField(
        choices=[("SGD", "SGD"), ("Adam", "Adam")],
        label="Optimizador"
    )
