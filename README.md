# appsegura — ambiente de práctica OCY1102 (EA 3)

Proyecto base para ensayar la Formativa 3 y la prueba que venga parecida.
Los comandos asumen PowerShell dentro de esta carpeta.

## 0. Antes de partir
    .\scripts\preparar.ps1          # revisa herramientas/puertos y baja las imágenes

## 1. Jenkins en Docker
    docker run -d -p 8080:8080 -p 50000:50000 --name jenkins -v jenkins_home:/var/jenkins_home jenkins/jenkins:lts
    docker ps
    docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
    # http://localhost:8080

## 2. Git
    git init
    git add .
    git commit -m "primer commit"
    git branch -M main
    git remote add origin <URL>
    git push -u origin main
(GitHub pide token personal o login por navegador, no contraseña.)

## 3. Pipeline en Jenkins
New Item -> Pipeline -> "Pipeline script from SCM" -> Git -> URL -> rama main -> Script Path: Jenkinsfile -> Build Now.
El Jenkinsfile ya trae Build, Test, Analyze, Dependency Management y Deploy.

## 4. pipenv
    pipenv install -r requirements.txt
    pipenv update
    pipenv graph
Genera Pipfile y Pipfile.lock.

## 5. Contenedor de la app
    docker build -t appsegura .
    docker run -p 5000:5000 -v "${PWD}/logs:/app/logs" appsegura
    # http://localhost:5000  y  http://localhost:5000/metrics
(El volumen `logs` es lo que luego lee Logstash.)

## 6. Doxygen
    doxygen Doxyfile                # abre docs/html/index.html
(Si te piden partir de cero: `doxygen -g` y edita PROJECT_NAME, INPUT, OUTPUT_DIRECTORY.)

## 7-8. Prometheus y Grafana
    docker compose up -d
    # Prometheus: http://localhost:9090/targets  -> consultas: up , http_requests_total
    # Grafana:    http://localhost:3000 (admin/admin)
    # Data source -> Prometheus -> URL http://prometheus:9090 -> Save & Test
    # Paneles: up   y   rate(http_requests_total[5m])
    python scripts\generar_trafico.py   # genera datos (app corriendo)

## 9. Kibana
    docker compose -f docker-compose-elk.yml up -d      # tarda 1-2 min; necesita ~4 GB de RAM para Docker
    # http://localhost:5601 -> Stack Management -> Data Views -> logstash-* (time field @timestamp)
    # Discover -> filtro:  level: "ERROR"   (visita /error para generarlos)

## Apagar todo
    docker compose down
    docker compose -f docker-compose-elk.yml down
    docker stop jenkins

## Problemas típicos
- Target DOWN en Prometheus: la app no está corriendo en :5000, o falta `host.docker.internal`.
- Kibana sin datos: amplía el rango de tiempo (Last 1 hour) y revisa que existan logs/app.log.
- Elasticsearch se reinicia: poco RAM en Docker Desktop (Settings -> Resources).
- `docker` dentro de Jenkins no existe: usa `echo` en las etapas (como el Jenkinsfile incluido).
