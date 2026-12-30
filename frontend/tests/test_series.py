from streamlit.testing.v1 import AppTest

from services import api


def pantalla():
    from views import series

    series.mostrar()


def test_avisa_si_no_hay_modelos(monkeypatch):
    def fallar():
        raise api.ErrorAPI("Falta el archivo serie_meta.json.")

    monkeypatch.setattr(api, "modelo_series", fallar)
    app = AppTest.from_function(pantalla, default_timeout=30).run()
    assert not app.exception
    assert app.error[0].value == "Falta el archivo serie_meta.json."
