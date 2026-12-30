"""Las pruebas usan otra base de datos para no ensuciar el historial de la app."""
import os

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

url = make_url(os.getenv("DATABASE_URL", "postgresql+psycopg://eco:eco_local@db:5432/ecoresiduos"))
if not url.database.endswith("_pruebas"):
    nombre = f"{url.database}_pruebas"
    servidor = create_engine(url, isolation_level="AUTOCOMMIT")
    with servidor.connect() as conexion:
        if not conexion.scalar(text("SELECT 1 FROM pg_database WHERE datname = :n"), {"n": nombre}):
            conexion.execute(text(f'CREATE DATABASE "{nombre}"'))
    servidor.dispose()
    # Debe cambiarse antes de importar la app, que lee la URL al cargar
    os.environ["DATABASE_URL"] = url.set(database=nombre).render_as_string(hide_password=False)

from alembic.config import Config  # noqa: E402

from alembic import command  # noqa: E402

command.upgrade(Config("alembic.ini"), "head")
