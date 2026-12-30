"""Guardar y consultar el historial."""
import logging

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.modelos import Analisis


def guardar(sesion: Session, modulo: str, entrada: dict, resultado: dict) -> None:
    try:
        ultimo = sesion.scalar(select(Analisis).where(Analisis.modulo == modulo)
                               .order_by(Analisis.id.desc()).limit(1))
        # Streamlit repite peticiones al redibujar: no se guarda dos veces seguidas lo mismo
        if ultimo and ultimo.entrada == entrada:
            return
        sesion.add(Analisis(modulo=modulo, entrada=entrada, resultado=resultado))
        sesion.commit()
    except SQLAlchemyError:
        # Si falla el historial, el usuario igual recibe su resultado
        sesion.rollback()
        logging.getLogger(__name__).exception("No se pudo guardar el historial")


def listar(sesion: Session, modulo: str | None, limite: int, salto: int) -> dict:
    filtro = [Analisis.modulo == modulo] if modulo else []
    total = sesion.scalar(select(func.count()).select_from(Analisis).where(*filtro))
    filas = sesion.scalars(select(Analisis).where(*filtro).order_by(Analisis.id.desc())
                           .limit(limite).offset(salto)).all()
    return {"total": total, "elementos": filas}


def borrar(sesion: Session, id_: int) -> bool:
    fila = sesion.get(Analisis, id_)
    if fila is None:
        return False
    sesion.delete(fila)
    sesion.commit()
    return True
