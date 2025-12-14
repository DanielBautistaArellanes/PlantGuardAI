from django.db import models
from conjunto_datos.models import Dataset
from entrenamiento.models import Modelo
from catalogo.models import Cultivo, Enfermedad


class EvaluacionModelo(models.Model):
    id_evaluacion = models.AutoField(db_column='id_Evaluacion', primary_key=True)
    f1_score = models.FloatField(db_column='f1_score', null=True, blank=True)
    correctas = models.IntegerField(db_column='correctas', null=True, blank=True)
    incorrectas = models.IntegerField(db_column='incorrectas', null=True, blank=True)
    total_predicciones = models.IntegerField(db_column='total_predicciones', null=True, blank=True)
    error_cuadratico_medio = models.FloatField(db_column='error_cuadratico_medio', null=True, blank=True)

    fk_id_modelo = models.IntegerField(db_column='fk_id_Modelo', null=True, blank=True)
    fk_eval_id_dataset = models.IntegerField(db_column='fk_eval_id_Dataset', null=True, blank=True)
    fk_eval_id_usuario = models.IntegerField(db_column='fk_eval_id_Usuario', null=True, blank=True)

    dataset = models.ForeignKey(
        Dataset,
        db_column='fk_id_Dataset_directo',
        on_delete=models.CASCADE,
        related_name='evaluaciones'
    )

    class Meta:
        db_table = 'evaluacion_modelo'
        managed = True 


class DeteccionEnfermedad(models.Model):
    id_deteccion = models.AutoField(db_column='id_Deteccion', primary_key=True)
    ruta_imagen = models.CharField(db_column='ruta_imagen', max_length=100)
    evaluacion = models.ForeignKey(
        EvaluacionModelo,
        db_column='fk_id_Evaluacion',
        on_delete=models.CASCADE,
        related_name='detecciones'
    )
    fk_id_enfermedad = models.IntegerField(db_column='fk_id_Enfermedad', null=True, blank=True)
    fk_id_cultivoenf = models.IntegerField(db_column='fk_id_CultivoEnf', null=True, blank=True)
    severidad = models.CharField(max_length=20, null=True, blank=True)

    class Meta:
        db_table = 'deteccion_enfermedad'
        managed = True  
