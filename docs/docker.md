# Cómo ejecutar con Docker

Solo se necesita Docker Desktop. Todos los comandos van desde la raíz del proyecto.

```bash
docker compose up -d --build                  # levanta todo
docker compose run --rm --build pruebas-backend
docker compose run --rm --build pruebas-frontend
docker compose logs -f backend                # ver registros
docker compose down                           # detener (conserva la base de datos)
```

Frontend: http://localhost:8501. Documentación de la API: http://localhost:8000/docs.

`models/` y `data/processed/` se montan en el backend en modo lectura.
El archivo `.env` es opcional, ver `.env.example`. La contraseña se fija la primera vez
que se crea la base; para cambiarla después hay que borrar el volumen con
`docker compose down -v`, lo que elimina sus datos.

La carpeta `app/` es la versión anterior y se conserva mientras se migran sus módulos.

## Resumen abstractivo (opcional)

Pon `ABSTRACTIVO=1` en el archivo `.env` y ejecuta `docker compose up -d --build`.
Instala torch para CPU y transformers. El modelo (unos 2.3 GB) se descarga la primera vez
que se usa y queda en el volumen `modelos_hf`. `docker compose down -v` también lo borra.

## Historial y base de pruebas

Cada análisis se guarda en la tabla `analisis`. No se guardan las fotos ni los textos.
Las pruebas del backend crean y usan la base `<POSTGRES_DB>_pruebas`.

## Cuentas

La primera vez hay que crear una cuenta en la pantalla de acceso. El token dura 8 horas y
al recargar la página se vuelve a pedir. Ver `JWT_SECRETO` en `.env.example`.

## GitHub Actions

`.github/workflows/ci.yml` corre las pruebas y comprueba que la aplicación arranque en cada
push a `main`. Necesita que `models/` y `data/processed/` estén en el repositorio.
