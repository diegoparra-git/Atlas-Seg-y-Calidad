$ErrorActionPreference = "Continue"

$capturasDir = Join-Path $PSScriptRoot "capturas"
New-Item -ItemType Directory -Path $capturasDir -Force | Out-Null

Write-Host "`n[1/2] Ejecutando OWASP ZAP Baseline Scan (Frontend: http://atlas-web)..." -ForegroundColor Cyan
docker run --rm --network atlas-network `
  -v "${capturasDir}:/zap/wrk:rw" `
  -t ghcr.io/zaproxy/zaproxy:stable `
  zap-baseline.py -t http://atlas-web -r zap_frontend.html

Write-Host "`n[2/2] Ejecutando OWASP ZAP API Scan (Backend OpenAPI: http://atlas-api:4000/openapi.json)..." -ForegroundColor Cyan
docker run --rm --network atlas-network `
  -v "${capturasDir}:/zap/wrk:rw" `
  -t ghcr.io/zaproxy/zaproxy:stable `
  zap-api-scan.py -t http://atlas-api:4000/openapi.json -f openapi -r zap_api.html

Write-Host "`nListo. Reportes guardados en: $capturasDir" -ForegroundColor Green
