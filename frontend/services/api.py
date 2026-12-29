"""Cliente de la API. Es el único lugar del frontend que hace peticiones."""
import os

import httpx

API_URL = os.getenv("API_URL", "http://backend:8000")


class ErrorAPI(Exception):
    """Mensaje que se puede mostrar al usuario."""


def _pedir(ruta: str):
    try:
        respuesta = httpx.get(f"{API_URL}{ruta}", timeout=5)
        respuesta.raise_for_status()
        return respuesta.json()
    except httpx.HTTPStatusError as error:
        codigo = error.response.status_code
        raise ErrorAPI(f"El servidor respondió con un error ({codigo}). Revisa sus registros.") from error
    except (httpx.HTTPError, ValueError) as error:
        raise ErrorAPI("No hay conexión con el servidor. Comprueba que el backend esté en marcha.") from error


def listar_modulos() -> list[dict]:
    return _pedir("/api/modulos")
