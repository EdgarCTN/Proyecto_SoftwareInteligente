from streamlit.testing.v1 import AppTest

from services import api


def pantalla():
    from views import clustering

    clustering.mostrar()


def test_sin_paises(monkeypatch):
    monkeypatch.setattr(api, "modelo_clustering", lambda: {})
    monkeypatch.setattr(api, "paises_clustering", lambda: [])
    app = AppTest.from_function(pantalla, default_timeout=30).run()
    assert not app.exception
    assert app.info[0].value == "No hay países agrupados."
