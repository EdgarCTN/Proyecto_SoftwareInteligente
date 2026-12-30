FROM python:3.13-slim AS base
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY requirements-extra.txt .
RUN pip install --no-cache-dir -r requirements-extra.txt
# Resumen abstractivo, opcional. torch se toma del índice de CPU para no descargar las librerías de GPU
ARG ABSTRACTIVO=0
COPY requirements-abstractivo.txt .
RUN if [ "$ABSTRACTIVO" = "1" ]; then \
    pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch==2.14.1 && \
    pip install --no-cache-dir -r requirements-abstractivo.txt; fi
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# Imagen aparte para que pytest y Ruff no queden en la de ejecución
FROM base AS pruebas
RUN pip install --no-cache-dir -r requirements-dev.txt
CMD ["sh", "-c", "ruff check . && pytest -q -p no:cacheprovider"]
