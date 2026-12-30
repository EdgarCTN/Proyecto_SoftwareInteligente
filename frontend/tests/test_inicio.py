from pathlib import Path

from streamlit.testing.v1 import AppTest

from services import api

MAIN = str(Path(__file__).resolve().parents[1] / "main.py")
MODULO = {"id": "resumen", "titulo": "Resumen", "descripcion": "Resume textos.",
          "disponible": True, "faltan": []}


def abrir(monkeypatch, respuesta):
    monkeypatch.setattr(api, "listar_modulos", respuesta)
    app = AppTest.from_file(MAIN, default_timeout=30)
    app.session_state["token"] = "de-prueba"
    return app.run()


def test_muestra_los_modulos(monkeypatch):
    app = abrir(monkeypatch, lambda: [MODULO])
    assert not app.exception
    assert [s.value for s in app.subheader] == ["Resumen"]


def test_avisa_si_no_hay_servidor(monkeypatch):
    def fallar():
        raise api.ErrorAPI("No hay conexión con el servidor.")

    app = abrir(monkeypatch, fallar)
    assert not app.exception
    assert app.error[0].value == "No hay conexión con el servidor."
    assert any(b.label == "Reintentar" for b in app.button)


def test_sin_modulos(monkeypatch):
    app = abrir(monkeypatch, lambda: [])
    assert app.info[0].value == "El servidor no tiene módulos registrados."
