import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)
ENTRADA = {"gdp": 13208, "poblacion": 5818553, "region_id": "EAS"}


# Valores obtenidos con la app anterior antes de migrar
@pytest.mark.parametrize("gdp,poblacion,region,esperado,avisos", [
    (13208, 5818553, "EAS", 0.8274841606145669, 0),
    (5000, 30000000, "LCN", 0.5630169414389662, 0),
    (60000, 50000, "NAC", 2.6014688531545467, 2),
])
def test_estimacion_igual_que_antes(gdp, poblacion, region, esperado, avisos):
    r = cliente.post("/api/prediccion/estimar",
                     json={"gdp": gdp, "poblacion": poblacion, "region_id": region})
    assert r.status_code == 200
    assert r.json()["estimacion"] == pytest.approx(esperado, abs=1e-9)
    assert len(r.json()["avisos"]) == avisos


def test_pais_igual_que_antes():
    r = cliente.get("/api/prediccion/paises/PER").json()
    assert r["ajuste"] == pytest.approx(0.7883677669864771, abs=1e-9)
    assert r["real"] == pytest.approx(0.739186947151457)


@pytest.mark.parametrize("cambio", [{"gdp": -1}, {"poblacion": 10}, {"region_id": "XXX"}])
def test_entrada_invalida(cambio):
    assert cliente.post("/api/prediccion/estimar", json=ENTRADA | cambio).status_code == 422


def test_pais_inexistente():
    assert cliente.get("/api/prediccion/paises/XXX").status_code == 404
