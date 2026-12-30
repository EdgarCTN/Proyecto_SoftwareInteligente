"""Endpoints del historial."""
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query

from app.db.sesion import SesionBD
from app.schemas.historial import Pagina
from app.services import historial

router = APIRouter(prefix="/api/historial", tags=["historial"])

Modulo = Literal["prediccion", "imagenes", "series", "clustering", "resumen"]


@router.get("", response_model=Pagina)
def listar(sesion: SesionBD, modulo: Modulo | None = None,
           limite: Annotated[int, Query(ge=1, le=100)] = 50, salto: Annotated[int, Query(ge=0)] = 0):
    return historial.listar(sesion, modulo, limite, salto)


@router.delete("/{id_}")
def borrar(id_: int, sesion: SesionBD) -> dict:
    if not historial.borrar(sesion, id_):
        raise HTTPException(404, "Ese registro no existe.")
    return {"borrado": id_}
