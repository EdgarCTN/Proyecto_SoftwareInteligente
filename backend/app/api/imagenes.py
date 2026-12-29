"""Endpoints de clasificación de imágenes."""
from fastapi import APIRouter, HTTPException, UploadFile

from app.schemas.imagenes import Clasificacion
from app.services import imagenes

router = APIRouter(prefix="/api/imagenes", tags=["imágenes"])


@router.get("/modelo")
def modelo() -> dict:
    return imagenes.informacion()


# def sin async: FastAPI la ejecuta en otro hilo y la API sigue respondiendo mientras clasifica
@router.post("/clasificar", response_model=Clasificacion)
def clasificar(archivo: UploadFile):
    datos = archivo.file.read(imagenes.MAX_BYTES + 1)
    if len(datos) > imagenes.MAX_BYTES:
        raise HTTPException(413, "La imagen pesa más de 10 MB. Sube una más liviana.")
    return imagenes.clasificar(datos)
