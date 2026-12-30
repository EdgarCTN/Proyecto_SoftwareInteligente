"""Endpoints de predicción."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.core.config import ajustes
from app.db.sesion import SesionBD
from app.schemas.prediccion import DetallePais, Entrada, Estimacion, Pais
from app.services import historial, prediccion

router = APIRouter(prefix="/api/prediccion", tags=["predicción"])

# Lista fija: así nadie puede pedir otros archivos del servidor
FIGURAS = {"comparacion": "m1_comparacion_cv.png", "real-vs-predicho": "m1_real_vs_predicho.png"}


@router.get("/modelo")
def modelo() -> dict:
    return prediccion.meta()


@router.post("/estimar", response_model=Estimacion)
def estimar(entrada: Entrada, sesion: SesionBD):
    r = Estimacion.model_validate(prediccion.estimar(entrada), from_attributes=True)
    historial.guardar(sesion, "prediccion", entrada.model_dump(),
                      {"estimacion": r.estimacion, "total_t_anio": r.total_t_anio})
    return r


@router.get("/paises", response_model=list[Pais])
def paises():
    return prediccion.paises()


@router.get("/paises/{iso3c}", response_model=DetallePais)
def pais(iso3c: str):
    detalle = prediccion.detalle_pais(iso3c)
    if detalle is None:
        raise HTTPException(404, "No existe ese país en los datos.")
    return detalle


@router.get("/figuras/{nombre}")
def figura(nombre: str):
    ruta = ajustes.figuras_dir / FIGURAS.get(nombre, "")
    if not ruta.is_file():
        raise HTTPException(404, "Figura no disponible.")
    return FileResponse(ruta)
