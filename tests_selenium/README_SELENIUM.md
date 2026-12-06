# Suite de Pruebas Automatizadas (Selenium + Librería OWASP ZAP) — Sistema Atlas EFT (ISY1102)

Esta carpeta contiene la suite de pruebas automatizadas con **Selenium WebDriver + Pytest + Librería OWASP ZAP (`zaproxy`)** para evaluar la nueva iteración del Sistema de Gestión Atlas (`CodigoFuenteETA`) en la Evaluación Final Transversal (EFT).

## 1. Requisitos previos

1. Tener el **Sistema Atlas-ET levantado** (Frontend + Backend + PostgreSQL):
   - **Con Docker** (configuración por defecto en `.env` y `docker-compose.yml`):
     ```powershell
     docker-compose up -d
     ```
     (Frontend: `http://localhost:3351` | Backend: `http://localhost:4451`)
   - **En modo local** (si no usas Docker):
     Levanta PostgreSQL, Backend (`npm run start-backend` en puerto `4000`) y Frontend (`npm run start-frontend` en puerto `5173`).

2. Entorno virtual y librerías de Python (ya configurado en `tests_selenium/.venv`):
   ```powershell
   cd tests_selenium
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
   > Incluye `selenium`, `pytest`, `pytest-html`, `requests` y `zaproxy` (cliente oficial Python API v2 de OWASP ZAP).

## 2. Cómo ejecutar las pruebas (cuando inicie la fase de ejecución)

### Si Atlas-ET corre en Docker (puertos 3351 y 4451)
```powershell
cd tests_selenium
.\.venv\Scripts\pytest.exe
```

### Si Atlas-ET corre en modo local (Vite 5173 y Express 4000)
```powershell
cd tests_selenium
$env:ATLAS_BASE_URL="http://localhost:5173"
$env:ATLAS_API_URL="http://localhost:4000"
.\.venv\Scripts\pytest.exe
```

### Ejecutar por categoría de prueba
```powershell
.\.venv\Scripts\pytest.exe -m funcional
.\.venv\Scripts\pytest.exe -m no_funcional
.\.venv\Scripts\pytest.exe -m seguridad
.\.venv\Scripts\pytest.exe -m zap
```

## 3. Evidencias generadas automáticamente para el informe EFT

Al finalizar `pytest`:
1. **Capturas PNG** por caso en `tests_selenium/evidencias/`.
2. **Reporte visual HTML** en `tests_selenium/reportes/reporte_selenium.html`.
3. **Log JSON estructurado** en `tests_selenium/reportes/resultados_ejecucion.json`.
4. **Tablas listas para el informe** ejecutando:
   ```powershell
   .\.venv\Scripts\python.exe generar_resumen.py
   ```
   Genera `tests_selenium/reportes/resumen_para_informe.md`.
