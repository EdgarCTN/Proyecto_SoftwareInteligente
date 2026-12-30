"""Conexión a PostgreSQL."""
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import ajustes

motor = create_engine(ajustes.database_url, pool_pre_ping=True, connect_args={"connect_timeout": 3})
CrearSesion = sessionmaker(motor)


def obtener_sesion() -> Iterator[Session]:
    with CrearSesion() as sesion:
        yield sesion


# Para pedir la sesión como parámetro en un endpoint
SesionBD = Annotated[Session, Depends(obtener_sesion)]
