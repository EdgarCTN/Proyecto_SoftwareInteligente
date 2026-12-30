import pytest
from fastapi.testclient import TestClient

from app.core.ejemplo import TEXTO_EJEMPLO
from app.main import app

cliente = TestClient(app)


# Salida de la app anterior con el texto de ejemplo y 3 oraciones
def test_extractivo_igual_que_antes():
    r = cliente.post("/api/resumen", json={"texto": TEXTO_EJEMPLO}).json()
    assert (r["palabras_original"], r["palabras_resumen"]) == (264, 83)
    assert r["resumen"].startswith("Para que el sistema funcione")
    assert r["resumen"].endswith("abono para parques y huertos.")


@pytest.mark.parametrize("cambio", [{"texto": "muy corto"}, {"oraciones": 9}, {"metodo": "otro"},
                                    {"texto": "a " * 150_001}])
def test_peticion_no_valida(cambio):
    assert cliente.post("/api/resumen", json={"texto": TEXTO_EJEMPLO} | cambio).status_code == 422
