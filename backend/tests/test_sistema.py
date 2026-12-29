from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from app.db.sesion import motor, obtener_sesion
from app.main import app
from app.services.modulos import CATALOGO, listar_modulos

cliente = TestClient(app)


def test_salud_con_base_de_datos_real():
    respuesta = cliente.get("/api/salud")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok", "base_datos": "ok"}


def test_salud_sin_base_de_datos():
    class SesionCaida:
        def execute(self, *_):
            raise OperationalError("SELECT 1", {}, Exception("sin conexión"))

    app.dependency_overrides[obtener_sesion] = SesionCaida
    try:
        respuesta = cliente.get("/api/salud")
    finally:
        app.dependency_overrides.clear()
    assert respuesta.status_code == 503
    assert respuesta.json()["base_datos"] == "error"


def test_migracion_aplicada():
    with motor.connect() as conexion:
        assert conexion.execute(text("SELECT version_num FROM alembic_version")).scalar() == "0001"


def test_lista_de_modulos():
    respuesta = cliente.get("/api/modulos")
    assert respuesta.status_code == 200
    assert [m["id"] for m in respuesta.json()] == [fila[0] for fila in CATALOGO]


def test_modulo_disponible_solo_con_todos_sus_archivos(tmp_path):
    (tmp_path / "resumen_meta.json").write_text("{}")
    modulos = {m.id: m for m in listar_modulos(tmp_path, tmp_path)}
    assert modulos["resumen"].disponible
    assert not modulos["prediccion"].disponible
    assert "models/prediccion_mejor.pkl" in modulos["prediccion"].faltan
