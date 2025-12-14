from django.db import models

class Cultivo(models.Model):
   
    id_Cultivo = models.AutoField(primary_key=True, db_column='id_Cultivo')
    cultivo = models.CharField(max_length=45, db_column='cultivo')
    descripcion = models.CharField(max_length=45, db_column='descripcion')
    cuidados = models.CharField(max_length=100, db_column='cuidados')

    class Meta:
        db_table = 'cultivo'
        verbose_name = 'Cultivo'
        verbose_name_plural = 'Cultivos'

    def __str__(self):
        return f"{self.cultivo}"


class Enfermedad(models.Model):
  
    id_Enfermedad = models.AutoField(primary_key=True, db_column='id_Enfermedad')
    enfermedad = models.CharField(max_length=45, db_column='enfermedad')
    descripcion = models.CharField(max_length=200, db_column='descripcion')
    tratamiento = models.CharField(max_length=100, db_column='tratamiento')

    #  Relación fuerte con Cultivo
    cultivo = models.ForeignKey(
        Cultivo,
        on_delete=models.CASCADE,
        db_column='fk_id_cultivo',
        related_name='enfermedades_cultivo'
    )

    class Meta:
        db_table = 'enfermedad'
        verbose_name = 'Enfermedad'
        verbose_name_plural = 'Enfermedades'
        # (id_Enfermedad, fk_id_cultivo)
        constraints = [
            models.UniqueConstraint(
                fields=['id_Enfermedad', 'cultivo'],
                name='uq_enfermedad_cultivo'
            )
        ]

    def __str__(self):
        cul = getattr(self.cultivo, 'cultivo', '—')
        return f"{self.enfermedad} ({cul})"
