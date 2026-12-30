import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)
NUEVO = {"gpc_kg_hab_dia": 0.5, "comp_food_organic_waste_pct": 55, "comp_paper_cardboard_pct": 10,
         "comp_plastic_pct": 10, "comp_glass_pct": 3, "comp_metal_pct": 3, "comp_other_pct": 15}


# Valores obtenidos con la app anterior
def test_pais_igual_que_antes():
    r = cliente.get("/api/clustering/paises/PER").json()
    assert r["cluster"] == 2
    assert [v["iso3c"] for v in r["vecinos"]] == ["BOL", "ARM", "EGY", "SYR", "PHL"]
    assert r["vecinos"][0]["distancia"] == pytest.approx(0.45483, abs=1e-5)


def test_perfil_nuevo_igual_que_antes():
    r = cliente.post("/api/clustering/asignar", json=NUEVO).json()
    assert r["cluster"] == 2
    assert r["distancias"]["2"] == pytest.approx(0.9908, abs=1e-5)
    assert [v["iso3c"] for v in r["vecinos"]] == ["ARM", "PHL", "PER", "EGY", "BOL"]
    assert r["en_frontera"] is False


@pytest.mark.parametrize("cambio", [{"comp_plastic_pct": 60}, {"gpc_kg_hab_dia": 11}, {"comp_glass_pct": -1}])
def test_perfil_no_valido(cambio):
    assert cliente.post("/api/clustering/asignar", json=NUEVO | cambio).status_code == 422


def test_pais_sin_datos():
    assert cliente.get("/api/clustering/paises/IND").status_code == 404
