# EcoResiduos IA

Aplicación web con cinco módulos de inteligencia artificial sobre residuos urbanos. Tiene una API en FastAPI, una interfaz en Streamlit y una base de datos PostgreSQL, todo ejecutado con Docker Compose. Los resultados son orientativos y no sustituyen la evaluación de un especialista.

| Módulo | Qué hace |
|---|---|
| Predicción | Estima los residuos por habitante de un país a partir de variables socioeconómicas |
| Series temporales | Pronostica el tonelaje mensual de residuos de Nueva York |
| Imágenes | Clasifica la foto de un residuo y sugiere el contenedor |
| Clustering | Agrupa países según su perfil de residuos |
| Resumen | Resume textos de forma extractiva y, opcionalmente, abstractiva |

## Arquitectura

```
Navegador -> Streamlit (frontend) -> FastAPI (backend) -> PostgreSQL
                                          |
                                          +-> modelos entrenados (models/)
```

El frontend solo consume la API: no carga modelos ni accede a la base de datos. El backend separa las rutas (`api`), la validación (`schemas`), la lógica (`services`) y los datos (`db`).

Cada usuario crea una cuenta, inicia sesión con un token JWT y ve solo su historial. Las contraseñas se guardan como hash y no se almacenan las fotos ni los textos analizados.

## Ejecución

Solo se necesitan Git y Docker Desktop.

```bash
git clone https://github.com/EdgarCTN/Proyecto_SoftwareInteligente.git
cd Proyecto_SoftwareInteligente
docker compose up -d --build
```

La primera construcción tarda porque descarga TensorFlow.

- Aplicación: http://localhost:8501
- Documentación interactiva de la API: http://localhost:8000/docs

La configuración es opcional y está explicada en `.env.example`. Para detener todo: `docker compose down`.

## Pruebas

```bash
docker compose run --rm --build pruebas-backend
docker compose run --rm --build pruebas-frontend
```

Cada comando ejecuta Ruff y pytest. GitHub Actions repite las pruebas en cada push a `main` y comprueba que la aplicación arranque.

## Estructura

- `backend/`: API, migraciones de Alembic y pruebas.
- `frontend/`: pantallas, componentes, cliente de la API y pruebas.
- `models/`: modelos entrenados y sus métricas (`*_meta.json`).
- `data/processed/`: datos limpios y resultados de los experimentos.
- `notebooks/` y `src/`: preparación de datos, entrenamiento y evaluación.
- `docs/`: uso de Docker, diccionario de datos y manuales.
- `app/` y `tests/`: primera versión, solo en Streamlit. Se conserva como referencia.

## Limitaciones

- La predicción y el clustering son por país, y las series son de una sola ciudad.
- El resumen abstractivo es opcional (`ABSTRACTIVO=1`) y no se ha probado con Docker. Usa el modelo `csebuetnlp/mT5_multilingual_XLSum`, con licencia cc-by-nc-sa-4.0 según su ficha (uso no comercial).
- No hay límite de intentos de inicio de sesión ni despliegue en la nube.

## Datos

Datasets públicos: What a Waste (Banco Mundial), DSNY Monthly Tonnage (NYC Open Data), Garbage Classification V2 y TrashNet (imágenes), y XL-Sum y MLSUM en español (textos). Cada uno tiene su propia licencia; ver `docs/diccionario_datos.md`.

## Autor

Edgar Carlos Tejeda Navarro. Proyecto académico del curso Software Inteligente (UNMSM, 2026-2).
