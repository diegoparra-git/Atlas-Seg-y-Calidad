# Suite de Pruebas Automatizadas con Selenium — Sistema de Gestión Atlas (ISY1102)

Esta carpeta contiene la suite completa de pruebas automatizadas con **Selenium WebDriver + Pytest** para evaluar el Sistema de Gestión Atlas sin alterar el código fuente original entregado por el docente.

## 1. Requisitos previos

1. Tener el **Sistema Atlas levantado** (Frontend + Backend + PostgreSQL):
   - **Con Docker** (recomendado en la pauta):
     ```powershell
     docker-compose up -d
     ```
     (Frontend: `http://localhost:3350` | Backend: `http://localhost:4450`)
   - **En modo local** (si no usas Docker):
     Levanta PostgreSQL, Backend (`npm run start-backend` en puerto `4000`) y Frontend (`npm run start-frontend` en puerto `5173`).

2. Instalar las dependencias de Python (desde la carpeta `tests_selenium`):
   ```powershell
   cd tests_selenium
   python -m pip install -r requirements.txt
   ```
   > Selenium 4 incluye **Selenium Manager**, por lo que descarga automáticamente el driver para Microsoft Edge o Google Chrome sin pasos manuales.

## 2. Cómo ejecutar las pruebas

### Si Atlas corre en Docker (puertos 3350 y 4450)
```powershell
cd tests_selenium
pytest
```

### Si Atlas corre en modo local (Vite 5173 y Express 4000)
```powershell
cd tests_selenium
$env:ATLAS_BASE_URL="http://localhost:5173"
$env:ATLAS_API_URL="http://localhost:4000"
pytest
```

### Ejecutar solo un tipo de prueba
```powershell
pytest -m funcional
pytest -m no_funcional
pytest -m seguridad
```

## 3. Evidencias generadas automáticamente para el informe

Al finalizar `pytest`:
1. **Capturas PNG** por caso en `tests_selenium/evidencias/` (ej. `CP-01_PASÓ.png`, `SEG-01_FALLÓ.png`).
2. **Reporte visual HTML** en `tests_selenium/reportes/reporte_selenium.html` (ideal para mostrar en vivo o capturar en la defensa EP6).
3. **Log JSON estructurado** en `tests_selenium/reportes/resultados_ejecucion.json`.
4. **Tablas listas para el informe** ejecutando:
   ```powershell
   python generar_resumen.py
   ```
   Genera `tests_selenium/reportes/resumen_para_informe.md` con las secciones **5.1, 5.2 y 5.3** y la comparativa de ahorro de tiempo (manual vs. automatizado).
