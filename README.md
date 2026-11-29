# EcoResiduos IA

Aplicación web académica (Streamlit) con cinco módulos de inteligencia artificial aplicados a la gestión de residuos urbanos. Sus resultados son orientativos y no sustituyen la evaluación de un especialista.

| Módulo | Qué hace |
|---|---|
| Predicción | Estima la generación de residuos per cápita de un país a partir de variables socioeconómicas |
| Series temporales | Pronostica el tonelaje mensual de residuos de Nueva York |
| Imágenes | Clasifica una foto de residuo y sugiere el contenedor |
| Clustering | Agrupa países por perfil de residuos |
| Resumen | Resume textos de forma extractiva y, opcionalmente, abstractiva |

## Requisitos
- Python 3.13.6 (versión probada, en Windows). Otras versiones no se verificaron.
- Git y conexión a internet para instalar las dependencias (TensorFlow es pesado).
- No se necesita GPU: la aplicación solo usa modelos ya entrenados, incluidos en `models/`.

## Instalación y ejecución
```bash
git clone https://github.com/EdgarCTN/Proyecto_SoftwareInteligente.git
cd Proyecto_SoftwareInteligente
python -m venv venv
source venv/Scripts/activate      # Git Bash en Windows. En Linux o macOS: source venv/bin/activate
pip install -r requirements.txt
streamlit run app/main.py
```
La aplicación se abre en `http://localhost:8501`. Ejecuta siempre desde la raíz del proyecto.

Opcionales:
- Resumen abstractivo (descarga unos 2.33 GB la primera vez): `pip install -r requirements-abstractivo.txt`.
- Pruebas, notebooks y scripts de datos: `pip install -r requirements-dev.txt` y luego `python -m pytest -q`.

## Estructura
- `app/`: interfaz (`main.py`), módulos (`modules/`) y utilidades (`utils/`).
- `models/`: modelos entrenados y sus `*_meta.json`, única fuente de las métricas que muestra la aplicación.
- `data/processed/`: datos limpios y resultados de los experimentos. Los datos crudos y las imágenes no se incluyen.
- `notebooks/` y `src/`: entrenamiento, evaluación y preparación de datos.
- `tests/`: pruebas automáticas.
- `docs/`: manuales de instalación y de usuario, y diccionario de datos.

## Datos
Se usan datasets públicos: What a Waste (Banco Mundial), DSNY Monthly Tonnage (NYC Open Data), Garbage Classification V2 y TrashNet (imágenes), y XL-Sum y MLSUM en español (textos). Cada fuente tiene su propia licencia; el detalle está en `docs/diccionario_datos.md`.

## Autoría
Curso: Software Inteligente, Universidad Nacional Mayor de San Marcos, 2026-2.
Docente: Calderon Vilca, Hugo David.

Grupo 3:
- Barboza Rincón, Edgardo Juan Julián
- Calderon Zuñiga, Rodrigo Joaquin
- Chambi Flores, Monica
- Sandoval Falcon, David Brian
- Tejeda Navarro, Edgar Carlos
