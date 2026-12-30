from streamlit.testing.v1 import AppTest

from services import api


def pantalla():
    from views import resumen

    resumen.mostrar()


def test_pide_texto_antes_de_resumir(monkeypatch):
    info = {"meta": {}, "faltan": ["torch"], "ejemplo": "", "aviso": ""}
    monkeypatch.setattr(api, "modelo_resumen", lambda: info)
    app = AppTest.from_function(pantalla, default_timeout=30).run()
    next(b for b in app.button if b.label == "Resumir").click().run()
    assert not app.exception
    assert app.warning[0].value == "Escribe, pega o sube un texto."
