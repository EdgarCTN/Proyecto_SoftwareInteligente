"""Cliente de la API. Es el único lugar del frontend que hace peticiones."""
import os

import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://backend:8000")


class ErrorAPI(Exception):
    """Mensaje que se puede mostrar al usuario."""


def _pedir(ruta: str, datos: dict | None = None, binario: bool = False, archivos: dict | None = None,
           espera: int = 10, metodo: str | None = None):
    try:
        metodo = metodo or ("POST" if datos or archivos else "GET")
        # La primera clasificación tarda porque carga TensorFlow
        token = st.session_state.get("token")
        cabeceras = {"Authorization": f"Bearer {token}"} if token else None
        respuesta = httpx.request(metodo, f"{API_URL}{ruta}", json=datos, files=archivos, headers=cabeceras,
                                  timeout=90 if archivos else espera)
        respuesta.raise_for_status()
        return respuesta.content if binario else respuesta.json()
    except httpx.HTTPStatusError as error:
        # Token vencido o no válido: volver a la pantalla de acceso
        if error.response.status_code == 401 and st.session_state.get("token"):
            st.session_state.clear()
            st.session_state["aviso_sesion"] = "Tu sesión terminó. Vuelve a entrar."
            st.rerun()
        try:
            detalle = error.response.json()["detail"]
        except (ValueError, KeyError):
            detalle = None
        if not isinstance(detalle, str):
            detalle = f"El servidor respondió con un error ({error.response.status_code})."
        raise ErrorAPI(detalle) from error
    except (httpx.HTTPError, ValueError) as error:
        raise ErrorAPI("No hay conexión con el servidor. Comprueba que el backend esté en marcha.") from error


def listar_modulos() -> list[dict]:
    return _pedir("/api/modulos")


def modelo_prediccion() -> dict:
    return _pedir("/api/prediccion/modelo")


def estimar(datos: dict) -> dict:
    return _pedir("/api/prediccion/estimar", datos)


def listar_paises() -> list[dict]:
    return _pedir("/api/prediccion/paises")


def detalle_pais(iso3c: str) -> dict:
    return _pedir(f"/api/prediccion/paises/{iso3c}")


def figura_prediccion(nombre: str) -> bytes:
    return _pedir(f"/api/prediccion/figuras/{nombre}", binario=True)


def modelo_imagenes() -> dict:
    return _pedir("/api/imagenes/modelo")


def clasificar(nombre: str, contenido: bytes) -> dict:
    return _pedir("/api/imagenes/clasificar", archivos={"archivo": (nombre, contenido)})


def modelo_series() -> dict:
    return _pedir("/api/series/modelo")


def pronostico(sid: str, meses: int, historico: int) -> dict:
    return _pedir(f"/api/series/{sid}/pronostico?meses={meses}&historico={historico}")


def figura_series(nombre: str) -> bytes:
    return _pedir(f"/api/series/figuras/{nombre}", binario=True)


def modelo_clustering() -> dict:
    return _pedir("/api/clustering/modelo")


def paises_clustering() -> list[dict]:
    return _pedir("/api/clustering/paises")


def perfil_pais(iso3c: str) -> dict:
    return _pedir(f"/api/clustering/paises/{iso3c}")


def asignar_perfil(valores: dict) -> dict:
    return _pedir("/api/clustering/asignar", valores)


def figura_clustering(nombre: str) -> bytes:
    return _pedir(f"/api/clustering/figuras/{nombre}", binario=True)


def modelo_resumen() -> dict:
    return _pedir("/api/resumen/modelo")


def resumir(texto: str, metodo: str, oraciones: int) -> dict:
    # El abstractivo puede tardar minutos, sobre todo la primera vez
    return _pedir("/api/resumen", {"texto": texto, "metodo": metodo, "oraciones": oraciones},
                  espera=1800 if metodo == "abstractivo" else 30)


def listar_historial(modulo: str | None, salto: int = 0) -> dict:
    filtro = f"&modulo={modulo}" if modulo else ""
    return _pedir(f"/api/historial?limite=20&salto={salto}{filtro}")


def borrar_registro(id_: int) -> dict:
    return _pedir(f"/api/historial/{id_}", metodo="DELETE")


def iniciar_sesion(nombre: str, clave: str) -> dict:
    return _pedir("/api/auth/login", {"nombre": nombre, "clave": clave})


def registrar(nombre: str, clave: str) -> dict:
    return _pedir("/api/auth/registro", {"nombre": nombre, "clave": clave})
