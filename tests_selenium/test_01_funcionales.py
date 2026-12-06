import tempfile
import time
from datetime import date, timedelta
from pathlib import Path

import pytest
import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from conftest import (
    API_URL,
    BASE_URL,
    capturar_evidencia,
    establecer_fecha_input,
    iniciar_sesion,
    rellenar_formulario_cliente_completo,
    seleccionar_autocomplete,
)


def caso(caso_id, nombre, tipo="Funcional", criticidad="GRAVE", suite_origen="Regresión"):
    """Decorador para etiquetar cada prueba con su ID y metadatos del informe EFT."""
    def decorator(func):
        func.caso_id = caso_id
        func.caso_nombre = nombre
        func.caso_tipo = tipo
        func.criticidad = criticidad
        func.suite_origen = suite_origen
        return func
    return decorator


# ============================================================================
# 4.1 SUITE DE REGRESIÓN FUNCIONAL (Idéntica a deprecado + validación de nuevos campos)
# ============================================================================

@pytest.mark.funcional
@caso("CP-01", "Inicio de sesión válido con credenciales de administrador y rol JWT decodificado", "Funcional", "CRITICO", "Regresión")
def test_cp01_login_valido(driver):
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)
    bienvenida = wait.until(
        EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Bienvenido')]"))
    )
    texto_layout = driver.find_element(By.TAG_NAME, "body").text.lower()
    capturar_evidencia(driver, "CP-01_home_admin")
    assert "/home" in driver.current_url
    assert "admin" in bienvenida.text.lower()
    assert "administrador" in texto_layout


@pytest.mark.funcional
@caso("CP-02", "Rechazo de inicio de sesión con credenciales inválidas", "Funcional", "CRITICO", "Regresión")
def test_cp02_login_invalido(driver):
    driver.get(f"{BASE_URL}/login")
    wait = WebDriverWait(driver, 15)

    wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-nombre-usuario"]'))
    ).send_keys("usuario_inexistente")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-password"]').send_keys("clave_erronea")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="button-login"]').click()

    toast = wait.until(
        EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Credenciales inválidas')]"))
    )
    capturar_evidencia(driver, "CP-02_login_rechazado")
    assert toast.is_displayed()
    assert "/login" in driver.current_url


@pytest.mark.funcional
@caso("CP-03", "Registro de nuevo usuario y empresa en flujo de 2 pasos (validando Autocomplete Comuna/Región)", "Funcional", "GRAVE", "Regresión")
def test_cp03_registro_usuario_empresa(driver):
    sufijo = int(time.time())
    driver.get(f"{BASE_URL}/registro")
    wait = WebDriverWait(driver, 15)

    # Paso 1: Datos de usuario (validación Formik/Yup incorporada en v2.0)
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

    # Paso 2: Datos de empresa con los nuevos campos Autocomplete de Comuna y auto-selección de Región
    wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-registro-nombre-empresa"]'))
    ).send_keys(f"Empresa QA {sufijo}")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-registro-calle"]').send_keys("Av. Providencia 1234")
    seleccionar_autocomplete(driver, wait, "autocomplete-registro-comuna", "Providencia")

    # Comprobar nueva funcionalidad: al elegir comuna 'Providencia', se autoselecciona Región Metropolitana
    region_autocompletada = driver.find_element(
        By.CSS_SELECTOR, '[data-testid="autocomplete-registro-region"]'
    ).get_attribute("value")
    assert "Metropolitana" in region_autocompletada, "No se autoseleccionó la región a partir de la comuna"

    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-registro-telefono"]').send_keys("+56912345678")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-registro-correo-empresa"]').send_keys(
        f"contacto_{sufijo}@empresaqa.cl"
    )
    capturar_evidencia(driver, "CP-03_paso2_empresa")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="button-registro-crear-cuenta"]').click()

    wait.until(EC.url_contains("/login"))
    time.sleep(0.6)
    capturar_evidencia(driver, "EVI-3_CP-03_registro_exitoso")
    assert "/login" in driver.current_url


@pytest.mark.funcional
@caso("CP-04", "Creación y visualización de cliente validando los 23 campos obligatorios y formato RUT", "Funcional", "GRAVE", "Regresión")
def test_cp04_crear_y_listar_cliente(driver):
    sufijo = int(time.time())
    nombre_cliente = f"Cliente Selenium {sufijo}"
    correo_cliente = f"cliente_{sufijo}@prueba.cl"

    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)

    driver.get(f"{BASE_URL}/clientes/nuevo")
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-cliente-rut"]')))

    # Comprobación adicional EFT: intentar guardar vacío para verificar bloqueo de nuevos campos requeridos (Yup)
    boton_guardar = driver.find_element(By.CSS_SELECTOR, '[data-testid="button-cliente-guardar"]')
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton_guardar)
    boton_guardar.click()
    time.sleep(0.5)
    assert "/clientes/nuevo" in driver.current_url, "El formulario permitió guardar sin los 23 campos requeridos"
    capturar_evidencia(driver, "CP-04_validacion_campos_obligatorios")

    # Completar los 23 campos del nuevo formulario extendido y verificar creación
    rellenar_formulario_cliente_completo(driver, wait, nombre_cliente, correo_cliente, rut="123456785")
    capturar_evidencia(driver, "CP-04_formulario_cliente_23_campos")

    boton_guardar = driver.find_element(By.CSS_SELECTOR, '[data-testid="button-cliente-guardar"]')
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton_guardar)
    boton_guardar.click()

    wait.until(lambda d: d.current_url.rstrip("/").endswith("/clientes"))
    elemento = wait.until(
        EC.visibility_of_element_located((By.XPATH, f"//*[contains(text(), '{nombre_cliente}')]"))
    )
    time.sleep(0.5)
    capturar_evidencia(driver, "EVI-4_CP-04_cliente_creado_y_listado")
    assert elemento.is_displayed()


@pytest.mark.funcional
@caso("CP-05", "Validación de fechas incoherentes al crear contrato (fecha_fin < fecha_inicio)", "Funcional", "MODERADO", "Regresión")
def test_cp05_validacion_fechas_contrato(driver):
    """
    Re-test de regresión EFT: en deprecado FALLABA; en CodigoFuenteETA debe PASAR gracias
    a createContractSchema (Yup) que exige fecha_fin >= fecha_inicio.
    """
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)

    driver.get(f"{BASE_URL}/contratos/nuevo")
    combobox = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '[role="combobox"]')))
    time.sleep(0.8)
    combobox.click()

    opciones = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'li[role="option"]')))
    assert len(opciones) > 1, "No existen clientes disponibles para asociar al contrato"
    opciones[1].click()

    titulo = f"Contrato Fechas Invalidas {int(time.time())}"
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-titulo"]').send_keys(titulo)
    establecer_fecha_input(driver, "input-contrato-fecha-inicio", "2026-12-31")
    establecer_fecha_input(driver, "input-contrato-fecha-fin", "2026-01-01")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-descripcion"]').send_keys(
        "Verificación de regresión EFT: fechas invertidas bloqueadas por Yup"
    )

    boton_guardar = driver.find_element(By.CSS_SELECTOR, '[data-testid="button-contrato-guardar"]')
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton_guardar)
    boton_guardar.click()

    time.sleep(1.2)
    capturar_evidencia(driver, "EVI-5A_CP-05_fechas_invalidas_bloqueadas")
    assert "/contratos/nuevo" in driver.current_url, (
        "DEFECTO FUNCIONAL: El sistema permitió crear un contrato con fecha_fin anterior a fecha_inicio."
    )


@pytest.mark.funcional
@caso("CP-06", "Botón 'Editar cuenta' navega al perfil del usuario autenticado (integridad de sesión)", "Funcional", "GRAVE", "Regresión")
def test_cp06_editar_cuenta_usuario_autenticado(driver):
    """
    Re-test de regresión EFT: en deprecado FALLABA (abría admin ID 1); en CodigoFuenteETA
    debe PASAR tras corregirse Layout.jsx (user?.usuarioId) y AuthContext.jsx.
    """
    iniciar_sesion(driver, "editor", "editor")
    wait = WebDriverWait(driver, 15)

    wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="button-layout-editar-cuenta"]'))
    ).click()

    campo_nombre = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-usuario-nombre"]'))
    )
    wait.until(lambda d: campo_nombre.get_attribute("value") != "")
    time.sleep(0.5)
    capturar_evidencia(driver, "EVI-5B_CP-06_perfil_editor_correcto")

    usuario_cargado = campo_nombre.get_attribute("value")
    assert usuario_cargado == "editor", (
        f"DEFECTO FUNCIONAL/SEGURIDAD: Se esperaba cargar el perfil de 'editor', "
        f"pero se cargó '{usuario_cargado}' en URL {driver.current_url}."
    )


# ============================================================================
# 4.2 NUEVOS CASOS DE PRUEBA FUNCIONALES (Iteración EFT — Sección 4.2 Borrador)
# ============================================================================

@pytest.mark.funcional
@caso("CP-07", "RF-5.2 — Carga múltiple de documentos en contrato (<= 10s) y verificación de formatos permitidos", "Funcional / Integración", "MODERADO", "Nuevo EFT")
def test_cp07_carga_multiple_y_formatos_contrato(driver):
    """
    Valida RF-5.2 del ERS v2.0:
    1) Adjuntar múltiples archivos PDF válidos a un contrato en <= 10s y comprobar su persistencia.
    2) Verificar si el formulario soporta los 5 formatos del ERS v2.0 (PDF/DOC/PPT/JPG/PNG) o restringe solo a PDF.
    """
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)
    token_jwt = driver.execute_script("return localStorage.getItem('token');")
    headers = {"Authorization": f"Bearer {token_jwt}"}

    driver.get(f"{BASE_URL}/contratos/nuevo")
    combobox = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '[role="combobox"]')))
    time.sleep(0.8)
    combobox.click()
    opciones = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'li[role="option"]')))
    opciones[1].click()

    tmp_dir = Path(tempfile.gettempdir())
    pdf_1 = tmp_dir / "contrato_principal_eft.pdf"
    pdf_2 = tmp_dir / "anexo_financiero_eft.pdf"
    png_file = tmp_dir / "respaldo_firma_eft.png"
    pdf_1.write_bytes(b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n")
    pdf_2.write_bytes(b"%PDF-1.4\n2 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n")
    png_file.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")

    titulo = f"Contrato MultiArchivo EFT {int(time.time())}"
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-titulo"]').send_keys(titulo)
    establecer_fecha_input(driver, "input-contrato-fecha-inicio", "2026-12-01")
    establecer_fecha_input(driver, "input-contrato-fecha-fin", "2027-06-01")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-descripcion"]').send_keys(
        "Prueba RF-5.2 carga múltiple de archivos"
    )

    input_archivo = driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-archivo"]')

    # 1) Probar adjuntar 2 PDFs simultáneamente y medir tiempo E2E (<= 10s)
    t0 = time.perf_counter()
    input_archivo.send_keys(f"{pdf_1}\n{pdf_2}")
    time.sleep(0.4)
    capturar_evidencia(driver, "CP-07A_dos_pdfs_cargados")

    # 2) Probar adjuntar .png en input limpio para comprobar soporte de formatos ERS v2.0 (PDF/DOC/PPT/JPG/PNG)
    driver.execute_script("arguments[0].value = '';", input_archivo)
    input_archivo.send_keys(str(png_file))
    time.sleep(0.6)
    texto_ui_upload = driver.find_element(By.TAG_NAME, "body").text
    png_aceptado_en_ui = "respaldo_firma_eft.png" in texto_ui_upload and "no es un PDF válido" not in texto_ui_upload
    capturar_evidencia(driver, "CP-07_carga_multiple_archivos_ui")

    boton_guardar = driver.find_element(By.CSS_SELECTOR, '[data-testid="button-contrato-guardar"]')
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton_guardar)
    boton_guardar.click()

    wait.until(lambda d: d.current_url.rstrip("/").endswith("/contratos"))
    duracion_carga = time.perf_counter() - t0

    # Validar persistencia de los múltiples archivos en Backend
    resp_lista = requests.get(f"{API_URL}/contratos", headers=headers, timeout=10)
    contrato_creado = next((c for c in resp_lista.json() if c["titulo"] == titulo), None)
    assert contrato_creado is not None, "El contrato con carga múltiple no fue persistido"

    resp_files = requests.get(f"{API_URL}/contratos/{contrato_creado['id']}/files", headers=headers, timeout=10)
    archivos_guardados = resp_files.json()
    assert len(archivos_guardados) == 2 and duracion_carga <= 10.0, (
        f"Falló persistencia múltiple o umbral <=10s: guardados={len(archivos_guardados)}, tiempo={duracion_carga:.2f}s"
    )
    assert png_aceptado_en_ui, (
        f"INCUMPLIMIENTO PARCIAL RF-5.2: La carga múltiple de 2 PDFs funcionó y persistió en {duracion_carga:.2f}s (<=10s), "
        f"pero ContratoForm.jsx rechaza formatos PNG/JPG/DOC/PPT ('El archivo respaldo_firma_eft.png no es un PDF válido') requeridos por ERS v2.0."
    )


@pytest.mark.funcional
@caso("CP-08", "RF-5.4 — Cálculo automático de estado del contrato (Vencido, Próximo a vencer y Vigente)", "Funcional", "MODERADO", "Nuevo EFT")
def test_cp08_calculo_estado_contrato(driver):
    """
    Crea 3 contratos con fechas relativas a la fecha actual (pasado, +5 días, +90 días)
    y comprueba que la tabla de Contratos muestre 'Vencido', 'Vence en' y 'Vigente'.
    """
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)
    token_jwt = driver.execute_script("return localStorage.getItem('token');")
    headers = {"Authorization": f"Bearer {token_jwt}"}

    resp_clientes = requests.get(f"{API_URL}/clientes", headers=headers, timeout=10)
    cliente_id = resp_clientes.json()[0]["id"]

    hoy = date.today()
    sufijo = int(time.time())
    escenarios = [
        (f"Contrato Expirado EFT {sufijo}", hoy - timedelta(days=60), hoy - timedelta(days=10)),
        (f"Contrato Por Vencer EFT {sufijo}", hoy - timedelta(days=5), hoy + timedelta(days=5)),
        (f"Contrato Activo EFT {sufijo}", hoy, hoy + timedelta(days=90)),
    ]

    for titulo, f_ini, f_fin in escenarios:
        r = requests.post(
            f"{API_URL}/contratos",
            headers=headers,
            json={
                "cliente_id": cliente_id,
                "titulo": titulo,
                "descripcion": "Validación RF-5.4 estados de contrato",
                "fecha_inicio": f_ini.isoformat(),
                "fecha_fin": f_fin.isoformat(),
            },
            timeout=10,
        )
        assert r.status_code == 201, f"Error creando escenario {titulo}: {r.text}"

    driver.get(f"{BASE_URL}/contratos")
    wait.until(EC.visibility_of_element_located((By.XPATH, f"//*[contains(text(), 'Contrato Activo EFT {sufijo}')]")))
    time.sleep(0.8)
    capturar_evidencia(driver, "CP-08_estados_contrato_listado")

    texto_tabla = driver.find_element(By.TAG_NAME, "body").text
    assert "Vencido" in texto_tabla and "Vence en" in texto_tabla and "Vigente" in texto_tabla, (
        "DEFECTO RF-5.4: No se visualizaron simultáneamente los estados Vencido, Vence en X días y Vigente."
    )


@pytest.mark.funcional
@caso("CP-09", "Nueva funcionalidad 2.2 — Compartir contrato por enlace con contraseña y acceso autorizado", "Funcional", "GRAVE", "Nuevo EFT")
def test_cp09_compartir_documento_acceso_autorizado(driver):
    """
    Genera enlace compartido para un contrato con documento PDF adjunto, verifica acceso
    público en /contratos/compartido/:token con clave válida y visualización de metadatos y archivos.
    """
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)
    token_jwt = driver.execute_script("return localStorage.getItem('token');")
    headers = {"Authorization": f"Bearer {token_jwt}"}

    resp_clientes = requests.get(f"{API_URL}/clientes", headers=headers, timeout=10)
    cliente_id = resp_clientes.json()[0]["id"]

    titulo_share = f"Contrato Compartido QA {int(time.time())}"
    resp_crear = requests.post(
        f"{API_URL}/contratos",
        headers=headers,
        data={
            "cliente_id": str(cliente_id),
            "titulo": titulo_share,
            "descripcion": "Contrato compartido mediante enlace protegido",
            "fecha_inicio": "2026-12-01",
            "fecha_fin": "2027-12-01",
        },
        files=[("files", ("documento_confidencial.pdf", b"%PDF-1.4\n%confidencial\n%%EOF", "application/pdf"))],
        timeout=10,
    )
    assert resp_crear.status_code == 201
    contrato_id = resp_crear.json()["id"]

    clave_compartida = "AtlasShare2026!"
    resp_share = requests.post(
        f"{API_URL}/contratos/{contrato_id}/share",
        json={"password": clave_compartida},
        headers=headers,
        timeout=10,
    )
    assert resp_share.status_code == 200
    share_token = resp_share.json()["shareToken"]

    # Cerrar sesión local y abrir enlace público como tercero externo
    driver.execute_script("localStorage.clear();")
    driver.get(f"{BASE_URL}/contratos/compartido/{share_token}")

    campo_pass = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, 'input[type="password"]')))
    capturar_evidencia(driver, "CP-09_vista_login_contrato_compartido")
    campo_pass.send_keys(clave_compartida)
    driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]').click()

    wait.until(EC.visibility_of_element_located((By.XPATH, f"//*[contains(text(), '{titulo_share}')]")))
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'documento_confidencial.pdf')]")))
    time.sleep(0.5)
    capturar_evidencia(driver, "CP-09_contrato_compartido_autorizado")
    assert titulo_share in driver.find_element(By.TAG_NAME, "body").text
