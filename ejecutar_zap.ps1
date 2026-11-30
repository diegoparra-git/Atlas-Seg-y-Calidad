$ErrorActionPreference = "Continue"

$reportesDir = Join-Path $PSScriptRoot "reportes_zap"
New-Item -ItemType Directory -Path $reportesDir -Force | Out-Null

Write-Host "`n[1/2] Ejecutando OWASP ZAP Baseline Scan (Frontend: http://atlas-web)..." -ForegroundColor Cyan
docker run --rm --network atlas-network `
  -v "${reportesDir}:/zap/wrk:rw" `
  -t ghcr.io/zaproxy/zaproxy:stable `
  zap-baseline.py -t http://atlas-web -r zap_frontend.html

Write-Host "`n[2/2] Ejecutando OWASP ZAP API Scan (Backend OpenAPI: http://atlas-api:4000/openapi.json)..." -ForegroundColor Cyan
docker run --rm --network atlas-network `
  -v "${reportesDir}:/zap/wrk:rw" `
  -t ghcr.io/zaproxy/zaproxy:stable `
  zap-api-scan.py -t http://atlas-api:4000/openapi.json -f openapi -r zap_api.html

Write-Host "`nListo. Reportes guardados en: $reportesDir" -ForegroundColor Green
if (Test-Path "$reportesDir\zap_frontend.html") { Start-Process "$reportesDir\zap_frontend.html" }
if (Test-Path "$reportesDir\zap_api.html") { Start-Process "$reportesDir\zap_api.html" }
