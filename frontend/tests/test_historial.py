from streamlit.testing.v1 import AppTest

from services import api


def pantalla():
    from views import historial

    historial.mostrar()


def abrir(monkeypatch, elementos):
    monkeypatch.setattr(api, "listar_historial",
                        lambda modulo, salto=0: {"total": len(elementos), "elementos": elementos})
    return AppTest.from_function(pantalla, default_timeout=30).run()


def test_sin_registros(monkeypatch):
    app = abrir(monkeypatch, [])
    assert not app.exception
    assert app.info[0].value.startswith("Todavía no hay análisis")


def test_muestra_la_tabla(monkeypatch):
    registro = {"id": 1, "modulo": "clustering", "entrada": {"pais": "PER"},
                "resultado": {"cluster": 2}, "creado": "2026-12-30T15:00:00Z"}
    app = abrir(monkeypatch, [registro])
    assert not app.exception
    assert app.table[0].value["Entrada"].iloc[0] == "País: PER"
    assert app.caption[0].value == "1 registro"
