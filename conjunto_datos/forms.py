from django import forms
from .models import Dataset

class DatasetForm(forms.ModelForm):
    """
    Entradas:
        POST/FILES: dataset, ruta(.zip), num* (enteros), numClases, cultivo.
    Salidas:
        Instancia validada o errores.
    """
    class Meta:
        model = Dataset
        fields = [
            'dataset', 'ruta',
            'numImgTotal', 'numImgEntrenamiento', 'numImgValidacion', 'numImgPrueba',
            'numClases', 'cultivo'
        ]
        labels = {
            'dataset': 'Nombre del Dataset',
            'ruta': 'Archivo ZIP',
            'numImgTotal': 'Imágenes totales',
            'numImgEntrenamiento': 'Imágenes de entrenamiento',
            'numImgValidacion': 'Imágenes de validación',
            'numImgPrueba': 'Imágenes de prueba',
            'numClases': 'Número de clases',
            'cultivo': 'Cultivo asociado',
        }
        widgets = {
            'dataset': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 45}),
            'ruta': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.zip'}),
            'numImgTotal': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'numImgEntrenamiento': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'numImgValidacion': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'numImgPrueba': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'numClases': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'cultivo': forms.Select(attrs={'class': 'form-select'}),
        }

    # ============================
    # VALIDAR QUE NO HAYA DUPLICADOS
    # ============================
    def clean_dataset(self):
        nombre = self.cleaned_data['dataset'].strip()

        # Consulta de posibles duplicados (case-insensitive)
        qs = Dataset.objects.filter(dataset__iexact=nombre)

        # Evitar que marque duplicado cuando estás editando
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)

        if qs.exists():
            raise forms.ValidationError("Ya existe un dataset con este nombre.")

        return nombre

    def clean_ruta(self):
        f = self.cleaned_data.get('ruta')
        if f:
            name = f.name.lower()
            if not name.endswith('.zip'):
                raise forms.ValidationError("El archivo debe ser un .zip")
            if f.size and f.size > 200 * 1024 * 1024:
                raise forms.ValidationError("El ZIP no debe superar 200MB.")
        return f

    def clean(self):
        data = super().clean()
        a = data.get('numImgEntrenamiento') or 0
        b = data.get('numImgValidacion') or 0
        c = data.get('numImgPrueba') or 0
        total = data.get('numImgTotal') or 0
        if total and (a + b + c) > total:
            self.add_error('numImgTotal', "La suma (entrenamiento+validación+prueba) no puede exceder el total.")
        return data
