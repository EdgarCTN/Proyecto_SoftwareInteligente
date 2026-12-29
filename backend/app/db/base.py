"""Clase base de las tablas. Los modelos llegan con el historial (fase 7)."""
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
