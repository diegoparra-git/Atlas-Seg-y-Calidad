import json
import os
import shutil
import time
from datetime import datetime
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# URLs configurables para Atlas-ET en Docker (3351/4451) o local (5173/4000)
BASE_URL = os.getenv("ATLAS_BASE_URL", "http://localhost:3351").rstrip("/")
API_URL = os.getenv("ATLAS_API_URL", "http://localhost:4451").rstrip("/")

# Configuración para OWASP ZAP vía librería Python (zaproxy / ZAPv2)
ZAP_PROXY_URL = os.getenv("ZAP_PROXY_URL", "http://localhost:8090").rstrip("/")
ZAP_API_KEY = os.getenv("ZAP_API_KEY", "")
ZAP_TARGET_FRONTEND = os.getenv("ZAP_TARGET_FRONTEND", "http://atlas-web").rstrip("/")
ZAP_TARGET_API_OPENAPI = os.getenv("ZAP_TARGET_API_OPENAPI", "http://atlas-api:4000/openapi.json")

BROWSER = os.getenv("SELENIUM_BROWSER", "auto").lower()  # auto | edge | chrome
HEADLESS = os.getenv("SELENIUM_HEADLESS", "true").lower() == "true"

ROOT_DIR = Path(__file__).parent
PROJECT_ROOT = ROOT_DIR.parent
# Carpeta raíz "capturas" solicitada para todas las capturas y evidencias del informe EFT
CAPTURAS_DIR = PROJECT_ROOT / "capturas"
RESULTADOS_JSON = CAPTURAS_DIR / "resultados_ejecucion.json"

CAPTURAS_DIR.mkdir(parents=True, exist_ok=True)

_ejecucion_registros = []


def crear_driver_navegador(preferencia: str = None):
    """Inicializa Chrome o Edge usando Selenium Manager (incluido en Selenium 4)."""
    modo = (preferencia or BROWSER).lower()
    usar_chrome = False
    if modo == "chrome":
        usar_chrome = True
    elif modo == "edge":
        usar_chrome = False
    else:
        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ]
        usar_chrome = any(os.path.exists(p) for p in chrome_paths) or shutil.which("chrome") is not None

    if usar_chrome:
        options = ChromeOptions()
        if HEADLESS:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1366,900")
        options.add_argument("--ignore-certificate-errors")
        options.add_argument("--force-device-scale-factor=1")
        drv = webdriver.Chrome(options=options)
    else:
        options = EdgeOptions()
        if HEADLESS:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1366,900")
        options.add_argument("--ignore-certificate-errors")
        options.add_argument("--force-device-scale-factor=1")
        drv = webdriver.Edge(options=options)

    drv.implicitly_wait(2)
    return drv


@pytest.fixture
def driver(request):
    """Fixture de WebDriver con captura automática de evidencia en /capturas al finalizar cada test."""
    drv = crear_driver_navegador()
    request.node._driver = drv
    request.node._inicio = time.perf_counter()
    yield drv
    drv.quit()


def capturar_evidencia(driver, nombre_archivo: str) -> str:
    """Guarda captura PNG nítida en CodigoFuenteETA/capturas/ y retorna ruta relativa."""
    if not nombre_archivo.endswith(".png"):
        nombre_archivo += ".png"
    destino = CAPTURAS_DIR / nombre_archivo
    driver.save_screenshot(str(destino))
    return f"capturas/{nombre_archivo}"


def iniciar_sesion(driver, usuario: str = "admin", password: str = "admin", timeout: int = 15):
    """Helper reutilizable para autenticarse en Atlas-ET y medir duración."""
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


def seleccionar_autocomplete(driver, wait, data_testid: str, texto: str):
    """Selecciona una opción válida en un componente MUI Autocomplete."""
    campo = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, f'[data-testid="{data_testid}"]'))
    )
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", campo)
    campo.click()
    campo.send_keys(texto)
    opcion = wait.until(
        EC.element_to_be_clickable((By.XPATH, f"//li[@role='option' and contains(., \"{texto}\")]"))
    )
    opcion.click()
    time.sleep(0.2)


def seleccionar_mui_select(driver, wait, data_testid_input: str, texto_opcion: str):
    """Abre un MUI Select localizando el combobox adyacente al input con data-testid."""
    input_interno = driver.find_element(By.CSS_SELECTOR, f'[data-testid="{data_testid_input}"]')
    contenedor = input_interno.find_element(By.XPATH, "./ancestor::div[contains(@class, 'MuiInputBase-root')]")
    trigger = contenedor.find_element(By.CSS_SELECTOR, '[role="combobox"]')
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", trigger)
    trigger.click()
    opcion = wait.until(
        EC.element_to_be_clickable((By.XPATH, f"//li[@role='option' and contains(., \"{texto_opcion}\")]"))
    )
    opcion.click()
    time.sleep(0.2)


def establecer_fecha_input(driver, selector_testid: str, fecha_iso: str):
    """Establece de forma determinista el valor YYYY-MM-DD en inputs type='date' controlados por React/Formik."""
    el = driver.find_element(By.CSS_SELECTOR, f'[data-testid="{selector_testid}"]')
    driver.execute_script(
        """
        const input = arguments[0];
        const value = arguments[1];
        const nativeInputValueSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
        nativeInputValueSetter.call(input, value);
        input.dispatchEvent(new Event('input', { bubbles: true }));
        input.dispatchEvent(new Event('change', { bubbles: true }));
        input.dispatchEvent(new Event('blur', { bubbles: true }));
        """,
        el,
        fecha_iso,
    )


def rellenar_formulario_cliente_completo(
    driver,
    wait,
    nombre: str,
    correo: str,
    rut: str = "123456785",
):
    """
    Completa los 23 campos requeridos del nuevo ClienteForm.jsx en CodigoFuenteETA
    (validación Formik + Yup + formateo RUT @fdograph/rut-utilities).
    """
    campo_rut = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-cliente-rut"]'))
    )
    campo_rut.clear()
    campo_rut.send_keys(rut)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-nombre"]').send_keys(nombre)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-nombre-fantasia"]').send_keys("Fantasia QA SpA")
    seleccionar_autocomplete(driver, wait, "autocomplete-cliente-giro", "Asesorías Empresariales")

    # 2. Representante legal
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-nombre-representante"]').send_keys("Juan Pérez Soto")
    seleccionar_autocomplete(driver, wait, "autocomplete-cliente-cargo-representante", "Gerente General")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-correo-representante"]').send_keys(
        f"rep_{correo}"
    )
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-telefono-representante"]').send_keys("+56911112222")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-relacion-representante"]').send_keys("Representante Legal")

    # 3. Contacto y dirección
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-direccion-calle"]').send_keys("Av. Providencia")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-direccion-numero"]').send_keys("1234")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-direccion-ciudad"]').send_keys("Santiago")
    seleccionar_autocomplete(driver, wait, "autocomplete-cliente-direccion-region", "Región Metropolitana de Santiago")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-sitio-web"]').send_keys("https://cliente-atlas-qa.cl")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-telefono-corporativo"]').send_keys("+56223334444")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-correo"]').send_keys(correo)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-telefono"]').send_keys("+56987654321")

    # 4. Información financiera
    seleccionar_mui_select(driver, wait, "select-cliente-metodo-pago", "Transferencia")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-dia-pago"]').send_keys("15")
    seleccionar_mui_select(driver, wait, "select-cliente-moneda", "CLP")
    seleccionar_autocomplete(driver, wait, "autocomplete-cliente-nombre-banco", "Banco de Chile")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-numero-cuenta"]').send_keys("00123456789")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-titular-cuenta"]').send_keys("Cliente QA SpA")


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
        suite_origen = getattr(item.function, "suite_origen", "Regresión")

        estado = "PASÓ" if rep.passed else "FALLÓ"
        evidencia = getattr(item, "_evidencia_custom", "")
        if drv is not None and not evidencia:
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
                "suite": suite_origen,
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
    """Guarda el resumen JSON en /capturas para documentar las secciones 5 y 6 del informe EFT."""
    if not _ejecucion_registros:
        return
    total = len(_ejecucion_registros)
    pasaron = sum(1 for r in _ejecucion_registros if r["resultado"] == "PASÓ")
    fallaron = sum(1 for r in _ejecucion_registros if r["resultado"] == "FALLÓ")
    tiempo_total = round(sum(r["duracion_seg"] for r in _ejecucion_registros), 2)

    resumen = {
        "fecha_ejecucion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "base_url": BASE_URL,
        "api_url": API_URL,
        "zap_proxy_url": ZAP_PROXY_URL,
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
