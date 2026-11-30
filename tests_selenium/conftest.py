import json
import os
import shutil
import time
from datetime import datetime
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# URLs configurables según si levantas Atlas con Docker (3350/4450) o local (5173/4000)
BASE_URL = os.getenv("ATLAS_BASE_URL", "http://localhost:3350").rstrip("/")
API_URL = os.getenv("ATLAS_API_URL", "http://localhost:4450").rstrip("/")
BROWSER = os.getenv("SELENIUM_BROWSER", "auto").lower()  # auto | edge | chrome
HEADLESS = os.getenv("SELENIUM_HEADLESS", "false").lower() == "true"

ROOT_DIR = Path(__file__).parent
EVIDENCIAS_DIR = ROOT_DIR / "evidencias"
REPORTES_DIR = ROOT_DIR / "reportes"
RESULTADOS_JSON = REPORTES_DIR / "resultados_ejecucion.json"

EVIDENCIAS_DIR.mkdir(parents=True, exist_ok=True)
REPORTES_DIR.mkdir(parents=True, exist_ok=True)

_ejecucion_registros = []


def _crear_driver():
    """Inicializa Edge o Chrome usando Selenium Manager (incluido en Selenium 4)."""
    usar_chrome = False
    if BROWSER == "chrome":
        usar_chrome = True
    elif BROWSER == "edge":
        usar_chrome = False
    else:
        # Detección automática: usa Chrome si está instalado, si no Edge (nativo en Windows)
        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ]
        usar_chrome = any(os.path.exists(p) for p in chrome_paths) or shutil.which("chrome") is not None

    if usar_chrome:
        options = ChromeOptions()
        if HEADLESS:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1366,768")
        options.add_argument("--ignore-certificate-errors")
        driver = webdriver.Chrome(options=options)
    else:
        options = EdgeOptions()
        if HEADLESS:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1366,768")
        options.add_argument("--ignore-certificate-errors")
        driver = webdriver.Edge(options=options)

    driver.implicitly_wait(2)
    return driver


@pytest.fixture
def driver(request):
    """Fixture de WebDriver con captura automática de evidencia al finalizar cada test."""
    drv = _crear_driver()
    request.node._driver = drv
    request.node._inicio = time.perf_counter()
    yield drv
    drv.quit()


def capturar_evidencia(driver, nombre_archivo: str) -> str:
    """Guarda captura PNG nítida en tests_selenium/evidencias/ y retorna ruta relativa."""
    if not nombre_archivo.endswith(".png"):
        nombre_archivo += ".png"
    destino = EVIDENCIAS_DIR / nombre_archivo
    driver.save_screenshot(str(destino))
    return f"evidencias/{nombre_archivo}"


def iniciar_sesion(driver, usuario: str = "admin", password: str = "admin", timeout: int = 15):
    """Helper reutilizable para autenticarse en Atlas y medir duración."""
    driver.get(f"{BASE_URL}/login")
    wait = WebDriverWait(driver, timeout)

    campo_usuario = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-nombre-usuario"]'))
    )
    campo_pass = driver.find_element(By.CSS_SELECTOR, '[data-testid="input-password"]')
    boton_login = driver.find_element(By.CSS_SELECTOR, '[data-testid="button-login"]')

    campo_usuario.clear()
    campo_usuario.send_keys(usuario)
    campo_pass.clear()
    campo_pass.send_keys(password)

    t0 = time.perf_counter()
    boton_login.click()
    wait.until(EC.url_contains("/home"))
    duracion_login = time.perf_counter() - t0
    return duracion_login


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Registra resultados, tiempos y captura de pantalla automática tras cada caso."""
    outcome = yield
    rep = outcome.get_result()

    if rep.when == "call":
        drv = getattr(item, "_driver", None)
        inicio = getattr(item, "_inicio", None)
        duracion = round(time.perf_counter() - inicio, 2) if inicio else round(rep.duration, 2)

        caso_id = getattr(item.function, "caso_id", item.name)
        caso_nombre = getattr(item.function, "caso_nombre", item.name)
        caso_tipo = getattr(item.function, "caso_tipo", "Funcional")
        criticidad = getattr(item.function, "criticidad", "N/A")

        estado = "PASÓ" if rep.passed else "FALLÓ"
        evidencia = ""
        if drv is not None:
            try:
                evidencia = capturar_evidencia(drv, f"{caso_id}_{estado}")
            except Exception:
                evidencia = ""

        detalle_error = ""
        if rep.failed and rep.longrepr:
            lineas = str(rep.longrepr).splitlines()
            for linea in lineas:
                if "AssertionError:" in linea:
                    detalle_error = linea.split("AssertionError:", 1)[1].strip()
                    break
            if not detalle_error:
                for linea in lineas:
                    if linea.startswith("E "):
                        detalle_error = linea[2:].strip()
                        break
            if not detalle_error:
                detalle_error = lineas[-1].strip() if lineas else "Error en aserción"

        _ejecucion_registros.append(
            {
                "id": caso_id,
                "nombre": caso_nombre,
                "tipo": caso_tipo,
                "resultado": estado,
                "duracion_seg": duracion,
                "criticidad_si_falla": criticidad if estado == "FALLÓ" else "-",
                "evidencia": evidencia,
                "incidente": detalle_error if estado == "FALLÓ" else "Sin incidentes",
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        )


def pytest_sessionfinish(session, exitstatus):
    """Guarda el resumen JSON para documentar las secciones 5.1, 5.2 y 5.3 del informe."""
    total = len(_ejecucion_registros)
    pasaron = sum(1 for r in _ejecucion_registros if r["resultado"] == "PASÓ")
    fallaron = sum(1 for r in _ejecucion_registros if r["resultado"] == "FALLÓ")
    tiempo_total = round(sum(r["duracion_seg"] for r in _ejecucion_registros), 2)

    resumen = {
        "fecha_ejecucion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "base_url": BASE_URL,
        "api_url": API_URL,
        "navegador": BROWSER,
        "totales": {
            "disenados": total,
            "ejecutados": total,
            "pasaron": pasaron,
            "fallaron": fallaron,
            "bloqueados": 0,
            "tiempo_total_seg": tiempo_total,
        },
        "casos": _ejecucion_registros,
    }
    RESULTADOS_JSON.write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
