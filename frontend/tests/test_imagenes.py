from streamlit.testing.v1 import AppTest

from services import api


def pantalla():
    from views import imagenes

    imagenes.mostrar()


def test_avisa_si_el_modelo_no_esta(monkeypatch):
    def fallar():
        raise api.ErrorAPI("Falta el archivo clasificador_imagenes.keras.")

    monkeypatch.setattr(api, "modelo_imagenes", fallar)
    app = AppTest.from_function(pantalla, default_timeout=30).run()
    assert not app.exception
    assert app.error[0].value == "Falta el archivo clasificador_imagenes.keras."
