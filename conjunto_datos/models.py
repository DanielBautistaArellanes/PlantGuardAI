from django.db import models
from catalogo.models import Cultivo

class Dataset(models.Model):
    """
    Mapea la tabla 'dataset' de MySQL.
    """
    id_Dataset = models.AutoField(primary_key=True, db_column='id_Dataset')
    dataset = models.CharField(max_length=45, db_column='dataset')
    ruta = models.FileField(upload_to='datasets/', max_length=100, db_column='ruta')
    numImgTotal = models.IntegerField(db_column='numImgTotal')
    numImgEntrenamiento = models.IntegerField(db_column='numImgEntrenamiento')
    numImgValidacion = models.IntegerField(db_column='numImgValidacion')
    numImgPrueba = models.IntegerField(db_column='numImgPrueba')
    numClases = models.IntegerField(db_column='numClases')

    # Relación fuerte on Cultivo
    cultivo = models.ForeignKey(
        Cultivo,
        on_delete=models.CASCADE,
        db_column='fk_id_cultivo',
        related_name='datasets_cultivo'
    )

    class Meta:
        db_table = 'dataset'
        verbose_name = 'Dataset'
        verbose_name_plural = 'Datasets'

    def __str__(self):
        return f"{self.dataset}"
