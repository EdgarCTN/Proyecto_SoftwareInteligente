"""Configuración leída de variables de entorno."""
from pathlib import Path

from pydantic_settings import BaseSettings

# /srv dentro del contenedor
RAIZ = Path(__file__).resolve().parents[2]


class Ajustes(BaseSettings):
    database_url: str = "postgresql+psycopg://eco:eco_local@db:5432/ecoresiduos"
    models_dir: Path = RAIZ / "models"
    data_dir: Path = RAIZ / "data" / "processed"
    figuras_dir: Path = RAIZ / "docs" / "figuras"


ajustes = Ajustes()
