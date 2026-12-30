from pathlib import Path

from streamlit.testing.v1 import AppTest

from services import api

MAIN = str(Path(__file__).resolve().parents[1] / "main.py")


def abrir():
    return AppTest.from_file(MAIN, default_timeout=30).run()


def entrar(app):
    app.text_input(key="entrar_nombre").input("ana")
    app.text_input(key="entrar_clave").input("clave-segura")
    next(b for b in app.button if b.label == "Entrar").click().run()


def test_entrar_guarda_el_token(monkeypatch):
    monkeypatch.setattr(api, "iniciar_sesion", lambda n, c: {"token": "abc", "nombre": n})
    monkeypatch.setattr(api, "listar_modulos", lambda: [])
    app = abrir()
    entrar(app)
    assert not app.exception
    assert app.session_state["token"] == "abc"


def test_clave_incorrecta(monkeypatch):
    def fallar(nombre, clave):
        raise api.ErrorAPI("Usuario o contraseña incorrectos.")

    monkeypatch.setattr(api, "iniciar_sesion", fallar)
    app = abrir()
    entrar(app)
    assert app.error[0].value == "Usuario o contraseña incorrectos."
    assert "token" not in app.session_state


def test_explica_por_que_el_usuario_no_vale():
    app = abrir()
    app.text_input(key="crear_nombre").input("edgar@correo")
    app.text_input(key="crear_clave").input("clave-segura")
    app.text_input(key="crear_repetida").input("clave-segura")
    next(b for b in app.button if b.label == "Crear cuenta").click().run()
    assert not app.exception
    assert app.warning[0].value.startswith("Ese usuario no es válido.")
