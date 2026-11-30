import time

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from conftest import BASE_URL, capturar_evidencia, iniciar_sesion
from test_01_funcionales import caso

UMBRAL_SEGUNDOS = 2.0  # Criterio ISO/IEC 25010 (Eficiencia de desempeño): respuesta < 2 segundos


@pytest.mark.no_funcional
@caso("REND-01", "Tiempo de respuesta de Login y carga de métricas en Home (< 2s)", "No Funcional - Rendimiento", "GRAVE")
def test_rend01_tiempo_login_y_dashboard(driver):
    duracion_login = iniciar_sesion(driver, "admin", "admin")

    wait = WebDriverWait(driver, 15)
    t0_home = time.perf_counter()
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Bienvenido')]")))
    duracion_metricas = time.perf_counter() - t0_home

    capturar_evidencia(driver, "REND-01_dashboard_cargado")
    assert duracion_login <= UMBRAL_SEGUNDOS and duracion_metricas <= UMBRAL_SEGUNDOS, (
        f"DEFECTO DE RENDIMIENTO: Login tardó {duracion_login:.2f}s y carga de métricas {duracion_metricas:.2f}s "
        f"(umbral máximo: {UMBRAL_SEGUNDOS:.1f}s; latencia artificial detectada en backend)."
    )


@pytest.mark.no_funcional
@caso("REND-02", "Tiempo de carga del módulo de listado de Clientes (< 2s)", "No Funcional - Rendimiento", "GRAVE")
def test_rend02_tiempo_listado_clientes(driver):
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)

    t0 = time.perf_counter()
    driver.get(f"{BASE_URL}/clientes")
    wait.until(
        EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Gestión de Clientes')]"))
    )
    duracion = time.perf_counter() - t0

    capturar_evidencia(driver, "REND-02_listado_clientes")
    assert duracion <= UMBRAL_SEGUNDOS, (
        f"DEFECTO DE RENDIMIENTO: El módulo Clientes tardó {duracion:.2f}s en cargar "
        f"(umbral máximo: {UMBRAL_SEGUNDOS:.1f}s)."
    )


@pytest.mark.no_funcional
@caso("USAB-01", "Adaptabilidad responsiva en dispositivo móvil (375x812) sin desbordamiento horizontal", "No Funcional - Usabilidad", "MODERADO")
def test_usab01_responsividad_movil(driver):
    """
    El alcance del Sistema Atlas exige accesibilidad desde desktop, tablets y móviles,
    con especial atención a la usabilidad para adultos mayores.
    """
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Bienvenido')]")))

    driver.set_window_size(375, 812)
    time.sleep(1)
    capturar_evidencia(driver, "USAB-01_vista_movil_home")

    # Verificar que el menú lateral fijo (240px) no ocupe >50% de la pantalla móvil ni genere scroll horizontal
    ancho_viewport = driver.execute_script("return document.documentElement.clientWidth;")
    ancho_scroll = driver.execute_script("return document.documentElement.scrollWidth;")
    drawer = driver.find_element(By.CSS_SELECTOR, ".MuiDrawer-paper")
    ancho_drawer = drawer.size["width"]

    assert ancho_scroll <= ancho_viewport and ancho_drawer < (ancho_viewport * 0.5), (
        f"DEFECTO DE USABILIDAD MÓVIL: En viewport {ancho_viewport}px, el Drawer permanente ocupa {ancho_drawer}px "
        f"({ancho_drawer / ancho_viewport * 100:.0f}% de la pantalla) y scrollWidth={ancho_scroll}px."
    )
