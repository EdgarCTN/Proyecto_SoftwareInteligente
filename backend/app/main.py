"""Punto de entrada de la API."""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import clustering, historial, imagenes, prediccion, resumen, series, sistema
from app.services.prediccion import DatoInvalido, NoDisponible

app = FastAPI(title="EcoResiduos IA", version="0.7.0")
app.include_router(sistema.router)
app.include_router(prediccion.router)
app.include_router(imagenes.router)
app.include_router(series.router)
app.include_router(clustering.router)
app.include_router(resumen.router)
app.include_router(historial.router)


# Los errores de la lógica se traducen aquí a códigos HTTP
@app.exception_handler(NoDisponible)
def no_disponible(_: Request, error: NoDisponible):
    return JSONResponse({"detail": str(error)}, status_code=503)


@app.exception_handler(DatoInvalido)
def dato_invalido(_: Request, error: DatoInvalido):
    return JSONResponse({"detail": str(error)}, status_code=422)
