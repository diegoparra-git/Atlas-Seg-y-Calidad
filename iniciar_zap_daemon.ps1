# Script de apoyo para levantar OWASP ZAP en modo Daemon (API sin interfaz gráfica)
# conectado a la red Docker `atlas-network` para ser controlado desde Python vía librería `zaproxy`.

$ErrorActionPreference = "Continue"

Write-Host "Iniciando contenedor daemon OWASP ZAP en puerto 8090 (red: atlas-network)..." -ForegroundColor Cyan
docker rm -f atlas-zap-daemon 2>&1 | Out-Null

docker run -d `
  --name atlas-zap-daemon `
  --network atlas-network `
  -p 8090:8090 `
  ghcr.io/zaproxy/zaproxy:stable `
  zap.sh -daemon -host 0.0.0.0 -port 8090 `
  -config api.disablekey=true `
  -config api.addrs.addr.name=.* `
  -config api.addrs.addr.regex=true

Write-Host "Esperando a que la API de OWASP ZAP esté lista en http://localhost:8090 ..." -ForegroundColor Yellow
for ($i = 1; $i -le 40; $i++) {
    try {
        $resp = Invoke-RestMethod -Uri "http://localhost:8090/JSON/core/view/version/" -TimeoutSec 2 -ErrorAction Stop
        if ($resp.version) {
            Write-Host "OWASP ZAP Daemon listo (versión $($resp.version))." -ForegroundColor Green
            exit 0
        }
    } catch {
        Start-Sleep -Seconds 2
    }
}

Write-Warning "El daemon de ZAP sigue iniciando. Verifica con: docker logs atlas-zap-daemon"
