"""Endpoints de series temporales."""
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from app.core.config import ajustes
from app.core.contenedores import AVISO_USO
from app.db.sesion import SesionBD
from app.schemas.series import Pronostico
from app.services import historial, series

router = APIRouter(prefix="/api/series", tags=["series temporales"])

FIGURAS = {"S1": "m2_eda_S1.png", "S2": "m2_eda_S2.png", "S3": "m2_eda_S3.png",
           "comparacion": "m2_comparacion.png"}


@router.get("/modelo")
def modelo() -> dict:
    return {"meta": series.meta(), "nombres": series.NOMBRES, "aviso": AVISO_USO}


@router.get("/figuras/{nombre}")
def figura(nombre: str):
    ruta = ajustes.figuras_dir / FIGURAS.get(nombre, "")
    if not ruta.is_file():
        raise HTTPException(404, "Figura no disponible.")
    return FileResponse(ruta)


@router.get("/{sid}/pronostico", response_model=Pronostico)
def pronostico(sid: str, sesion: SesionBD, meses: Annotated[int, Query(ge=1, le=12)] = 12,
               historico: Annotated[int, Query(ge=0)] = 60):
    resultado = series.consultar(sid, meses, historico)
    if resultado is None:
        raise HTTPException(404, "No existe esa serie.")
    r = Pronostico.model_validate(resultado, from_attributes=True)
    final = r.puntos[-1]
    historial.guardar(sesion, "series", {"serie": sid, "meses": meses},
                      {"hasta": final.fecha, "pronostico": final.pronostico})
    return r
