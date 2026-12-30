"""Endpoints de resumen."""
from hashlib import sha256

from fastapi import APIRouter

from app.db.sesion import SesionBD
from app.schemas.resumen import Peticion, Resumen
from app.services import historial, resumen

router = APIRouter(prefix="/api/resumen", tags=["resumen"])


@router.get("/modelo")
def modelo() -> dict:
    return resumen.informacion()


@router.post("", response_model=Resumen)
def resumir(peticion: Peticion, sesion: SesionBD):
    r = Resumen.model_validate(resumen.resumir(peticion.texto, peticion.metodo, peticion.oraciones),
                               from_attributes=True)
    # El texto no se guarda, solo una huella para reconocer repeticiones
    historial.guardar(sesion, "resumen",
                      {"metodo": peticion.metodo, "oraciones": peticion.oraciones,
                       "huella": sha256(peticion.texto.encode()).hexdigest()[:16]},
                      {"palabras_original": r.palabras_original, "palabras_resumen": r.palabras_resumen})
    return r
