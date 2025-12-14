from django import forms
from conjunto_datos.models import Dataset


class FiltroReportesForm(forms.Form):

    # Arquitecturas permitidas
    ARQUITECTURAS = [
        ("", "Todas"),
        ("YOLOv8", "YOLOv8"),
        ("YOLOv11", "YOLOv11"),
    ]

    # Métricas disponibles
    METRICAS = [
        ("accuracy", "Accuracy (entrenamiento)"),
        ("recall", "Recall (entrenamiento)"),
        ("mAP50", "mAP50"),
        ("mAP50_95", "mAP50-95"),
        ("f1_score", "F1-Score (evaluación)"),
    ]

    arquitectura = forms.ChoiceField(
        choices=ARQUITECTURAS,
        required=False,
        label="Arquitectura"
    )

    dataset = forms.ModelChoiceField(
        queryset=Dataset.objects.all(),
        required=False,
        label="Dataset"
    )

    accuracy_min = forms.FloatField(required=False, label="Accuracy mínimo")
    accuracy_max = forms.FloatField(required=False, label="Accuracy máximo")

    fecha_desde = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
        label="Fecha desde"
    )

    fecha_hasta = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
        label="Fecha hasta"
    )

    metrica = forms.ChoiceField(
        choices=METRICAS,
        required=True,
        label="Métrica para la gráfica"
    )

    # Selección de dos arquitecturas para comparativa
    arquitectura_1 = forms.ChoiceField(
        choices=ARQUITECTURAS[1:],  # quita "Todas"
        required=False,
        label="Arquitectura 1"
    )

    arquitectura_2 = forms.ChoiceField(
        choices=ARQUITECTURAS[1:],  # quita "Todas"
        required=False,
        label="Arquitectura 2"
    )
