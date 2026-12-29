FROM python:3.13-slim AS base
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["streamlit", "run", "main.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]

FROM base AS pruebas
RUN pip install --no-cache-dir -r requirements-dev.txt
CMD ["sh", "-c", "ruff check . && pytest -q -p no:cacheprovider"]
