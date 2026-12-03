#!/usr/bin/env bash
# Linux/Mac: verifica herramientas, puertos y descarga imágenes.
for c in "docker --version" "git --version" "python3 --version" "pipenv --version" "doxygen --version"; do
  if out=$($c 2>&1 | head -1); then echo "[OK]    $out"; else echo "[FALTA] $c"; fi
done
docker info >/dev/null 2>&1 && echo "[OK]    Docker responde" || echo "[FALTA] Docker no está corriendo"
for p in 8080 5000 9090 3000 5601 9200; do
  (ss -ltn 2>/dev/null | grep -q ":$p ") && echo "[OCUPADO] $p" || echo "[OK]      $p"
done
for i in jenkins/jenkins:lts prom/prometheus grafana/grafana python:3.11-slim \
  docker.elastic.co/elasticsearch/elasticsearch:8.13.4 \
  docker.elastic.co/logstash/logstash:8.13.4 docker.elastic.co/kibana/kibana:8.13.4; do
  echo "-> $i"; docker pull "$i"
done
# Solo Linux: Elasticsearch necesita esto
echo "Si Elasticsearch no arranca: sudo sysctl -w vm.max_map_count=262144"
