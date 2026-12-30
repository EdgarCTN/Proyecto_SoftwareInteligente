"""Endpoints de clasificación de imágenes."""
from hashlib import sha256

from fastapi import APIRouter, HTTPException, UploadFile

from app.db.sesion import SesionBD
from app.schemas.imagenes import Clasificacion
from app.services import historial, imagenes

router = APIRouter(prefix="/api/imagenes", tags=["imágenes"])


@router.get("/modelo")
def modelo() -> dict:
    return imagenes.informacion()


# def sin async: FastAPI la ejecuta en otro hilo y la API sigue respondiendo mientras clasifica
@router.post("/clasificar", response_model=Clasificacion)
def clasificar(archivo: UploadFile, sesion: SesionBD):
    datos = archivo.file.read(imagenes.MAX_BYTES + 1)
    if len(datos) > imagenes.MAX_BYTES:
        raise HTTPException(413, "La imagen pesa más de 10 MB. Sube una más liviana.")
    r = Clasificacion.model_validate(imagenes.clasificar(datos), from_attributes=True)
    # Se guarda el nombre y la huella de la foto, no la foto
    historial.guardar(sesion, "imagenes",
                      {"archivo": archivo.filename, "sha256": sha256(datos).hexdigest()},
                      {"clase": r.nombre, "confianza": r.confianza})
    return r
