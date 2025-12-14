from django.db import models
from conjunto_datos.models import Dataset
from cuentas.models import Usuario

class Modelo(models.Model):
    id_Modelo = models.AutoField(primary_key=True)

    fk_id_Dataset = models.ForeignKey(
        Dataset,
        on_delete=models.CASCADE,
        db_column='fk_id_Dataset'
    )

    fk_id_Usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        db_column='fk_id_Usuario'
    )

    modelo = models.CharField(max_length=45)
    pesos = models.CharField(max_length=100)

    epocas = models.IntegerField()
    batch_size = models.IntegerField()

    ruta_modelo = models.CharField(max_length=100)
    ruta_resultados = models.CharField(max_length=100)

    arquitectura = models.CharField(max_length=15)

    optimizador = models.CharField(
        max_length=10,
        choices=[("SGD","SGD"),("Adam","Adam")]
    )

    # MÉTRICAS DEL ENTRENAMIENTO (NO DE LA EVALUACIÓN)
    recall = models.FloatField()
    accuracy = models.FloatField()
    mAP50 = models.FloatField()
    mAP50_95 = models.FloatField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "modelo"

    def __str__(self):
        return f"{self.modelo}"
class Notificacion(models.Model):
    mensaje = models.CharField(max_length=255)
    fecha = models.DateTimeField(auto_now_add=True)
    modelo = models.ForeignKey(Modelo, on_delete=models.CASCADE)
    visto = models.BooleanField(default=False)
    tipo = models.CharField(max_length=50, default="mejora_modelo")

    def __str__(self):
        return f"{self.mensaje}"