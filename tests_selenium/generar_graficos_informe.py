"""
Renderiza en alta resolución y sin recortes:
1) capturas/GRAFICO_5_1_eficiencia_y_regresion.png (Sección 5: Manual vs Automatizado + Eva 3 vs EFT)
2) capturas/DIAGRAMA_3_7_pipeline_devsecops.png (Sección 3.7: Pipeline CI/CD DevSecOps con mapeo normativo)
"""
import time
from conftest import CAPTURAS_DIR, crear_driver_navegador

HTML_GRAFICO_5_1 = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<style>
  body { margin: 0; padding: 28px; background: #ffffff; font-family: 'Segoe UI', Arial, sans-serif; color: #1e293b; width: 1240px; box-sizing: border-box; }
  h2 { margin: 0 0 6px 0; font-size: 20px; color: #0f172a; }
  .sub { font-size: 13px; color: #64748b; margin-bottom: 22px; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
  .card { border: 1px solid #e2e8f0; border-radius: 12px; padding: 22px; background: #f8fafc; }
  .card h3 { margin: 0 0 16px 0; font-size: 16px; color: #1B7576; }
  .bar-group { margin-bottom: 16px; }
  .bar-label { display: flex; justify-content: space-between; font-size: 13px; font-weight: 600; margin-bottom: 6px; }
  .track { background: #e2e8f0; border-radius: 8px; height: 28px; overflow: hidden; position: relative; }
  .fill { height: 100%; border-radius: 8px; display: flex; align-items: center; padding-left: 10px; color: #fff; font-size: 12px; font-weight: 700; }
  .kpi-box { display: flex; gap: 12px; margin-top: 18px; }
  .kpi { flex: 1; background: #fff; border: 1px solid #cbd5e1; border-radius: 8px; padding: 10px 12px; text-align: center; }
  .kpi .val { font-size: 22px; font-weight: 800; color: #1B7576; }
  .kpi .lbl { font-size: 11px; color: #475569; margin-top: 2px; }
</style>
</head>
<body>
  <h2>Comparativa de Eficiencia y Evolución de Calidad — Sistema Atlas (Eva 3 vs. EFT v2.0)</h2>
  <div class="sub">Resultados reales obtenidos sobre Atlas-ET (Frontend :3351 | Backend :4451 | 23 casos automatizados con Selenium + Requests + SCA + Librería OWASP ZAP)</div>
  <div class="grid">
    <div class="card">
      <h3>1. Eficiencia de Ejecución: Manual vs. Automatizada (23 Casos)</h3>
      <div class="bar-group">
        <div class="bar-label"><span>Ejecución Manual Estimada (3 min/caso)</span><span>4.140 s (69,0 min)</span></div>
        <div class="track"><div class="fill" style="width: 100%; background: #64748b;">69,0 min (100%)</div></div>
      </div>
      <div class="bar-group">
        <div class="bar-label"><span>Suite Automatizada EFT (Selenium + ZAP + SCA)</span><span>102,44 s (1,71 min)</span></div>
        <div class="track"><div class="fill" style="width: 8%; min-width: 95px; background: #1B7576;">1,71 min</div></div>
      </div>
      <div class="kpi-box">
        <div class="kpi"><div class="val">97,5%</div><div class="lbl">Reducción de Tiempo</div></div>
        <div class="kpi"><div class="val">4,45 s</div><div class="lbl">Promedio por Caso</div></div>
        <div class="kpi"><div class="val">10,4 ms</div><div class="lbl">Latencia Media API CRUD</div></div>
      </div>
    </div>

    <div class="card">
      <h3>2. Evolución de Suite de Regresión (14 Casos Base) y Suite Total (23 Casos)</h3>
      <div class="bar-group">
        <div class="bar-label"><span>Eva 3 (deprecado — 14 casos)</span><span>4 Aprobados (28,6%) / 10 Fallidos</span></div>
        <div class="track" style="display:flex;">
          <div class="fill" style="width: 28.6%; background: #16a34a;">4 PASÓ</div>
          <div class="fill" style="width: 71.4%; background: #dc2626;">10 FALLÓ</div>
        </div>
      </div>
      <div class="bar-group">
        <div class="bar-label"><span>EFT Regresión Directa (mismos 14 casos en v2.0)</span><span>8 Aprobados (57,1%) / 6 Fallidos</span></div>
        <div class="track" style="display:flex;">
          <div class="fill" style="width: 57.1%; background: #16a34a;">8 PASÓ (+100%)</div>
          <div class="fill" style="width: 42.9%; background: #dc2626;">6 FALLÓ</div>
        </div>
      </div>
      <div class="bar-group">
        <div class="bar-label"><span>EFT Suite Completa Ampliada (23 casos incl. Nuevos + SCA + ZAP)</span><span>10 Aprobados (43,5%) / 13 Fallidos</span></div>
        <div class="track" style="display:flex;">
          <div class="fill" style="width: 43.5%; background: #16a34a;">10 PASÓ</div>
          <div class="fill" style="width: 56.5%; background: #dc2626;">13 CON HALLAZGOS</div>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""

HTML_DIAGRAMA_3_7 = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<style>
  body { margin: 0; padding: 28px; background: #ffffff; font-family: 'Segoe UI', Arial, sans-serif; color: #0f172a; width: 1320px; box-sizing: border-box; }
  h2 { margin: 0 0 6px 0; font-size: 20px; }
  .sub { font-size: 13px; color: #475569; margin-bottom: 20px; }
  .pipeline { display: flex; align-items: stretch; justify-content: space-between; gap: 12px; }
  .stage { flex: 1; border: 2px solid #1B7576; border-radius: 10px; background: #f8fafc; padding: 14px; display: flex; flex-direction: column; }
  .stage-num { font-size: 11px; font-weight: 800; color: #1B7576; text-transform: uppercase; letter-spacing: 0.5px; }
  .stage-title { font-size: 15px; font-weight: 700; margin: 4px 0 8px 0; color: #0f172a; }
  .tools { font-size: 12px; color: #334155; flex: 1; line-height: 1.45; }
  .tools b { color: #0f172a; }
  .norma { margin-top: 10px; padding-top: 8px; border-top: 1px dashed #cbd5e1; font-size: 11px; font-weight: 600; color: #0369a1; }
  .arrow { display: flex; align-items: center; font-size: 22px; font-weight: bold; color: #1B7576; }
  .gate { margin-top: 18px; background: #fef2f2; border: 1px solid #fecaca; border-radius: 8px; padding: 12px 16px; font-size: 12.5px; color: #991b1b; display: flex; justify-content: space-between; align-items: center; }
</style>
</head>
<body>
  <h2>Arquitectura de Integración Continua de Controles de Calidad y Seguridad (Pipeline DevSecOps — Atlas v2.0)</h2>
  <div class="sub">Verificación automatizada de cumplimiento técnico, normativo y legal a lo largo del ciclo SDLC (cubre IL 3.2 / IE9)</div>
  <div class="pipeline">
    <div class="stage">
      <div class="stage-num">Etapa 1 · Pre-Commit & Código</div>
      <div class="stage-title">SAST & Linting</div>
      <div class="tools">
        • <b>ESLint 9 / SonarQube</b><br>
        • Esquemas <b>Yup + Formik</b><br>
        • Detección de secretos y credenciales en texto plano
      </div>
      <div class="norma">OWASP A03/A04 · ISO 25010 (Mantenibilidad)</div>
    </div>
    <div class="arrow">➔</div>
    <div class="stage">
      <div class="stage-num">Etapa 2 · Dependencias</div>
      <div class="stage-title">SCA (Supply Chain)</div>
      <div class="tools">
        • <b>npm audit --json</b> (SCA-01)<br>
        • Auditoría de CVEs en Express, Multer, Axios, Vite<br>
        • Bloqueo si CVSS ≥ 7.0
      </div>
      <div class="norma">OWASP A06 · ISO 27001 A.8.8 (Gestión Vuln.)</div>
    </div>
    <div class="arrow">➔</div>
    <div class="stage">
      <div class="stage-num">Etapa 3 · Entorno Efímero</div>
      <div class="stage-title">Build & Contenedores</div>
      <div class="tools">
        • <b>Docker Compose</b> (atlas-et)<br>
        • Red aislada <b>atlas-network</b><br>
        • Seed SQL controlado (:3351 / :4451 / :15433)
      </div>
      <div class="norma">ISO 25010 (Compatibilidad e Instalación)</div>
    </div>
    <div class="arrow">➔</div>
    <div class="stage">
      <div class="stage-num">Etapa 4 · Pruebas E2E & API</div>
      <div class="stage-title">Funcional, Rend. & RBAC</div>
      <div class="tools">
        • <b>Pytest + Selenium 4 + Requests</b><br>
        • CP-01..09, REND-01..02 (&lt;300ms)<br>
        • USAB-01, COMP-01, SEG-01..09
      </div>
      <div class="norma">Ley 19.628 / 21.719 · Ley 21.459 · OWASP A01/A07</div>
    </div>
    <div class="arrow">➔</div>
    <div class="stage">
      <div class="stage-num">Etapa 5 · Seguridad Dinámica</div>
      <div class="stage-title">DAST Automatizado</div>
      <div class="tools">
        • <b>OWASP ZAP Daemon + Librería zaproxy (ZAPv2)</b><br>
        • Spider Web + OpenAPI v2.0 Scan<br>
        • Auditoría CSP, CORS, Headers
      </div>
      <div class="norma">OWASP A05 · ISO 27001 A.8.25 / A.8.28</div>
    </div>
  </div>
  <div class="gate">
    <div><b>Quality & Security Gate (Criterio de Paso a Producción):</b> 0 vulnerabilidades Críticas/Altas (SAST/SCA/DAST/RBAC), 100% casos funcionales aprobados y latencia CRUD &lt; 300 ms.</div>
    <div><b>Estado Actual Atlas v2.0: BLOQUEADO (13 hallazgos activos)</b></div>
  </div>
</body>
</html>
"""


def main():
    drv = crear_driver_navegador("chrome")
    tmp = CAPTURAS_DIR / "_tmp_chart.html"
    try:
        tmp.write_text(HTML_GRAFICO_5_1, encoding="utf-8")
        drv.set_window_size(1260, 560)
        drv.get(tmp.as_uri())
        time.sleep(0.4)
        h1 = drv.execute_script("return document.body.scrollHeight + 20;")
        drv.set_window_size(1260, int(h1))
        time.sleep(0.3)
        drv.save_screenshot(str(CAPTURAS_DIR / "GRAFICO_5_1_eficiencia_y_regresion.png"))

        tmp.write_text(HTML_DIAGRAMA_3_7, encoding="utf-8")
        drv.set_window_size(1340, 520)
        drv.get(tmp.as_uri())
        time.sleep(0.4)
        h2 = drv.execute_script("return document.body.scrollHeight + 20;")
        drv.set_window_size(1340, int(h2))
        time.sleep(0.3)
        drv.save_screenshot(str(CAPTURAS_DIR / "DIAGRAMA_3_7_pipeline_devsecops.png"))
    finally:
        drv.quit()
        tmp.unlink(missing_ok=True)
    print("Gráficos generados exitosamente en /capturas.")


if __name__ == "__main__":
    main()
