"""Resumen de texto, igual que en app/modules/resumen.py. No entrena ni guarda los textos."""
import importlib.util
import json
import time
from functools import lru_cache

from app.core import texto as tx
from app.core.config import ajustes
from app.core.contenedores import AVISO_USO
from app.core.ejemplo import TEXTO_EJEMPLO
from app.services.prediccion import DatoInvalido, NoDisponible

MODELO_ID = "csebuetnlp/mT5_multilingual_XLSum"
REVISION = "2437a524effdbadc327ced84595508f1e32025b3"
MAX_ENTRADA_TOKENS, MAX_SALIDA_TOKENS, NUM_BEAMS, NO_REPETIR_NGRAM = 512, 84, 4, 2
MIN_PALABRAS = 20
MAX_CARACTERES = 300_000
LIMITE_ORACIONES_TEXTRANK = 300
PALABRAS_BLOQUE_EXTRACTIVO, PALABRAS_BLOQUE_ABSTRACTIVO = 450, 300
MAX_BLOQUES_ABSTRACTIVO = 10


def faltan_librerias() -> list[str]:
    return [n for n in ("torch", "transformers", "sentencepiece") if importlib.util.find_spec(n) is None]


def meta() -> dict:
    ruta = ajustes.models_dir / "resumen_meta.json"
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.is_file() else {}


def informacion() -> dict:
    return {"meta": meta(), "faltan": faltan_librerias(), "ejemplo": TEXTO_EJEMPLO, "aviso": AVISO_USO}


def extractivo(texto: str, n: int) -> tuple[str, bool]:
    """TextRank con n oraciones; en textos muy largos primero reduce por bloques."""
    actual, reducido = texto, False
    while len(tx.dividir_oraciones(actual)) > LIMITE_ORACIONES_TEXTRANK:
        bloques = tx.dividir_en_bloques(actual, PALABRAS_BLOQUE_EXTRACTIVO)
        nuevo = " ".join(tx.textrank(b, 1) for b in bloques)
        if len(nuevo) >= len(actual):
            break
        actual, reducido = nuevo, True
    return tx.textrank(actual, n), reducido


@lru_cache
def _abstractivo():
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    hub = meta().get("abstractivo", {}).get("modelo_hub", {})
    modelo_id, revision = hub.get("id") or MODELO_ID, hub.get("sha") or REVISION
    try:
        tok = AutoTokenizer.from_pretrained(modelo_id, revision=revision)
        modelo = AutoModelForSeq2SeqLM.from_pretrained(modelo_id, revision=revision).eval()
    except Exception as error:  # sin internet, sin memoria, etc.
        raise NoDisponible("No se pudo cargar el modelo abstractivo. Revisa los registros del backend "
                           "o usa el método extractivo.") from error
    return tok, modelo


def abstractivo(texto: str) -> tuple[str, list[str]]:
    import torch

    tok, modelo = _abstractivo()
    todos = tx.dividir_en_bloques(texto, PALABRAS_BLOQUE_ABSTRACTIVO)
    bloques = todos[:MAX_BLOQUES_ABSTRACTIVO]

    def generar(bloque: str) -> str:
        entrada = tok([tx.normalizar_espacios(bloque)], return_tensors="pt", truncation=True,
                      max_length=MAX_ENTRADA_TOKENS)
        with torch.no_grad():
            ids = modelo.generate(**entrada, max_new_tokens=MAX_SALIDA_TOKENS, num_beams=NUM_BEAMS,
                                  no_repeat_ngram_size=NO_REPETIR_NGRAM)
        return tok.batch_decode(ids, skip_special_tokens=True)[0].strip()

    avisos = []
    if len(todos) > len(bloques):
        avisos.append(f"El texto es largo: solo se resumieron los primeros {len(bloques)} bloques.")
    truncados = sum(len(tok(b)["input_ids"]) > MAX_ENTRADA_TOKENS for b in bloques)
    if truncados:
        avisos.append(f"{truncados} bloque(s) superan el máximo del modelo y se recortaron.")
    if len(bloques) > 1:
        avisos.append("Texto largo: se resumió por bloques; este procedimiento no se evaluó con ROUGE.")
    final, _ = tx.resumen_jerarquico(" ".join(bloques), generar, palabras=PALABRAS_BLOQUE_ABSTRACTIVO)
    return final, avisos


def resumir(texto: str, metodo: str, oraciones: int) -> dict:
    palabras = tx.contar_palabras(texto)
    if palabras < MIN_PALABRAS:
        raise DatoInvalido(f"El texto es muy corto ({palabras} palabras). Usa al menos {MIN_PALABRAS}.")
    if len(texto) > MAX_CARACTERES:
        raise DatoInvalido(f"El texto supera el límite de {MAX_CARACTERES:,} caracteres.")
    raros = None
    if metodo == "abstractivo":
        if faltan_librerias():
            raise DatoInvalido("El método abstractivo no está instalado en este servidor.")
        _abstractivo()  # la carga no cuenta en el tiempo de resumen
        inicio = time.perf_counter()
        resumen, avisos = abstractivo(texto)
        raros = tx.datos_no_respaldados(resumen, texto)
    else:
        inicio = time.perf_counter()
        resumen, reducido = extractivo(texto, oraciones)
        avisos = ["Texto muy largo: primero se tomó una oración por bloque."] if reducido else []
    return {"resumen": resumen, "palabras_original": palabras,
            "palabras_resumen": tx.contar_palabras(resumen), "segundos": time.perf_counter() - inicio,
            "avisos": avisos, "datos_no_respaldados": raros}
