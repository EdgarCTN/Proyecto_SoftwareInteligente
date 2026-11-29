"""Perfila el arranque de la app para decidir qué optimizar.
Uso (desde la raíz):  python src/perfilar_arranque.py [--repeticiones 3] [--sin-keras]
Mide, siempre en procesos nuevos:
1) cuánto tarda en importarse cada librería pesada;
2) cuánto tarda cada pestaña en la primera y la segunda ejecución de la página (AppTest, sin navegador),
   qué librerías pesadas quedan cargadas y cuánta memoria usa el proceso (requiere psutil);
3) cuánto pesa y cuánto tarda en cargarse cada modelo guardado.
Guarda data/processed/m8_perfil.json (no se versiona). Los tiempos dependen del equipo y de la caché del disco."""
import argparse
import json
import platform
import re
import statistics
import subprocess
import sys
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # la consola de Windows usa cp1252

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import config  # noqa: E402

SALIDA = RAIZ / "data" / "processed" / "m8_perfil.json"
LIBRERIAS = ["streamlit", "pandas", "plotly.express", "sklearn", "statsmodels.api", "PIL.Image", "tensorflow"]
VIGILADAS = ["tensorflow", "keras", "torch", "transformers", "statsmodels", "sklearn", "scipy", "matplotlib", "plotly", "PIL"]

CODIGO_APP = r"""
import json, re, sys, time
t0 = time.perf_counter()
from streamlit.testing.v1 import AppTest
t1 = time.perf_counter()
at = AppTest.from_file(sys.argv[1], default_timeout=600).run()
t2 = time.perf_counter()

def por_modulo(at):
    salida = {}
    for m in at.sidebar.markdown:
        r = re.match(r"^(.+?): :\w+-badge\[[^\]]*\] ([0-9.]+) s$", m.value)
        if r:
            salida[r.group(1)] = float(r.group(2))
    return salida

primera = por_modulo(at)
at.run()
t3 = time.perf_counter()
segunda = por_modulo(at)
vigiladas = json.loads(sys.argv[2])
memoria = None
try:
    import psutil
    memoria = psutil.Process().memory_info().rss / 1e6
except Exception:
    pass
print("RESULTADO " + json.dumps({"importar_streamlit_s": t1 - t0, "primera_s": t2 - t1, "segunda_s": t3 - t2,
      "modulos_primera_s": primera, "modulos_segunda_s": segunda,
      "librerias_cargadas": [m for m in vigiladas if m in sys.modules], "memoria_mb": memoria,
      "excepciones": len(at.exception), "errores": len(at.error)}))
"""


def importar(libreria):
    """Segundos que tarda `import libreria` en un proceso nuevo (None si no se puede importar)."""
    codigo = f"import time; t = time.perf_counter(); import {libreria}; print(time.perf_counter() - t)"
    r = subprocess.run([sys.executable, "-c", codigo], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return float(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 and r.stdout.strip() else None


def ejecutar_app():
    r = subprocess.run([sys.executable, "-c", CODIGO_APP, str(RAIZ / "app" / "main.py"), json.dumps(VIGILADAS)],
                       cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace")
    for linea in r.stdout.splitlines():
        if linea.startswith("RESULTADO "):
            return json.loads(linea[len("RESULTADO "):])
    raise RuntimeError("No se obtuvo resultado.\n" + (r.stderr or r.stdout)[-1500:])


def cargar_modelos(con_keras):
    """Peso y tiempo de carga de cada archivo de models/ que la app abre. Se mide en un solo proceso: el primero paga el import."""
    import joblib
    filas = []
    for ruta in sorted(config.MODELS_DIR.glob("*")):
        if ruta.suffix not in (".pkl", ".joblib", ".keras"):
            continue
        fila = {"archivo": ruta.name, "mb": round(ruta.stat().st_size / 1e6, 2), "carga_s": None, "nota": ""}
        try:
            t = time.perf_counter()
            if ruta.suffix == ".keras":
                if not con_keras:
                    fila["nota"] = "omitido (--sin-keras)"
                    filas.append(fila)
                    continue
                import keras
                fila["import_keras_s"] = round(time.perf_counter() - t, 2)
                t = time.perf_counter()
                keras.models.load_model(ruta, compile=False)
            else:
                joblib.load(ruta)
            fila["carga_s"] = round(time.perf_counter() - t, 3)
        except Exception as e:  # noqa: BLE001  (falta una librería o el archivo no se lee)
            fila["nota"] = f"{type(e).__name__}: {e}"[:120]
        filas.append(fila)
    return filas


def mediana(valores):
    valores = [v for v in valores if v is not None]
    return round(statistics.median(valores), 2) if valores else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeticiones", type=int, default=3)
    ap.add_argument("--sin-keras", action="store_true", help="no carga el modelo de imágenes (omite TensorFlow)")
    a = ap.parse_args()
    res = {"equipo": {"so": platform.platform(), "python": platform.python_version()}, "repeticiones": a.repeticiones}

    print("1) Importar cada librería en un proceso nuevo (mediana, segundos)")
    res["importar_s"] = {}
    for lib in LIBRERIAS:
        res["importar_s"][lib] = mediana([importar(lib) for _ in range(a.repeticiones)])
        print(f"   {lib:18s} {res['importar_s'][lib]}", flush=True)

    print("2) Página completa: primera y segunda ejecución por pestaña (mediana, segundos)")
    corridas = []
    for i in range(1, a.repeticiones + 1):
        corridas.append(ejecutar_app())
        print(f"   corrida {i}: primera {corridas[-1]['primera_s']:.2f} s, segunda {corridas[-1]['segunda_s']:.2f} s, "
              f"excepciones {corridas[-1]['excepciones']}, errores {corridas[-1]['errores']}", flush=True)
    modulos = sorted({m for c in corridas for m in c["modulos_primera_s"]})
    res["pestanas_s"] = {m: {"primera": mediana([c["modulos_primera_s"].get(m) for c in corridas]),
                             "segunda": mediana([c["modulos_segunda_s"].get(m) for c in corridas])} for m in modulos}
    for m, v in res["pestanas_s"].items():
        print(f"   {m:20s} primera {v['primera']}  segunda {v['segunda']}")
    res["pagina_s"] = {"primera": mediana([c["primera_s"] for c in corridas]), "segunda": mediana([c["segunda_s"] for c in corridas])}
    res["librerias_cargadas"] = corridas[-1]["librerias_cargadas"]
    res["memoria_mb"] = mediana([c["memoria_mb"] for c in corridas])
    print("   librerías pesadas cargadas tras la página:", ", ".join(res["librerias_cargadas"]) or "ninguna")
    print("   memoria del proceso (MB):", res["memoria_mb"] if res["memoria_mb"] else "no medida (instala psutil)")

    print("3) Modelos guardados: peso y tiempo de carga")
    res["modelos"] = cargar_modelos(not a.sin_keras)
    for f in res["modelos"]:
        print(f"   {f['archivo']:30s} {f['mb']:7.2f} MB  carga {f['carga_s']}  {f.get('nota', '')}")

    SALIDA.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Guardado:", SALIDA.relative_to(RAIZ))
    print("Pega la salida completa de arriba en el chat.")


if __name__ == "__main__":
    main()
