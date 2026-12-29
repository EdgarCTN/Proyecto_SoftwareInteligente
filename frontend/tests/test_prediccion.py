from streamlit.testing.v1 import AppTest

from services import api


def pantalla():
    from views import prediccion

    prediccion.mostrar()


def test_avisa_si_el_modelo_no_esta(monkeypatch):
    def fallar():
        raise api.ErrorAPI("Falta el archivo prediccion_mejor.pkl.")

    monkeypatch.setattr(api, "modelo_prediccion", fallar)
    app = AppTest.from_function(pantalla, default_timeout=30).run()
    assert not app.exception
    assert app.error[0].value == "Falta el archivo prediccion_mejor.pkl."
