"""Genera peticiones (y errores) para que Prometheus, Grafana y Kibana tengan datos."""
import time
import urllib.error
import urllib.request

BASE = "http://localhost:5000"
RUTAS = ["/", "/health", "/hello?name=Ben", "/error", "/noexiste"]

for _ in range(30):
    for ruta in RUTAS:
        try:
            urllib.request.urlopen(BASE + ruta, timeout=3)
        except urllib.error.HTTPError:
            pass  # 404/500 esperados
        except Exception as e:
            raise SystemExit(f"No se pudo conectar a {BASE}: {e}")
    time.sleep(1)
print("Listo: 150 peticiones enviadas")
