"""
@file app.py
@brief Servicio Flask de ejemplo para la práctica DevSecOps (OCY1102, EA 3).

Expone métricas para Prometheus en /metrics y escribe logs en JSON
que Logstash envía a Elasticsearch para verlos en Kibana.
"""
import json
import logging
import os
import time
from datetime import datetime, timezone

from flask import Flask, request
from markupsafe import escape
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = Flask(__name__)

## Contador de peticiones HTTP (se expone como http_requests_total).
REQUESTS = Counter(
    "http_requests_total", "Total de peticiones HTTP", ["method", "endpoint", "status"]
)
## Histograma con la duración de cada petición.
LATENCY = Histogram(
    "http_request_duration_seconds", "Duración de las peticiones HTTP", ["endpoint"]
)

LOG_FILE = os.getenv("LOG_FILE", "logs/app.log")


class JsonFormatter(logging.Formatter):
    """@brief Formatea cada log como una línea JSON (campo level: INFO, ERROR...)."""

    def format(self, record):
        return json.dumps(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "level": record.levelname,
                "service": "appsegura",
                "message": record.getMessage(),
            }
        )


def build_logger():
    """@brief Crea el logger: consola siempre, archivo si es posible."""
    log = logging.getLogger("appsegura")
    if log.handlers:
        return log
    log.setLevel(logging.INFO)
    handlers = [logging.StreamHandler()]
    try:
        os.makedirs(os.path.dirname(LOG_FILE) or ".", exist_ok=True)
        handlers.append(logging.FileHandler(LOG_FILE))
    except OSError:
        pass  # sin permisos de escritura: solo consola
    for h in handlers:
        h.setFormatter(JsonFormatter())
        log.addHandler(h)
    return log


logger = build_logger()


@app.before_request
def start_timer():
    """@brief Guarda el instante de inicio de la petición."""
    request._start = time.perf_counter()


@app.after_request
def record_metrics(response):
    """@brief Registra métricas y log de cada petición (excepto /metrics)."""
    if request.path != "/metrics":
        endpoint = request.url_rule.rule if request.url_rule else "no_encontrada"
        REQUESTS.labels(request.method, endpoint, response.status_code).inc()
        LATENCY.labels(endpoint).observe(time.perf_counter() - request._start)
        logger.info("%s %s -> %s", request.method, request.path, response.status_code)
    return response


@app.route("/")
def index():
    """@brief Página principal."""
    return "appsegura funcionando"


@app.route("/health")
def health():
    """@brief Estado del servicio."""
    return {"status": "ok"}


@app.route("/hello")
def hello():
    """@brief Saludo con la entrada del usuario ESCAPADA (evita XSS reflejado)."""
    name = request.args.get("name", "mundo")
    return f"Hola {escape(name)}"


@app.route("/error")
def error():
    """@brief Genera un error 500 y un log ERROR para practicar el filtro en Kibana."""
    logger.error("Error simulado en /error")
    return {"status": "error"}, 500


@app.route("/metrics")
def metrics():
    """@brief Métricas en formato Prometheus."""
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
