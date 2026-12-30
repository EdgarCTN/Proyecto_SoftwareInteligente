"""Tablas de la base de datos."""
from datetime import datetime

from sqlalchemy import JSON, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Analisis(Base):
    __tablename__ = "analisis"

    id: Mapped[int] = mapped_column(primary_key=True)
    modulo: Mapped[str] = mapped_column(String(20), index=True)
    # Cada módulo tiene campos distintos, por eso van como JSON
    entrada: Mapped[dict] = mapped_column(JSON)
    resultado: Mapped[dict] = mapped_column(JSON)
    creado: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
