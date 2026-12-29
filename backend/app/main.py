"""Punto de entrada de la API."""
from fastapi import FastAPI

from app.api import sistema

app = FastAPI(title="EcoResiduos IA", version="0.1.0")
app.include_router(sistema.router)
