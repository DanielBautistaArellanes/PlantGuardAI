from django import forms
from .models import Cultivo, Enfermedad


class CultivoForm(forms.ModelForm):
    """
    Formulario para crear/editar Cultivo.

    Entradas:
        - Datos del POST con: 'cultivo', 'descripcion', 'cuidados'.
    Salidas:
        - Instancia de Cultivo validada (o errores de validación).
    Descripción:
        - Valida longitudes y espacios; estandariza texto.
    """
    class Meta:
        model = Cultivo
        fields = ['cultivo', 'descripcion', 'cuidados']
        labels = {
            'cultivo': 'Nombre del cultivo',
            'descripcion': 'Descripción',
            'cuidados': 'Cuidados (texto libre)',
        }
        widgets = {
            'cultivo': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 45}),
            'descripcion': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 45}),
            'cuidados': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 100}),
        }

    def clean_cultivo(self):
        v = self.cleaned_data['cultivo'].strip()
        if not v:
            raise forms.ValidationError("El nombre del cultivo es obligatorio.")

        # === VALIDACIÓN PARA EVITAR DUPLICADOS ===
        qs = Cultivo.objects.filter(cultivo__iexact=v)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("Ya existe un cultivo con este nombre.")

        return v

    def clean_descripcion(self):
        return self.cleaned_data['descripcion'].strip()

    def clean_cuidados(self):
        return self.cleaned_data['cuidados'].strip()


class EnfermedadForm(forms.ModelForm):
    """
    Formulario para crear/editar Enfermedad.

    Entradas:
        - Datos del POST con: 'enfermedad', 'descripcion', 'tratamiento', 'cultivo'.
    Salidas:
        - Instancia de Enfermedad validada (o errores).
    Descripción:
        - Valida campos de texto y selecciona el Cultivo al que pertenece.
    """
    class Meta:
        model = Enfermedad
        fields = ['enfermedad', 'descripcion', 'tratamiento', 'cultivo']
        labels = {
            'enfermedad': 'Nombre de la enfermedad',
            'descripcion': 'Descripción',
            'tratamiento': 'Tratamiento',
            'cultivo': 'Cultivo asociado',
        }
        widgets = {
            'enfermedad': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 45}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'maxlength': 200}),
            'tratamiento': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 100}),
            'cultivo': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_enfermedad(self):
        v = self.cleaned_data['enfermedad'].strip()
        if not v:
            raise forms.ValidationError("El nombre de la enfermedad es obligatorio.")

        qs = Enfermedad.objects.filter(enfermedad__iexact=v)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("Ya existe una enfermedad con este nombre.")

        return v

    def clean_descripcion(self):
        return self.cleaned_data['descripcion'].strip()

    def clean_tratamiento(self):
        return self.cleaned_data['tratamiento'].strip()
