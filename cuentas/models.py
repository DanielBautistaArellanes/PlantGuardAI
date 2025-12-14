from django.db import models

from django.db import models

class Usuario(models.Model):
    id_usuario = models.AutoField(primary_key=True, db_column='id_Usuario')
    username   = models.CharField(max_length=25, unique=True)
    password   = models.CharField(max_length=256)   # hash
    tipo       = models.CharField(max_length=20, choices=[
        ('administrador','administrador'),
        ('experto','experto'),
        ('tester','tester'),
    ])
    nombre     = models.CharField(max_length=45)
    apellidoP  = models.CharField(max_length=45)
    apellidoM  = models.CharField(max_length=45)
    numero     = models.CharField(max_length=12)
    correo     = models.CharField(max_length=50,unique=True)
    token      = models.CharField(max_length=32)

    class Meta:
        db_table = 'usuario'

    def __str__(self):
        return f"{self.username} ({self.tipo})"

