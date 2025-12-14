from ultralytics import YOLO
from .models import EvaluacionModelo
from entrenamiento.models import Modelo


def crear_evaluacion_para_modelo(modelo: Modelo, usuario_id=None):
    """
    Crea UNA fila en evaluacion_modelo que representa la evaluación
    (la usaremos como evaluación global de la corrida).
    """
    evaluacion = EvaluacionModelo.objects.create(
        fk_id_modelo=modelo.id_Modelo,
        fk_eval_id_dataset=modelo.fk_id_Dataset.id_Dataset,
        fk_eval_id_usuario=usuario_id,
        dataset=modelo.fk_id_Dataset,
        f1_score=None,
        correctas=0,
        incorrectas=0,
        total_predicciones=0,
        error_cuadratico_medio=None,
    )
    return evaluacion


def evaluar_modelo_clasificacion(modelo: Modelo, ruta_imagen: str):
    """
    SOLO hace la inferencia con YOLO cls y regresa la predicción.
    NO crea registros en la BD.
    """
    try:
        yolo_model = YOLO(modelo.pesos)
    except Exception as e:
        print(f" Error cargando pesos {modelo.pesos}: {e}")
        return {
            "arquitectura": modelo.arquitectura,
            "enfermedad": "Desconocido",
            "confianza": 0.0,
        }

    try:
        result = yolo_model(ruta_imagen)[0]
        clase = result.names[result.probs.top1]
        conf = float(result.probs.top1conf)
    except Exception as e:
        print(f" Error en inferencia con {modelo.arquitectura}: {e}")
        clase, conf = "Desconocido", 0.0

    return {
        "arquitectura": modelo.arquitectura,
        "enfermedad": clase,
        "confianza": round(conf, 4),
    }
