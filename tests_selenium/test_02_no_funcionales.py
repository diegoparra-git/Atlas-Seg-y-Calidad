import time

import pytest
import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from conftest import (
    API_URL,
    BASE_URL,
    capturar_evidencia,
    crear_driver_navegador,
    iniciar_sesion,
)
from test_01_funcionales import caso

UMBRAL_SEGUNDOS = 2.0   # NFR-PERF: Carga de vistas y Home < 2.0 s
UMBRAL_CRUD_SEG = 0.30  # ERS v2.0 Sección 3.4: Operaciones CRUD API < 300 ms


# ============================================================================
# 4.1 SUITE DE REGRESIÓN NO FUNCIONAL (Idéntica a deprecado + medición API <300ms)
# ============================================================================

@pytest.mark.no_funcional
@caso("REND-01", "Tiempo de respuesta de Login y carga de métricas en Home (< 2s) y API (< 300ms)", "No Funcional - Rendimiento", "GRAVE", "Regresión")
def test_rend01_tiempo_login_y_dashboard(driver):
    duracion_login = iniciar_sesion(driver, "admin", "admin")

    wait = WebDriverWait(driver, 15)
    t0_home = time.perf_counter()
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Bienvenido')]")))
    duracion_metricas = time.perf_counter() - t0_home

    # Medición adicional ERS v2.0: latencia pura de API /metricas (< 300 ms)
    token_jwt = driver.execute_script("return localStorage.getItem('token');")
    t0_api = time.perf_counter()
    resp_api = requests.get(
        f"{API_URL}/metricas",
        headers={"Authorization": f"Bearer {token_jwt}"},
        timeout=5,
    )
    latencia_api_ms = (time.perf_counter() - t0_api) * 1000

    capturar_evidencia(driver, "REND-01_dashboard_cargado")
    assert resp_api.status_code == 200
    assert duracion_login <= UMBRAL_SEGUNDOS and duracion_metricas <= UMBRAL_SEGUNDOS and (latencia_api_ms / 1000) <= UMBRAL_CRUD_SEG, (
        f"DEFECTO DE RENDIMIENTO: Login={duracion_login:.2f}s, Home={duracion_metricas:.2f}s "
        f"(umbral <2.0s) | API /metricas={latencia_api_ms:.1f}ms (umbral <300ms)."
    )


@pytest.mark.no_funcional
@caso("REND-02", "Tiempo de carga del módulo de listado de Clientes (< 2s UI y < 300ms API)", "No Funcional - Rendimiento", "GRAVE", "Regresión")
def test_rend02_tiempo_listado_clientes(driver):
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)
    token_jwt = driver.execute_script("return localStorage.getItem('token');")

    t0 = time.perf_counter()
    driver.get(f"{BASE_URL}/clientes")
    wait.until(
        EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Gestión de Clientes')]"))
    )
    duracion_ui = time.perf_counter() - t0

    t0_api = time.perf_counter()
    resp_clientes = requests.get(
        f"{API_URL}/clientes",
        headers={"Authorization": f"Bearer {token_jwt}"},
        timeout=5,
    )
    latencia_crud_ms = (time.perf_counter() - t0_api) * 1000

    capturar_evidencia(driver, "REND-02_listado_clientes")
    assert resp_clientes.status_code == 200
    assert duracion_ui <= UMBRAL_SEGUNDOS and (latencia_crud_ms / 1000) <= UMBRAL_CRUD_SEG, (
        f"DEFECTO DE RENDIMIENTO: UI Clientes={duracion_ui:.2f}s (<2.0s) | GET /clientes={latencia_crud_ms:.1f}ms (<300ms)."
    )


@pytest.mark.no_funcional
@caso("USAB-01", "Adaptabilidad responsiva en dispositivo móvil (375x812) sin desbordamiento horizontal", "No Funcional - Usabilidad", "MODERADO", "Regresión")
def test_usab01_responsividad_movil(driver):
    """
    Re-test de regresión EFT: comprueba si el menú lateral fijo (Drawer 240px permanente)
    fue corregido para pantallas móviles o si el defecto persiste en v2.0.
    """
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Bienvenido')]")))

    # Emular viewport móvil real 375x812 (evita el ancho mínimo de ventana OS de 500px en Windows)
    try:
        driver.execute_cdp_cmd(
            "Emulation.setDeviceMetricsOverride",
            {"width": 375, "height": 812, "deviceScaleFactor": 2, "mobile": True},
        )
    except Exception:
        driver.set_window_size(375, 812)
    time.sleep(0.8)
    capturar_evidencia(driver, "EVI-6_USAB-01_vista_movil_home")

    ancho_viewport = driver.execute_script("return document.documentElement.clientWidth;")
    ancho_scroll = driver.execute_script("return document.documentElement.scrollWidth;")
    drawer = driver.find_element(By.CSS_SELECTOR, ".MuiDrawer-paper")
    ancho_drawer = drawer.size["width"]

    assert ancho_scroll <= ancho_viewport and ancho_drawer < (ancho_viewport * 0.5), (
        f"DEFECTO DE USABILIDAD MÓVIL PERSISTENTE: En viewport {ancho_viewport}px, el Drawer permanente "
        f"sigue fijo en {ancho_drawer}px ({ancho_drawer / ancho_viewport * 100:.0f}% de la pantalla) y scrollWidth={ancho_scroll}px."
    )


# ============================================================================
# 4.2 NUEVO CASO NO FUNCIONAL (Iteración EFT — Compatibilidad Cross-Browser y Tablet)
# ============================================================================

@pytest.mark.no_funcional
@caso("COMP-01", "NFR-COMPAT-1/2 — Compatibilidad cross-browser (Chrome + Edge) y resoluciones Tablet/Móvil", "No Funcional - Compatibilidad", "MODERADO", "Nuevo EFT")
def test_comp01_compatibilidad_cross_browser_y_viewports(driver):
    """
    Verifica renderizado consistente entre Google Chrome y Microsoft Edge, y evalúa
    adaptabilidad en Tablet (768x1024) y Móvil (375x812) según NFR-COMPAT-1/2.
    """
    # 1) Prueba en navegador primario en vista Tablet (768x1024)
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Bienvenido')]")))

    driver.set_window_size(768, 1024)
    time.sleep(0.6)
    capturar_evidencia(driver, "COMP-01_vista_tablet_768x1024")
    vp_tablet = driver.execute_script("return document.documentElement.clientWidth;")
    scroll_tablet = driver.execute_script("return document.documentElement.scrollWidth;")

    # 2) Prueba explícita en Microsoft Edge (segundo motor/navegador corporativo Windows)
    edge_ok = False
    edge_movil_drawer_pct = 0.0
    drv_edge = crear_driver_navegador("edge")
    try:
        iniciar_sesion(drv_edge, "admin", "admin")
        WebDriverWait(drv_edge, 15).until(
            EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Bienvenido')]"))
        )
        capturar_evidencia(drv_edge, "COMP-01_edge_desktop_1366x900")
        edge_ok = "/home" in drv_edge.current_url

        drv_edge.set_window_size(375, 812)
        time.sleep(0.6)
        capturar_evidencia(drv_edge, "COMP-01_edge_movil_375x812")
        vp_edge = drv_edge.execute_script("return document.documentElement.clientWidth;")
        drawer_w = drv_edge.find_element(By.CSS_SELECTOR, ".MuiDrawer-paper").size["width"]
        edge_movil_drawer_pct = (drawer_w / vp_edge) * 100 if vp_edge else 100.0
    finally:
        drv_edge.quit()

    assert edge_ok, "FALLO DE COMPATIBILIDAD: Atlas-ET no renderizó correctamente en Microsoft Edge."
    assert scroll_tablet <= vp_tablet and edge_movil_drawer_pct < 50.0, (
        f"INCUMPLIMIENTO PARCIAL NFR-COMPAT-2: Desktop (Chrome/Edge) y Tablet ({vp_tablet}px) operan sin cortes, "
        f"pero en vista móvil Edge el Drawer permanente consume {edge_movil_drawer_pct:.0f}% del ancho útil."
    )
