import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)


# Valores del primer mes (2026-11) obtenidos con la app anterior
@pytest.mark.parametrize("sid,valor,inferior,superior", [
    ("S1", 247923.564, 228988.475, 265775.445),
    ("S2", 24770.97, 21722.726, 27819.214),
    ("S3", 23967.194, None, None),
])
def test_pronostico_igual_que_antes(sid, valor, inferior, superior):
    r = cliente.get(f"/api/series/{sid}/pronostico").json()
    assert r["origen"] == "modelo"
    assert len(r["puntos"]) == 12
    primero = r["puntos"][0]
    assert primero["fecha"] == "2026-11"
    assert primero["pronostico"] == pytest.approx(valor, rel=1e-5)
    for clave, esperado in (("inferior", inferior), ("superior", superior)):
        if esperado is None:
            assert primero[clave] is None
        else:
            assert primero[clave] == pytest.approx(esperado, rel=1e-5)


def test_recortes():
    r = cliente.get("/api/series/S1/pronostico?meses=3&historico=36").json()
    assert (len(r["puntos"]), len(r["historico"])) == (3, 36)


@pytest.mark.parametrize("ruta,codigo", [("S9/pronostico", 404), ("S1/pronostico?meses=13", 422),
                                         ("S1/pronostico?meses=0", 422)])
def test_peticion_no_valida(ruta, codigo):
    assert cliente.get(f"/api/series/{ruta}").status_code == codigo
