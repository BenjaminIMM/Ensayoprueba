# Verifica herramientas, puertos y descarga las imágenes de Docker.
# Uso (PowerShell, desde la carpeta appsegura):  .\scripts\preparar.ps1
$herramientas = @(
  @{n="Docker";   c="docker --version"},
  @{n="Git";      c="git --version"},
  @{n="Python";   c="python --version"},
  @{n="pipenv";   c="pipenv --version"},
  @{n="Doxygen";  c="doxygen --version"}
)
Write-Host "`n== Herramientas ==" -ForegroundColor Cyan
foreach ($t in $herramientas) {
  try { $o = Invoke-Expression $t.c 2>&1 | Select-Object -First 1
        Write-Host "[OK]    $($t.n): $o" -ForegroundColor Green }
  catch { Write-Host "[FALTA] $($t.n)" -ForegroundColor Red }
}

Write-Host "`n== Docker en ejecución ==" -ForegroundColor Cyan
docker info *> $null
if ($LASTEXITCODE -eq 0) { Write-Host "[OK]    Docker responde" -ForegroundColor Green }
else { Write-Host "[FALTA] Abre Docker Desktop y espera a que diga 'running'" -ForegroundColor Red }

Write-Host "`n== Git (identidad) ==" -ForegroundColor Cyan
$u = git config --global user.name; $e = git config --global user.email
if ($u -and $e) { Write-Host "[OK]    $u <$e>" -ForegroundColor Green }
else { Write-Host "[FALTA] git config --global user.name / user.email" -ForegroundColor Red }

Write-Host "`n== Puertos libres ==" -ForegroundColor Cyan
foreach ($p in 8080,5000,9090,3000,5601,9200) {
  $uso = Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue
  if ($uso) { Write-Host "[OCUPADO] $p" -ForegroundColor Yellow }
  else { Write-Host "[OK]      $p" -ForegroundColor Green }
}

Write-Host "`n== Descargando imágenes (tarda la primera vez) ==" -ForegroundColor Cyan
$imgs = "jenkins/jenkins:lts","prom/prometheus","grafana/grafana","python:3.11-slim",
        "docker.elastic.co/elasticsearch/elasticsearch:8.13.4",
        "docker.elastic.co/logstash/logstash:8.13.4",
        "docker.elastic.co/kibana/kibana:8.13.4"
foreach ($i in $imgs) { Write-Host "-> $i"; docker pull $i }
Write-Host "`nListo." -ForegroundColor Green
