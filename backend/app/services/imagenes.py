"""Clasificación de fotos, igual que en app/modules/imagenes.py. No entrena ni guarda las imágenes."""
import io
import json
from functools import lru_cache

import numpy as np
from PIL import Image, ImageOps

from app.core import contenedores as cfg
from app.core.config import ajustes
from app.services.prediccion import DatoInvalido, NoDisponible

MAX_BYTES = 10 * 1024 * 1024
MAX_PIXELES = 60_000_000  # evita que un archivo pequeño ocupe toda la memoria al abrirse


def _ruta(nombre: str):
    ruta = ajustes.models_dir / nombre
    if not ruta.is_file():
        raise NoDisponible(f"Falta el archivo {nombre}.")
    return ruta


@lru_cache
def meta() -> dict:
    datos = json.loads(_ruta("imagenes_meta.json").read_text(encoding="utf-8"))
    if json.loads(_ruta("clases_imagenes.json").read_text(encoding="utf-8")) != datos["clases"]:
        raise NoDisponible("clases_imagenes.json no coincide con imagenes_meta.json.")
    return datos


@lru_cache
def _modelo():
    from tensorflow import keras  # se importa al usarlo porque tarda

    return keras.models.load_model(_ruta("clasificador_imagenes.keras"))


def _abrir(datos: bytes) -> Image.Image:
    """RGB, con la rotación EXIF corregida y fondo blanco en las transparencias."""
    try:
        img = Image.open(io.BytesIO(datos), formats=("JPEG", "PNG"))
        if img.width * img.height > MAX_PIXELES:
            raise DatoInvalido("La imagen tiene demasiados píxeles. Redúcela e inténtalo de nuevo.")
        img.load()
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "LA", "P"):
            fondo = Image.new("RGBA", img.size, (255, 255, 255, 255))
            return Image.alpha_composite(fondo, img.convert("RGBA")).convert("RGB")
        return img.convert("RGB")
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
        raise DatoInvalido("No se pudo leer la imagen. Usa un archivo jpg o png válido.") from error


def _probabilidades(img: Image.Image) -> np.ndarray:
    import tensorflow as tf

    alto, ancho = meta()["features"]["entrada"][:2]
    x = tf.image.resize(np.asarray(img, dtype=np.uint8), (alto, ancho), method="bilinear")
    lote = np.asarray(x, dtype="float32")[None, ...]
    return np.asarray(_modelo()(lote, training=False))[0]


def _nombre(clase: str) -> str:
    return cfg.NOMBRES_CLASES.get(clase, clase)


def _fiabilidad(clase: str) -> dict:
    clases, matriz = meta()["clases"], meta()["matriz_confusion_test"]
    j = clases.index(clase)
    errores = sorted(((int(matriz[i][j]), clases[i]) for i in range(len(clases))
                      if i != j and matriz[i][j] > 0), reverse=True)[:2]
    d = meta()["por_clase_test"][clase]
    return {"precision": d["precision"], "recall": d["recall"], "n": int(d["support"]),
            "confundidas": [{"nombre": _nombre(c), "n": n} for n, c in errores]}


def clasificar(datos: bytes) -> dict:
    clases = meta()["clases"]
    probs = _probabilidades(_abrir(datos))
    orden = np.argsort(probs)[::-1]
    top = [(clases[i], float(probs[i])) for i in orden]
    clase, confianza = top[0]
    baja = confianza < cfg.UMBRAL_CONFIANZA
    peligro = next(({"nombre": _nombre(c), "principal": i == 0} for i, (c, p) in enumerate(top[:3])
                    if c in cfg.RESIDUOS_PELIGROSOS and (i == 0 or p >= cfg.UMBRAL_PELIGROSO_POSIBLE)), None)
    return {
        "clase": clase, "nombre": _nombre(clase), "confianza": confianza, "confianza_baja": baja,
        "probabilidades": [{"clase": c, "nombre": _nombre(c), "probabilidad": p} for c, p in top],
        "peligro": peligro,
        # Con confianza baja no se sugiere contenedor
        "contenedores": {} if baja else {k: e["clases"].get(clase) for k, e in cfg.CONTENEDORES.items()},
        "fiabilidad": _fiabilidad(clase),
    }


def informacion() -> dict:
    return {
        "meta": meta(),
        "nombres": cfg.NOMBRES_CLASES,
        "esquemas": [{"id": k, "nombre": e["nombre"], "fuente": e["fuente"]}
                     for k, e in cfg.CONTENEDORES.items()],
        "predeterminado": cfg.ESQUEMA_PREDETERMINADO,
        "aviso": cfg.AVISO_USO,
    }
