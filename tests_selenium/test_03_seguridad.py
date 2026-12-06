import json
import subprocess
import tempfile
import time
from pathlib import Path

import pytest
import requests
from selenium.common.exceptions import UnexpectedAlertPresentException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from conftest import (
    API_URL,
    BASE_URL,
    CAPTURAS_DIR,
    PROJECT_ROOT,
    capturar_evidencia,
    iniciar_sesion,
    rellenar_formulario_cliente_completo,
)
from test_01_funcionales import caso


# ============================================================================
# 4.1 SUITE DE REGRESIÓN DE SEGURIDAD (Idéntica a deprecado + ajustes ERS v2.0)
# ============================================================================

@pytest.mark.seguridad
@caso("SEG-01", "Control de acceso RBAC: usuario 'editor' no debe acceder a gestión de Usuarios", "Seguridad - OWASP A01", "CRITICO", "Regresión")
def test_seg01_escalada_privilegios_editor(driver):
    """
    Re-test EFT: verifica si el rol 'editor' aún visualiza y accede al módulo /usuarios,
    y comprueba adicionalmente el nuevo guard RequireAdminOrOwnUser en /usuarios/1/editar.
    """
    iniciar_sesion(driver, "editor", "editor")
    wait = WebDriverWait(driver, 15)
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Bienvenido')]")))

    menu_usuarios = driver.find_elements(By.CSS_SELECTOR, '[data-testid="link-nav-usuarios"]')
    driver.get(f"{BASE_URL}/usuarios")
    time.sleep(1.2)
    capturar_evidencia(driver, "EVI-7_SEG-01_editor_en_usuarios")
    texto_usuarios = driver.find_element(By.TAG_NAME, "body").text

    # Comprobación adicional del cambio realizado en RoleGuard.jsx (RequireAdminOrOwnUser)
    driver.get(f"{BASE_URL}/usuarios/1/editar")
    time.sleep(0.8)
    capturar_evidencia(driver, "SEG-01B_bloqueo_edicion_admin_por_editor")
    bloquea_edicion_ajena = "No autorizado" in driver.find_element(By.TAG_NAME, "body").text

    assert len(menu_usuarios) == 0 and "No autorizado" in texto_usuarios, (
        f"VULNERABILIDAD PERSISTENTE PARCIAL (OWASP A01): Se bloqueó editar otros perfiles "
        f"(RequireAdminOrOwnUser={bloquea_edicion_ajena}), pero en App.jsx se quitó <RequireAdmin> de /usuarios, "
        f"permitiendo al 'editor' listar todos los usuarios e invitar/ver correos."
    )


@pytest.mark.seguridad
@caso("SEG-02", "Limpieza completa de sesión y almacenamiento seguro de JWT al hacer Logout", "Seguridad - OWASP A07", "GRAVE", "Regresión")
def test_seg02_limpieza_sesion_localstorage(driver):
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Bienvenido')]")))

    token_en_ls = driver.execute_script("return localStorage.getItem('token');")

    driver.find_element(By.CSS_SELECTOR, '[data-testid="button-layout-logout"]').click()
    wait.until(EC.url_contains("/login"))
    time.sleep(0.5)

    role_residual = driver.execute_script("return localStorage.getItem('role');")
    user_residual = driver.execute_script("return localStorage.getItem('user');")
    token_post_logout = driver.execute_script("return localStorage.getItem('token');")
    capturar_evidencia(driver, "SEG-02_post_logout")

    assert token_post_logout is None and user_residual is None
    assert token_en_ls is None and role_residual is None, (
        f"VULNERABILIDAD PARCIALMENTE CORREGIDA (OWASP A07): Se eliminó el residuo 'role' tras logout "
        f"(role={role_residual}), pero el JWT sigue expuesto en localStorage (vulnerable a robo vía XSS)."
    )


@pytest.mark.seguridad
@caso("SEG-03", "Protección de rutas privadas en Frontend y endpoints críticos en Backend sin JWT", "Seguridad - OWASP A01", "CRITICO", "Regresión")
def test_seg03_acceso_no_autenticado_api_y_rutas(driver):
    driver.get(f"{BASE_URL}/auditoria")
    WebDriverWait(driver, 10).until(EC.url_contains("/login"))
    capturar_evidencia(driver, "SEG-03_redireccion_frontend")

    endpoints_sin_auth = ["/auditoria", "/empresas", "/usuarios/1", "/contratos/1"]
    resultados_ep = {}
    expuestos = []
    for ep in endpoints_sin_auth:
        resp = requests.get(f"{API_URL}{ep}", timeout=10)
        resultados_ep[ep] = resp.status_code
        if resp.status_code == 200:
            expuestos.append(f"{ep} (HTTP {resp.status_code})")

    assert len(expuestos) == 0, (
        f"VULNERABILIDAD PARCIALMENTE CORREGIDA (OWASP A01): /auditoria ({resultados_ep['/auditoria']}) y "
        f"/usuarios/1 ({resultados_ep['/usuarios/1']}) ahora exigen JWT, pero siguen públicos sin token: {', '.join(expuestos)}."
    )


@pytest.mark.seguridad
@caso("SEG-04", "Prevención de inyección XSS almacenada en formulario extendido de Clientes", "Seguridad - OWASP A03", "MODERADO", "Regresión")
def test_seg04_prueba_xss_clientes(driver):
    payload_xss = "<img src=x onerror=alert('XSS_ATLAS')>"
    correo = f"xss_{int(time.time())}@test.cl"

    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)

    driver.get(f"{BASE_URL}/clientes/nuevo")
    rellenar_formulario_cliente_completo(driver, wait, payload_xss, correo)

    boton_guardar = driver.find_element(By.CSS_SELECTOR, '[data-testid="button-cliente-guardar"]')
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton_guardar)
    boton_guardar.click()

    alerta_ejecutada = False
    try:
        wait.until(lambda d: d.current_url.rstrip("/").endswith("/clientes"))
        wait.until(
            EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Gestión de Clientes')]"))
        )
        time.sleep(1.0)
    except UnexpectedAlertPresentException:
        alerta_ejecutada = True
        driver.switch_to.alert.accept()

    capturar_evidencia(driver, "EVI-8A_SEG-04_resultado_xss")
    assert not alerta_ejecutada, "VULNERABILIDAD CRÍTICA: Se ejecutó código JavaScript (XSS)."

    contenido_tabla = driver.find_element(By.TAG_NAME, "body").text
    assert payload_xss not in contenido_tabla, (
        "DEFECTO PERSISTENTE (OWASP A03): React escapa la ejecución en DOM, pero el nuevo clienteSchema (Yup) "
        "en backend sigue aceptando y persistiendo etiquetas HTML/JS sin sanitizar en PostgreSQL."
    )


@pytest.mark.seguridad
@caso("SEG-05", "RF-5.2 / NFR-SEG-5 — Rechazo de formatos peligrosos (.html, .js y extensión falsificada)", "Seguridad - OWASP A04", "GRAVE", "Regresión Ajustada")
def test_seg05_carga_archivo_no_pdf_contrato(driver):
    """
    SEG-05 ajustado al ERS v2.0 (Sección 4.2 borrador):
    Verifica el rechazo de archivos .html, .js y archivos maliciosos renombrados a .pdf con
    cabecera inválida tanto en Frontend como directamente en la API Backend (POST /contratos).
    """
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)
    token_jwt = driver.execute_script("return localStorage.getItem('token');")
    headers = {"Authorization": f"Bearer {token_jwt}"}

    driver.get(f"{BASE_URL}/contratos/nuevo")
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="input-contrato-archivo"]')))

    archivo_html = Path(tempfile.gettempdir()) / "payload_no_pdf.html"
    archivo_html.write_text("<html><body><script>alert('no-pdf')</script></body></html>", encoding="utf-8")

    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-contrato-archivo"]').send_keys(str(archivo_html))
    time.sleep(0.8)
    capturar_evidencia(driver, "EVI-8B_SEG-05_bloqueo_frontend_html")

    # Prueba de seguridad en Backend: intentar subir .html, .js y .pdf con firma falsa vía API
    resp_clientes = requests.get(f"{API_URL}/clientes", headers=headers, timeout=10)
    cliente_id = resp_clientes.json()[0]["id"]

    archivos_peligrosos = [
        ("files", ("exploit.html", b"<html><script>alert('xss')</script></html>", "text/html")),
        ("files", ("backdoor.js", b"require('child_process').exec('id');", "application/javascript")),
        ("files", ("falso_contrato.pdf", b"MZ\x90\x00_CABECERA_EJECUTABLE_NO_PDF", "application/pdf")),
    ]
    resp_api = requests.post(
        f"{API_URL}/contratos",
        headers=headers,
        data={
            "cliente_id": str(cliente_id),
            "titulo": f"Contrato Auditoria Upload {int(time.time())}",
            "descripcion": "Prueba NFR-SEG-5 validación MIME y magic bytes",
            "fecha_inicio": "2026-12-01",
            "fecha_fin": "2027-01-31",
        },
        files=archivos_peligrosos,
        timeout=10,
    )

    assert resp_api.status_code in (400, 415, 422), (
        f"VULNERABILIDAD GRAVE PERSISTENTE (OWASP A04 / NFR-SEG-5): Aunque el frontend bloquea .html, "
        f"el backend (Multer sin fileFilter ni validación de magic bytes) aceptó y almacenó exploit.html, "
        f"backdoor.js y falso_contrato.pdf (HTTP {resp_api.status_code})."
    )


# ============================================================================
# 4.2 NUEVOS CASOS DE SEGURIDAD Y SCA (Iteración EFT — Sección 4.2 Borrador)
# ============================================================================

@pytest.mark.seguridad
@caso("SEG-08", "RF-1.3 — Bloqueo temporal por fuerza bruta tras 5 intentos fallidos de login", "Seguridad - OWASP A07", "ALTO / GRAVE", "Nuevo EFT")
def test_seg08_bloqueo_fuerza_bruta_login(driver):
    """
    Envía 6 intentos de inicio de sesión fallidos consecutivos contra la cuenta 'admin'
    y comprueba si el sistema aplica bloqueo temporal de 15 minutos (HTTP 429 / HTTP 423 o alerta UI).
    """
    codigos_http = []
    for intento in range(1, 7):
        r = requests.post(
            f"{API_URL}/autenticacion/login",
            json={"nombre_usuario": "admin", "password": f"IntentoFallido_{intento}"},
            timeout=10,
        )
        codigos_http.append(r.status_code)

    # Verificar también desde la UI en el 7º intento para capturar evidencia visual
    driver.get(f"{BASE_URL}/login")
    wait = WebDriverWait(driver, 15)
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-nombre-usuario"]'))).send_keys("admin")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-password"]').send_keys("IntentoFallido_UI_7")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="button-login"]').click()
    time.sleep(0.8)
    capturar_evidencia(driver, "SEG-08_intento_fuerza_bruta_sin_bloqueo")

    texto_ui = driver.find_element(By.TAG_NAME, "body").text.lower()
    bloqueado = (429 in codigos_http) or (423 in codigos_http) or ("bloquead" in texto_ui)

    assert bloqueado, (
        f"INCUMPLIMIENTO RF-1.3 / OWASP A07 (Identification and Authentication Failures): "
        f"Tras 7 logins fallidos seguidos sobre 'admin', el servidor respondió {codigos_http} sin aplicar "
        f"bloqueo temporal de 15 min ni rate-limiting (HTTP 429)."
    )


@pytest.mark.seguridad
@caso("SEG-09", "Seguridad en Compartir Contrato: rechazo 401/403 a no autorizados y auditoría de credenciales", "Seguridad - OWASP A02/A04", "GRAVE", "Nuevo EFT")
def test_seg09_seguridad_compartir_contrato(driver):
    """
    Verifica en la nueva funcionalidad /public/contratos/:token:
    1) Acceso con clave errónea devuelve HTTP 401 y enlace revocado devuelve HTTP 403.
    2) Audita si la contraseña se protege adecuadamente o se expone en texto plano / query string GET.
    """
    iniciar_sesion(driver, "admin", "admin")
    wait = WebDriverWait(driver, 15)
    token_jwt = driver.execute_script("return localStorage.getItem('token');")
    headers = {"Authorization": f"Bearer {token_jwt}"}

    resp_contratos = requests.get(f"{API_URL}/contratos", headers=headers, timeout=10)
    contrato_id = resp_contratos.json()[0]["id"]

    clave_real = "SeguridadEFT2026"
    resp_share = requests.post(
        f"{API_URL}/contratos/{contrato_id}/share",
        json={"password": clave_real},
        headers=headers,
        timeout=10,
    )
    share_token = resp_share.json()["shareToken"]

    # 1) Validar rechazo 401 ante usuario sin clave correcta en UI y API
    driver.execute_script("localStorage.clear();")
    driver.get(f"{BASE_URL}/contratos/compartido/{share_token}")
    campo_pass = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, 'input[type="password"]')))
    campo_pass.send_keys("ClaveInvalidaNoInvitado")
    driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]').click()
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'incorrecta')]")))
    capturar_evidencia(driver, "SEG-09_rechazo_401_contrato_compartido")

    r_401 = requests.post(f"{API_URL}/public/contratos/{share_token}/verify", json={"password": "mal"}, timeout=10)
    assert r_401.status_code == 401, f"Se esperaba HTTP 401 y se obtuvo {r_401.status_code}"

    # 2) Auditar exposición de contraseña en URL query parameter (?password=...)
    r_query_leak = requests.get(
        f"{API_URL}/public/contratos/{share_token}/files",
        params={"password": clave_real},
        timeout=10,
    )

    # 3) Revocar enlace y confirmar HTTP 403 (Enlace desactivado)
    requests.delete(f"{API_URL}/contratos/{contrato_id}/share", headers=headers, timeout=10)
    r_403 = requests.post(
        f"{API_URL}/public/contratos/{share_token}/verify",
        json={"password": clave_real},
        timeout=10,
    )
    assert r_403.status_code in (403, 404)

    assert r_query_leak.status_code != 200, (
        "NUEVA VULNERABILIDAD GRAVE (OWASP A02 / A04 / Ley 21.719): Aunque valida 401/403, "
        "el módulo de contratos compartidos almacena share_password_hash en texto plano en BD y transmite "
        "la contraseña en la URL (?password=...) en GET /public/contratos/:token/files y /file/:fileId."
    )


@pytest.mark.seguridad
@caso("SCA-01", "NFR-SEG / OWASP A06 — Auditoría SCA de dependencias vulnerables (npm audit Backend y Frontend)", "Seguridad SCA - OWASP A06", "GRAVE", "Nuevo EFT")
def test_sca01_auditoria_dependencias_npm(request):
    """
    Ejecuta `npm audit --json` sobre BACKEND y FRONTEND de CodigoFuenteETA, guarda los reportes
    completos en /capturas y verifica la ausencia de CVEs High/Critical/Moderate.
    """
    resumen_modulos = {}
    for modulo in ("BACKEND", "FRONTEND"):
        ruta_mod = PROJECT_ROOT / modulo
        proc = subprocess.run(
            ["cmd", "/c", "npm", "audit", "--json"],
            cwd=str(ruta_mod),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        salida_json = proc.stdout.strip() or "{}"
        archivo_destino = CAPTURAS_DIR / f"npm_audit_{modulo.lower()}.json"
        archivo_destino.write_text(salida_json, encoding="utf-8")

        datos = json.loads(salida_json)
        vulns = datos.get("metadata", {}).get("vulnerabilities", {})
        resumen_modulos[modulo] = {
            "critical": vulns.get("critical", 0),
            "high": vulns.get("high", 0),
            "moderate": vulns.get("moderate", 0),
            "low": vulns.get("low", 0),
            "total": vulns.get("total", 0),
        }

    request.node._evidencia_custom = "capturas/npm_audit_backend.json, capturas/npm_audit_frontend.json"
    b = resumen_modulos["BACKEND"]
    f = resumen_modulos["FRONTEND"]
    total_riesgo = b["critical"] + b["high"] + b["moderate"] + f["critical"] + f["high"] + f["moderate"]

    assert total_riesgo == 0, (
        f"VULNERABILIDADES SCA DETECTADAS (OWASP A06 - Vulnerable and Outdated Components): "
        f"BACKEND={b['total']} (Critical:{b['critical']}, High:{b['high']}, Moderate:{b['moderate']}, Low:{b['low']}) | "
        f"FRONTEND={f['total']} (Critical:{f['critical']}, High:{f['high']}, Moderate:{f['moderate']}, Low:{f['low']})."
    )
