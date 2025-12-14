from cuentas.models import Usuario
from django.core.mail import send_mail
from entrenamiento.models import Modelo

def verificar_mejora_modelo(modelo):
    modelos_previos = Modelo.objects.filter(
        arquitectura=modelo.arquitectura,
        fk_id_Dataset=modelo.fk_id_Dataset
    ).exclude(id_Modelo=modelo.id_Modelo)

    if not modelos_previos.exists():
        return

    mejor_anterior = modelos_previos.order_by("-accuracy").first()

    if modelo.accuracy > mejor_anterior.accuracy:
        usuarios = Usuario.objects.filter(
            tipo__in=["administrador", "experto"]
        )

        for u in usuarios:
            send_mail(
                "Nuevo modelo con mejor desempeño",
                f"El modelo {modelo.modelo} superó el rendimiento previo.\n"
                f"Accuracy: {modelo.accuracy:.4f}",
                "noreply@estadia.com",
                [u.correo],
            )
