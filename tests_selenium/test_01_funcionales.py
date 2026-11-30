import time
from pathlib import Path

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from conftest import BASE_URL, capturar_evidencia, iniciar_sesion


def caso(caso_id, nombre, tipo="Funcional", criticidad="GRAVE"):
    """Decorador para etiquetar cada prueba con su ID y metadatos del informe."""
    def decorator(func):
        func.caso_id = caso_id
        func.caso_nombre = nombre
        func.caso_tipo = tipo
        func.criticidad = criticidad
        return func
    return decorator


@pytest.mark.funcional
@caso("CP-01", "Inicio de sesión válido con credenciales de administrador", "Funcional", "CRITICO")
def test_cp01_login_valido(driver):
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)
    bienvenida = wait.until(
        EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Bienvenido')]"))
    )
    assert "/home" in driver.current_url
    assert "admin" in bienvenida.text.lower()


@pytest.mark.funcional
@caso("CP-02", "Rechazo de inicio de sesión con credenciales inválidas", "Funcional", "CRITICO")
def test_cp02_login_invalido(driver):
    driver.get(f"{BASE_URL}/login")
    wait = WebDriverWait(driver, 15)

    wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-nombre-usuario"]'))
    ).send_keys("usuario_inexistente")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-password"]').send_keys("clave_erronea")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="button-login"]').click()

    # Esperar toast de error (considerando el delay de 4s del backend)
    toast = wait.until(
        EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Credenciales inválidas')]"))
    )
    assert toast.is_displayed()
    assert "/login" in driver.current_url


@pytest.mark.funcional
@caso("CP-03", "Registro de nuevo usuario y empresa en flujo de 2 pasos", "Funcional", "GRAVE")
def test_cp03_registro_usuario_empresa(driver):
    sufijo = int(time.time())
    driver.get(f"{BASE_URL}/registro")
    wait = WebDriverWait(driver, 15)

    # Paso 1: Datos de usuario
    wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-registro-nombre-usuario"]'))
    ).send_keys(f"qa_user_{sufijo}")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-registro-correo"]').send_keys(
        f"qa_{sufijo}@atlas.cl"
    )
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-registro-password"]').send_keys(
        "AtlasQA2026!"
    )
    capturar_evidencia(driver, "CP-03_paso1_usuario")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="button-registro-continuar"]').click()

    # Paso 2: Datos de empresa
    wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-registro-nombre-empresa"]'))
    ).send_keys(f"Empresa QA {sufijo}")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-registro-calle"]').send_keys("Av. Providencia 1234")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-registro-comuna"]').send_keys("Providencia")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-registro-region"]').send_keys("Metropolitana")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-registro-telefono"]').send_keys("+56912345678")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-registro-correo-empresa"]').send_keys(
        f"contacto_{sufijo}@empresaqa.cl"
    )
    capturar_evidencia(driver, "CP-03_paso2_empresa")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="button-registro-crear-cuenta"]').click()

    wait.until(EC.url_contains("/login"))
    assert "/login" in driver.current_url


@pytest.mark.funcional
@caso("CP-04", "Creación y visualización de un nuevo cliente", "Funcional", "GRAVE")
def test_cp04_crear_y_listar_cliente(driver):
    sufijo = int(time.time())
    nombre_cliente = f"Cliente Selenium {sufijo}"
    correo_cliente = f"cliente_{sufijo}@prueba.cl"

    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)

    driver.get(f"{BASE_URL}/clientes/nuevo")
    wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-cliente-nombre"]'))
    ).send_keys(nombre_cliente)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-rut"]').send_keys("12.345.678-9")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-correo"]').send_keys(correo_cliente)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-cliente-telefono"]').send_keys("+56987654321")
    capturar_evidencia(driver, "CP-04_formulario_cliente")

    driver.find_element(By.CSS_SELECTOR, '[data-testid="button-cliente-guardar"]').click()

    wait.until(EC.url_contains("/clientes"))
    elemento = wait.until(
        EC.visibility_of_element_located((By.XPATH, f"//*[contains(text(), '{nombre_cliente}')]"))
    )
    assert elemento.is_displayed()


@pytest.mark.funcional
@caso("CP-05", "Validación de fechas incoherentes al crear contrato (fecha_fin < fecha_inicio)", "Funcional", "MODERADO")
def test_cp05_validacion_fechas_contrato(driver):
    """
    Regla de negocio esperada: el sistema NO debe permitir crear un contrato cuya
    fecha de término sea anterior a la fecha de inicio.
    """
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)

    driver.get(f"{BASE_URL}/contratos/nuevo")
    # Esperar a que carguen los clientes (API /clientes tiene delay de 4s)
    combobox = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '[role="combobox"]')))
    time.sleep(4.5)
    combobox.click()

    opciones = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'li[role="option"]')))
    assert len(opciones) > 1, "No existen clientes disponibles para asociar al contrato"
    opciones[1].click()

    titulo = f"Contrato Fechas Invalidas {int(time.time())}"
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-titulo"]').send_keys(titulo)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-fecha-inicio"]').send_keys("2026-12-31")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-fecha-fin"]').send_keys("2026-01-01")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-descripcion"]').send_keys(
        "Prueba de validación de fechas invertidas"
    )
    capturar_evidencia(driver, "CP-05_fechas_invalidas")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="button-contrato-guardar"]').click()

    time.sleep(2)
    # Criterio de aceptación: debe seguir en /contratos/nuevo y rechazar el envío
    assert "/contratos/nuevo" in driver.current_url, (
        "DEFECTO FUNCIONAL: El sistema permitió crear un contrato con fecha_fin anterior a fecha_inicio."
    )


@pytest.mark.funcional
@caso("CP-06", "Botón 'Editar cuenta' navega al perfil del usuario autenticado (integridad de sesión)", "Funcional", "GRAVE")
def test_cp06_editar_cuenta_usuario_autenticado(driver):
    """
    Verifica que al iniciar sesión con 'editor' y pulsar 'Editar cuenta' en el menú lateral,
    se abra el perfil de 'editor' y NO el usuario ID 1 ('admin').
    (Detecta bug real en Layout.jsx: user?.id || 1 cuando el JWT usa usuarioId).
    """
    iniciar_sesion(driver, "editor", "editor")
    wait = WebDriverWait(driver, 15)

    wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="button-layout-editar-cuenta"]'))
    ).click()

    campo_nombre = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-usuario-nombre"]'))
    )
    time.sleep(1.5)
    usuario_cargado = campo_nombre.get_attribute("value")
    assert usuario_cargado == "editor", (
        f"DEFECTO FUNCIONAL/SEGURIDAD: Se esperaba cargar el perfil de 'editor', "
        f"pero se cargó '{usuario_cargado}' en URL {driver.current_url}."
    )
