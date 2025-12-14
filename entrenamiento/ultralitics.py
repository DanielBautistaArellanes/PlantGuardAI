from ultralytics import YOLO
import os
from django.conf import settings

from entrenamiento.models import Modelo, Notificacion
from entrenamiento.evaluacion import evaluar_modelo_metricas_principales


def ejecutar_entrenamiento_clasificacion(
        arquitectura,
        dataset_obj,
        dataset_path,
        epocas,
        batch,
        lr,
        optimizador,
        usuario,
        nombre_modelo_usuario):

    if arquitectura == "YOLOv8-cls":
        modelo_yolo = YOLO("yolov8n-cls.pt")
    else:
        modelo_yolo = YOLO("yolo11n-cls.pt")

    # ENTRENAMIENTO
    resultado = modelo_yolo.train(
        data=dataset_path,
        epochs=epocas,
        imgsz=224,
        batch=batch,
        lr0=lr,
        optimizer=optimizador.lower(),
        project="modelos",
        name=f"{nombre_modelo_usuario}_{arquitectura}_{dataset_obj.dataset}"
    )

    carpeta = resultado.save_dir
    pesos_path = os.path.join(carpeta, "weights", "best.pt")

    eval_result = evaluar_modelo_metricas_principales(pesos_path, dataset_path)

    modelo = Modelo.objects.create(
        fk_id_Dataset=dataset_obj,
        fk_id_Usuario=usuario,
        modelo=f"{nombre_modelo_usuario}_{arquitectura}_{dataset_obj.dataset}",
        pesos=pesos_path,
        epocas=epocas,
        batch_size=batch,
        ruta_modelo=pesos_path,
        ruta_resultados=carpeta,
        arquitectura=arquitectura,
        optimizador=optimizador,
        accuracy=eval_result["accuracy"],
        recall=eval_result["recall"],
        mAP50=eval_result["mAP50"],
        mAP50_95=eval_result["mAP50_95"]
    )

    # NOTIFICACIÓN
    modelos_previos = Modelo.objects.filter(
        fk_id_Dataset=dataset_obj,
        arquitectura=arquitectura
    ).exclude(id_Modelo=modelo.id_Modelo)

    es_mejor = False

    if modelos_previos.exists():
        mejor_prev = modelos_previos.order_by('-accuracy').first()
        if modelo.accuracy > mejor_prev.accuracy:
            es_mejor = True
    else:
        es_mejor = True

    if es_mejor:
        Notificacion.objects.create(
            mensaje=f"Nuevo mejor modelo para el dataset '{dataset_obj.dataset}' usando {arquitectura}.",
            modelo=modelo,
            tipo="mejora_modelo"
        )

    return {"id_modelo": modelo.id_Modelo}
