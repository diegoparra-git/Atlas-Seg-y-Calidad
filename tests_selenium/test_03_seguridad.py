import tempfile
import time
from pathlib import Path

import pytest
import requests
from selenium.common.exceptions import UnexpectedAlertPresentException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from conftest import API_URL, BASE_URL, capturar_evidencia, iniciar_sesion
from test_01_funcionales import caso


@pytest.mark.seguridad
@caso("SEG-01", "Control de acceso RBAC: usuario 'editor' no debe acceder a gestión de Usuarios", "Seguridad - OWASP A01", "CRITICO")
def test_seg01_escalada_privilegios_editor(driver):
    """
    Un usuario con rol 'editor' NO debería ver la opción 'Usuarios' ni poder ingresar
    a /usuarios. Detecta vulnerabilidad real en AuthContext.jsx (rol fijo 'administrador').
    """
    iniciar_sesion(driver, "editor", "editor")
    wait = WebDriverWait(driver, 15)
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Bienvenido')]")))

    menu_usuarios = driver.find_elements(By.CSS_SELECTOR, '[data-testid="link-nav-usuarios"]')
    driver.get(f"{BASE_URL}/usuarios")
    time.sleep(1.5)
    capturar_evidencia(driver, "SEG-01_editor_en_usuarios")

    texto_pagina = driver.find_element(By.TAG_NAME, "body").text
    assert len(menu_usuarios) == 0 and "No autorizado" in texto_pagina, (
        "VULNERABILIDAD CRÍTICA (OWASP A01 - Broken Access Control): El usuario 'editor' obtuvo rol "
        "'administrador' por defecto en frontend y accedió al módulo restringido /usuarios."
    )


@pytest.mark.seguridad
@caso("SEG-02", "Limpieza completa de sesión y almacenamiento seguro de JWT al hacer Logout", "Seguridad - OWASP A07", "GRAVE")
def test_seg02_limpieza_sesion_localstorage(driver):
    """
    Verifica si el token JWT queda expuesto en localStorage (vulnerable a XSS) y si al
    cerrar sesión se eliminan TODOS los datos de sesión (incluyendo 'role').
    """
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Bienvenido')]")))

    token_en_ls = driver.execute_script("return localStorage.getItem('token');")

    driver.find_element(By.CSS_SELECTOR, '[data-testid="button-layout-logout"]').click()
    wait.until(EC.url_contains("/login"))
    time.sleep(0.5)

    role_residual = driver.execute_script("return localStorage.getItem('role');")
    token_post_logout = driver.execute_script("return localStorage.getItem('token');")
    capturar_evidencia(driver, "SEG-02_post_logout")

    assert token_post_logout is None
    assert token_en_ls is None and role_residual is None, (
        f"VULNERABILIDAD (OWASP A07): JWT almacenado en localStorage={'SÍ' if token_en_ls else 'NO'} "
        f"(riesgo ante XSS) y clave 'role' residual tras logout='{role_residual}'."
    )


@pytest.mark.seguridad
@caso("SEG-03", "Protección de rutas privadas en Frontend y endpoints críticos en Backend sin JWT", "Seguridad - OWASP A01", "CRITICO")
def test_seg03_acceso_no_autenticado_api_y_rutas(driver):
    """
    1) Verifica que el frontend redirige a /login al intentar abrir /auditoria sin sesión.
    2) Verifica que los endpoints críticos del backend (/auditoria, /empresas, /usuarios/1)
       rechacen peticiones sin token JWT con HTTP 401.
    """
    driver.get(f"{BASE_URL}/auditoria")
    WebDriverWait(driver, 10).until(EC.url_contains("/login"))
    capturar_evidencia(driver, "SEG-03_redireccion_frontend")

    endpoints_sin_auth = ["/auditoria", "/empresas", "/usuarios/1"]
    expuestos = []
    for ep in endpoints_sin_auth:
        resp = requests.get(f"{API_URL}{ep}", timeout=10)
        if resp.status_code == 200:
            expuestos.append(f"{ep} (HTTP {resp.status_code})")

    assert len(expuestos) == 0, (
        "VULNERABILIDAD CRÍTICA (OWASP A01 - IDOR / Endpoints sin autenticación): "
        f"Se obtuvo acceso público sin JWT a: {', '.join(expuestos)}."
    )


@pytest.mark.seguridad
@caso("SEG-04", "Prevención de inyección XSS almacenada en formulario de Clientes", "Seguridad - OWASP A03", "MODERADO")
def test_seg04_prueba_xss_clientes(driver):
    """
    Inyecta payload XSS en el campo nombre de un cliente y valida que:
    1) No se ejecute JavaScript (alert) al renderizar la tabla.
    2) El servidor rechace o sanitice etiquetas HTML/JS peligrosas.
    """
    payload_xss = "<img src=x onerror=alert('XSS_ATLAS')>"
    correo = f"xss_{int(time.time())}@test.cl"

    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)

    driver.get(f"{BASE_URL}/clientes/nuevo")
    wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-cliente-nombre"]'))
    ).send_keys(payload_xss)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-correo"]').send_keys(correo)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="button-cliente-guardar"]').click()

    alerta_ejecutada = False
    try:
        wait.until(EC.url_contains("/clientes"))
        wait.until(
            EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Gestión de Clientes')]"))
        )
        time.sleep(1)
    except UnexpectedAlertPresentException:
        alerta_ejecutada = True
        driver.switch_to.alert.accept()

    capturar_evidencia(driver, "SEG-04_resultado_xss")
    assert not alerta_ejecutada, "VULNERABILIDAD CRÍTICA: Se ejecutó código JavaScript (XSS)."

    # Verificamos si el backend almacenó el payload sin sanitizar
    contenido_tabla = driver.find_element(By.TAG_NAME, "body").text
    assert payload_xss not in contenido_tabla, (
        "OBSERVACIÓN DE SEGURIDAD (OWASP A03): React escapó la ejecución del script, "
        "pero el backend aceptó y persistió etiquetas HTML/JS sin sanitizar en la base de datos."
    )


@pytest.mark.seguridad
@caso("SEG-05", "Restricción de tipo de archivo en carga de documentos de Contratos", "Seguridad - OWASP A04", "GRAVE")
def test_seg05_carga_archivo_no_pdf_contrato(driver):
    """
    Intenta subir un archivo .html malicioso a través del formulario de creación de contratos
    para validar si el backend restringe MIME types y firmas mágicas de archivos PDF.
    """
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)

    driver.get(f"{BASE_URL}/contratos/nuevo")
    combobox = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '[role="combobox"]')))
    time.sleep(4.5)
    combobox.click()

    opciones = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'li[role="option"]')))
    assert len(opciones) > 1, "No existen clientes para probar carga de contrato"
    opciones[1].click()

    archivo_malicioso = Path(tempfile.gettempdir()) / "payload_no_pdf.html"
    archivo_malicioso.write_text("<html><body><script>alert('no-pdf')</script></body></html>", encoding="utf-8")

    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-titulo"]').send_keys(
        f"Contrato Archivo Invalido {int(time.time())}"
    )
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-fecha-inicio"]').send_keys("2026-01-01")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-fecha-fin"]').send_keys("2026-12-31")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-archivo"]').send_keys(str(archivo_malicioso))
    capturar_evidencia(driver, "SEG-05_archivo_html_subido")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="button-contrato-guardar"]').click()

    time.sleep(2)
    assert "/contratos/nuevo" in driver.current_url, (
        "VULNERABILIDAD GRAVE (OWASP A04 - Unrestricted File Upload): El backend aceptó un archivo .html "
        "en lugar de validar MIME type / firma PDF (%PDF-) y tamaño máximo."
    )
