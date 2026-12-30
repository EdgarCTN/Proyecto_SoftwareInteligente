"""Endpoints de clustering."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.core.config import ajustes
from app.core.contenedores import AVISO_USO
from app.db.sesion import SesionBD
from app.schemas.clustering import Perfil, PerfilNuevo
from app.services import clustering, historial

router = APIRouter(prefix="/api/clustering", tags=["clustering"])

FIGURAS = {"codo": "m4_codo_silhouette.png", "dendrograma": "m4_dendrograma.png",
           "perfiles": "m4_perfiles.png"}


@router.get("/modelo")
def modelo() -> dict:
    return {**clustering.informacion(), "aviso": AVISO_USO}


@router.get("/paises")
def paises() -> list[dict]:
    return clustering.paises()


@router.get("/paises/{iso3c}", response_model=Perfil)
def pais(iso3c: str, sesion: SesionBD):
    perfil = clustering.perfil_pais(iso3c)
    if perfil is None:
        raise HTTPException(404, "Ese país no está entre los agrupados.")
    r = Perfil.model_validate(perfil, from_attributes=True)
    historial.guardar(sesion, "clustering", {"pais": iso3c}, {"cluster": r.cluster})
    return r


@router.post("/asignar", response_model=Perfil)
def asignar(perfil: PerfilNuevo, sesion: SesionBD):
    r = Perfil.model_validate(clustering.asignar(perfil.model_dump()), from_attributes=True)
    historial.guardar(sesion, "clustering", perfil.model_dump(), {"cluster": r.cluster})
    return r


@router.get("/figuras/{nombre}")
def figura(nombre: str):
    ruta = ajustes.figuras_dir / FIGURAS.get(nombre, "")
    if not ruta.is_file():
        raise HTTPException(404, "Figura no disponible.")
    return FileResponse(ruta)
