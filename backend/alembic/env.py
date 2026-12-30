"""Alembic usa la misma URL y las mismas tablas que la API."""
from alembic import context
from app.db import modelos  # noqa: F401  (registra las tablas)
from app.db.base import Base
from app.db.sesion import motor

with motor.connect() as conexion:
    context.configure(connection=conexion, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
