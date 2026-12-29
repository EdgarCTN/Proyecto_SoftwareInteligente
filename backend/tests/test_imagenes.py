import io

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app

cliente = TestClient(app)


def subir(datos: bytes):
    return cliente.post("/api/imagenes/clasificar", files={"archivo": ("foto.png", datos, "image/png")})


def test_resultado_igual_que_antes():
    # Imagen generada; los valores salen de la app anterior
    y, x = np.mgrid[0:300, 0:400]
    png = io.BytesIO()
    Image.fromarray(np.stack([x % 256, y % 256, (x + y) % 256], -1).astype("uint8")).save(png, "PNG")
    r = subir(png.getvalue())
    assert r.status_code == 200
    top = r.json()["probabilidades"][:3]
    assert [p["clase"] for p in top] == ["cardboard", "paper", "biological"]
    assert [p["probabilidad"] for p in top] == pytest.approx([0.805932, 0.0876, 0.042709], abs=1e-4)
    assert r.json()["contenedores"]["proyecto"]["color"] == "azul"


@pytest.mark.parametrize("datos,codigo", [
    (b"esto no es una imagen", 422),
    (b"0" * (10 * 1024 * 1024 + 1), 413),
])
def test_archivo_no_valido(datos, codigo):
    assert subir(datos).status_code == codigo
