import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.core.ejemplo import TEXTO_EJEMPLO
from app.db.modelos import Analisis
from app.db.sesion import CrearSesion, motor
from app.main import app

cliente = TestClient(app)


@pytest.fixture(autouse=True)
def historial_vacio():
    # Seguro extra: nunca borrar la base de la app
    assert motor.url.database.endswith("_pruebas")
    with CrearSesion() as sesion:
        sesion.execute(delete(Analisis))
        sesion.commit()


def resumir(oraciones=3):
    cuerpo = {"texto": TEXTO_EJEMPLO, "oraciones": oraciones}
    assert cliente.post("/api/resumen", json=cuerpo).status_code == 200


def test_guarda_sin_el_texto():
    resumir()
    pagina = cliente.get("/api/historial").json()
    assert pagina["total"] == 1
    registro = pagina["elementos"][0]
    assert registro["resultado"] == {"palabras_original": 264, "palabras_resumen": 83}
    assert "texto" not in registro["entrada"]


def test_no_repite_y_ordena_del_mas_nuevo():
    resumir(3)
    resumir(3)
    resumir(2)
    elementos = cliente.get("/api/historial?modulo=resumen").json()["elementos"]
    assert [e["entrada"]["oraciones"] for e in elementos] == [2, 3]
    assert cliente.get("/api/historial?modulo=series").json()["total"] == 0


def test_borrar():
    resumir()
    id_ = cliente.get("/api/historial").json()["elementos"][0]["id"]
    assert cliente.delete(f"/api/historial/{id_}").status_code == 200
    assert cliente.delete(f"/api/historial/{id_}").status_code == 404


def test_filtro_no_valido():
    assert cliente.get("/api/historial?modulo=otro").status_code == 422
