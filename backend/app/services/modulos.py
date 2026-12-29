"""Catálogo de módulos y revisión de sus archivos (solo mira que existan)."""
from pathlib import Path

from app.schemas.sistema import Modulo

# id, título, descripción, archivos de models/, archivos de data/processed/
CATALOGO = [
    ("prediccion", "Predicción",
     "Estima los residuos por persona y día de un país según su PIB, población y región.",
     ["prediccion_mejor.pkl", "prediccion_meta.json"], ["paises_residuos.csv"]),
    ("imagenes", "Imágenes",
     "Reconoce el tipo de residuo en una foto y sugiere a qué contenedor va.",
     ["clasificador_imagenes.keras", "clases_imagenes.json", "imagenes_meta.json"], []),
    ("series", "Series temporales",
     "Pronostica las toneladas mensuales de residuos de la ciudad de Nueva York.",
     ["serie_meta.json", "serie_S1.joblib", "serie_S2.joblib", "serie_S3.joblib"],
     ["serie_ciudad_mensual.csv"]),
    ("clustering", "Clustering",
     "Agrupa países según cuántos residuos generan y de qué tipo.",
     ["clustering_mejor.pkl", "clustering_meta.json"], ["clustering_paises.csv"]),
    ("resumen", "Resumen",
     "Resume textos largos sobre gestión de residuos.",
     ["resumen_meta.json"], []),
]


def listar_modulos(models_dir: Path, data_dir: Path) -> list[Modulo]:
    modulos = []
    for id_, titulo, descripcion, modelos, datos in CATALOGO:
        faltan = [f"models/{n}" for n in modelos if not (models_dir / n).is_file()]
        faltan += [f"data/processed/{n}" for n in datos if not (data_dir / n).is_file()]
        modulos.append(Modulo(id=id_, titulo=titulo, descripcion=descripcion,
                              disponible=not faltan, faltan=faltan))
    return modulos
