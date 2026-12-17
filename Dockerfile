FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 COFFEEFLOW_ENV=production
WORKDIR /app

COPY requirements.txt requirements-serve.txt ./
RUN pip install --no-cache-dir -r requirements-serve.txt \
    && useradd --uid 10001 --create-home coffeeflow \
    && mkdir -p /app/instance \
    && chown coffeeflow:coffeeflow /app/instance

COPY coffeeflow/ ./coffeeflow/
COPY docs/openapi.json ./docs/openapi.json
COPY wsgi.py ./

USER coffeeflow
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=4s --start-period=15s --retries=3 \
  CMD ["python", "-c", "import os; from urllib.request import urlopen; urlopen('http://127.0.0.1:' + os.environ.get('PORT', '8080') + '/api/v1/health', timeout=3).close()"]
CMD ["python", "-m", "coffeeflow.deploy"]
