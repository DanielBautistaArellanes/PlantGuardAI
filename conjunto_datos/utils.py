# Estadia/conjunto_datos/utils.py
from pathlib import Path
from django.conf import settings
import zipfile
import os

IMAGEN_EXTS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp'}

def destino_extraccion(dataset_id: int) -> Path:
    """
    Devuelve la carpeta destino para extraer el ZIP:
    MEDIA_ROOT/datasets/ds_<id>/
    """
    base = Path(settings.MEDIA_ROOT) / 'datasets' / f'ds_{dataset_id}'
    base.mkdir(parents=True, exist_ok=True)
    return base

def extraer_zip(ruta_zip_absoluta: str, destino: Path) -> int:
    """
    Extrae un ZIP en 'destino'. Retorna el conteo de imágenes encontradas.
    """
    count_imgs = 0
    # Asegura carpeta destino
    destino.mkdir(parents=True, exist_ok=True)
    # Extraer
    with zipfile.ZipFile(ruta_zip_absoluta, 'r') as z:
        z.extractall(destino)
    # Contar imágenes
    for p in destino.rglob('*'):
        if p.is_file() and p.suffix.lower() in IMAGEN_EXTS:
            count_imgs += 1
    return count_imgs

def listar_imagenes_directorio(ruta, limit=None):
    """
    Lista imágenes dentro de un directorio y sus subcarpetas.
    Acepta rutas tipo string (no requiere Path.exists()).
    """
    imagenes = []
    base_media = os.path.abspath("media")

    # Validar que la ruta exista
    if not os.path.isdir(ruta):
        return []

    for root, _, files in os.walk(ruta):
        for f in files:
            if f.lower().endswith(('.jpg', '.jpeg', '.png')):
                rel_path = os.path.relpath(os.path.join(root, f), base_media)
                imagenes.append(f"/media/{rel_path.replace(os.sep, '/')}")
                if limit and len(imagenes) >= limit:
                    return imagenes
    return imagenes