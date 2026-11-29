"""Prueba, sin modificar models/, cuánto se puede comprimir un modelo de series con joblib sin cambiar su resultado.
Uso (desde la raíz):  python src/probar_compresion.py [--archivo serie_S2.joblib] [--conservar]
Para cada método de compresión informa el tamaño, el tiempo de carga y si el pronóstico es idéntico al del archivo original.
Las copias se escriben en una carpeta temporal que se borra al terminar (--conservar la deja)."""
import argparse
import shutil
import statistics
import sys
import tempfile
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # la consola de Windows usa cp1252

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import joblib  # noqa: E402
import pandas as pd  # noqa: E402

import config  # noqa: E402
from app.modules.series_tiempo import pronosticar  # noqa: E402

METODOS = [("zlib", 3), ("zlib", 9), ("lzma", 6)]


def cargar(ruta, veces=3):
    """Mediana del tiempo de carga y el objeto cargado."""
    tiempos = []
    for _ in range(veces):
        t = time.perf_counter()
        objeto = joblib.load(ruta)
        tiempos.append(time.perf_counter() - t)
    return statistics.median(tiempos), objeto


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archivo", default="serie_S2.joblib", help="archivo de models/ (modelos de series)")
    ap.add_argument("--conservar", action="store_true", help="no borra las copias comprimidas")
    a = ap.parse_args()
    original = config.MODELS_DIR / a.archivo
    if not original.exists():
        sys.exit(f"No existe {original}")
    t_original, art = cargar(original)
    base = pronosticar(art)
    mb0 = original.stat().st_size / 1e6
    print(f"Original {a.archivo}: {mb0:.2f} MB, carga {t_original:.3f} s, tipo de modelo {art['tipo']}")
    carpeta = Path(tempfile.mkdtemp(prefix="compresion_"))
    try:
        for metodo, nivel in METODOS:
            destino = carpeta / f"{original.stem}_{metodo}{nivel}.joblib"
            t = time.perf_counter()
            joblib.dump(art, destino, compress=(metodo, nivel))
            t_guardar = time.perf_counter() - t
            t_carga, art2 = cargar(destino)
            try:
                pd.testing.assert_frame_equal(base, pronosticar(art2), check_exact=True)
                resultado = "idéntico"
            except AssertionError:
                resultado = "DIFERENTE"
            mb = destino.stat().st_size / 1e6
            print(f"{metodo} nivel {nivel}: {mb:.2f} MB ({mb / mb0:.0%} del original), guardar {t_guardar:.1f} s, "
                  f"carga {t_carga:.3f} s, pronóstico {resultado}")
    finally:
        if a.conservar:
            print("Copias conservadas en", carpeta)
        else:
            shutil.rmtree(carpeta, ignore_errors=True)
    print("models/ no se modificó. Pega la salida completa de arriba en el chat.")


if __name__ == "__main__":
    main()
