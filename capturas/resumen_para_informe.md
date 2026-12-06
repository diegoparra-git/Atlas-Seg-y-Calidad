# Resumen de Ejecución Automatizada (Selenium + Requests + SCA + Librería OWASP ZAP) — EFT Atlas v2.0

- **Fecha de ejecución:** 2026-12-05 20:05:13
- **Entorno probado:** Frontend `http://localhost:3351` | Backend `http://localhost:4451` | ZAP Daemon `http://localhost:8090`

## 5.1 Resumen de ejecución y eficiencia (Iteración EFT)

| Métrica | Eva 3 (`deprecado`) | EFT (`CodigoFuenteETA` v2.0) |
|---|---|---|
| Casos de prueba diseñados | 14 | 23 |
| Casos ejecutados | 14 | 23 |
| Casos que pasaron (PASÓ) | 4 (28.6%) | 10 (43.5%) |
| Casos que fallaron / detectaron defecto (FALLÓ) | 10 (71.4%) | 13 (56.5%) |
| Bloqueados / Sin ejecutar | 0 | 0 |
| Tiempo total automatizado | 113.26 s (1.89 min) | 102.44 s (1.71 min) |
| Tiempo estimado ejecución manual (3 min/caso) | 2520 s (42.0 min) | 4140 s (69.0 min) |
| **Reducción de tiempo con automatización** | **95.5%** | **97.5%** |

## 5.2 Detalle de ejecución caso a caso

| CASO | SUITE | TIPO DE PRUEBA | DESCRIPCIÓN | RESULTADO | DURACIÓN | EVIDENCIA | FECHA |
|---|---|---|---|---|---|---|---|
| CP-01 | Regresión | Funcional | Inicio de sesión válido con credenciales de administrador y rol JWT decodificado | **PASÓ** | 1.8 s | `capturas/CP-01_PASÓ.png` | 2026-12-05 20:02:36 |
| CP-02 | Regresión | Funcional | Rechazo de inicio de sesión con credenciales inválidas | **PASÓ** | 1.55 s | `capturas/CP-02_PASÓ.png` | 2026-12-05 20:02:41 |
| CP-03 | Regresión | Funcional | Registro de nuevo usuario y empresa en flujo de 2 pasos (validando Autocomplete Comuna/Región) | **PASÓ** | 3.69 s | `capturas/CP-03_PASÓ.png` | 2026-12-05 20:02:47 |
| CP-04 | Regresión | Funcional | Creación y visualización de cliente validando los 23 campos obligatorios y formato RUT | **PASÓ** | 13.57 s | `capturas/CP-04_PASÓ.png` | 2026-12-05 20:03:03 |
| CP-05 | Regresión | Funcional | Validación de fechas incoherentes al crear contrato (fecha_fin < fecha_inicio) | **PASÓ** | 5.04 s | `capturas/CP-05_PASÓ.png` | 2026-12-05 20:03:11 |
| CP-06 | Regresión | Funcional | Botón 'Editar cuenta' navega al perfil del usuario autenticado (integridad de sesión) | **PASÓ** | 2.18 s | `capturas/CP-06_PASÓ.png` | 2026-12-05 20:03:16 |
| CP-07 | Nuevo EFT | Funcional / Integración | RF-5.2 — Carga múltiple de documentos en contrato (<= 10s) y verificación de formatos permitidos | **FALLÓ** | 5.2 s | `capturas/CP-07_FALLÓ.png` | 2026-12-05 20:03:24 |
| CP-08 | Nuevo EFT | Funcional | RF-5.4 — Cálculo automático de estado del contrato (Vencido, Próximo a vencer y Vigente) | **PASÓ** | 2.64 s | `capturas/CP-08_PASÓ.png` | 2026-12-05 20:03:30 |
| CP-09 | Nuevo EFT | Funcional | Nueva funcionalidad 2.2 — Compartir contrato por enlace con contraseña y acceso autorizado | **PASÓ** | 2.36 s | `capturas/CP-09_PASÓ.png` | 2026-12-05 20:03:35 |
| REND-01 | Regresión | No Funcional - Rendimiento | Tiempo de respuesta de Login y carga de métricas en Home (< 2s) y API (< 300ms) | **PASÓ** | 1.55 s | `capturas/REND-01_PASÓ.png` | 2026-12-05 20:03:39 |
| REND-02 | Regresión | No Funcional - Rendimiento | Tiempo de carga del módulo de listado de Clientes (< 2s UI y < 300ms API) | **PASÓ** | 2.04 s | `capturas/REND-02_PASÓ.png` | 2026-12-05 20:03:44 |
| USAB-01 | Regresión | No Funcional - Usabilidad | Adaptabilidad responsiva en dispositivo móvil (375x812) sin desbordamiento horizontal | **FALLÓ** | 2.44 s | `capturas/USAB-01_FALLÓ.png` | 2026-12-05 20:03:50 |
| COMP-01 | Nuevo EFT | No Funcional - Compatibilidad | NFR-COMPAT-1/2 — Compatibilidad cross-browser (Chrome + Edge) y resoluciones Tablet/Móvil | **FALLÓ** | 7.97 s | `capturas/COMP-01_FALLÓ.png` | 2026-12-05 20:04:00 |
| SEG-01 | Regresión | Seguridad - OWASP A01 | Control de acceso RBAC: usuario 'editor' no debe acceder a gestión de Usuarios | **FALLÓ** | 3.75 s | `capturas/SEG-01_FALLÓ.png` | 2026-12-05 20:04:07 |
| SEG-02 | Regresión | Seguridad - OWASP A07 | Limpieza completa de sesión y almacenamiento seguro de JWT al hacer Logout | **FALLÓ** | 2.07 s | `capturas/SEG-02_FALLÓ.png` | 2026-12-05 20:04:12 |
| SEG-03 | Regresión | Seguridad - OWASP A01 | Protección de rutas privadas en Frontend y endpoints críticos en Backend sin JWT | **FALLÓ** | 1.24 s | `capturas/SEG-03_FALLÓ.png` | 2026-12-05 20:04:16 |
| SEG-04 | Regresión | Seguridad - OWASP A03 | Prevención de inyección XSS almacenada en formulario extendido de Clientes | **FALLÓ** | 12.64 s | `capturas/SEG-04_FALLÓ.png` | 2026-12-05 20:04:32 |
| SEG-05 | Regresión Ajustada | Seguridad - OWASP A04 | RF-5.2 / NFR-SEG-5 — Rechazo de formatos peligrosos (.html, .js y extensión falsificada) | **FALLÓ** | 2.38 s | `capturas/SEG-05_FALLÓ.png` | 2026-12-05 20:04:37 |
| SEG-08 | Nuevo EFT | Seguridad - OWASP A07 | RF-1.3 — Bloqueo temporal por fuerza bruta tras 5 intentos fallidos de login | **FALLÓ** | 1.72 s | `capturas/SEG-08_FALLÓ.png` | 2026-12-05 20:04:41 |
| SEG-09 | Nuevo EFT | Seguridad - OWASP A02/A04 | Seguridad en Compartir Contrato: rechazo 401/403 a no autorizados y auditoría de credenciales | **FALLÓ** | 1.9 s | `capturas/SEG-09_FALLÓ.png` | 2026-12-05 20:04:46 |
| SCA-01 | Nuevo EFT | Seguridad SCA - OWASP A06 | NFR-SEG / OWASP A06 — Auditoría SCA de dependencias vulnerables (npm audit Backend y Frontend) | **FALLÓ** | 5.72 s | `capturas/npm_audit_backend.json, capturas/npm_audit_frontend.json` | 2026-12-05 20:04:54 |
| ZAP-01 | Regresión DAST | Seguridad DAST - OWASP ZAP | Escaneo DAST Spider + Pasivo en Frontend Atlas-ET vía librería zaproxy | **FALLÓ** | 16.06 s | `capturas/zap_libreria_frontend.html` | 2026-12-05 20:05:10 |
| ZAP-02 | Regresión DAST | Seguridad DAST - OWASP ZAP | Auditoría DAST de API OpenAPI v2.0 Backend Atlas-ET vía librería zaproxy | **FALLÓ** | 2.93 s | `capturas/zap_libreria_api.html` | 2026-12-05 20:05:13 |

## 5.3 Incidentes y vulnerabilidades detectadas en la iteración EFT

| CASO | SUITE | TIPO | DESCRIPCIÓN DEL HALLAZGO | CRITICIDAD |
|---|---|---|---|---|
| CP-07 | Nuevo EFT | Funcional / Integración | INCUMPLIMIENTO PARCIAL RF-5.2: La carga múltiple de 2 PDFs funcionó y persistió en 1.79s (<=10s), pero ContratoForm.jsx rechaza formatos PNG/JPG/DOC/PPT ('El archivo respaldo_firma_eft.png no es un PDF válido') requeridos por ERS v2.0. | **MODERADO** |
| USAB-01 | Regresión | No Funcional - Usabilidad | DEFECTO DE USABILIDAD MÓVIL PERSISTENTE: En viewport 375px, el Drawer permanente sigue fijo en 240px (64% de la pantalla) y scrollWidth=375px. | **MODERADO** |
| COMP-01 | Nuevo EFT | No Funcional - Compatibilidad | INCUMPLIMIENTO PARCIAL NFR-COMPAT-2: Desktop (Chrome/Edge) y Tablet (737px) operan sin cortes, pero en vista móvil Edge el Drawer permanente consume 50% del ancho útil. | **MODERADO** |
| SEG-01 | Regresión | Seguridad - OWASP A01 | VULNERABILIDAD PERSISTENTE PARCIAL (OWASP A01): Se bloqueó editar otros perfiles (RequireAdminOrOwnUser=True), pero en App.jsx se quitó <RequireAdmin> de /usuarios, permitiendo al 'editor' listar todos los usuarios e invitar/ver correos. | **CRITICO** |
| SEG-02 | Regresión | Seguridad - OWASP A07 | VULNERABILIDAD PARCIALMENTE CORREGIDA (OWASP A07): Se eliminó el residuo 'role' tras logout (role=None), pero el JWT sigue expuesto en localStorage (vulnerable a robo vía XSS). | **GRAVE** |
| SEG-03 | Regresión | Seguridad - OWASP A01 | VULNERABILIDAD PARCIALMENTE CORREGIDA (OWASP A01): /auditoria (401) y /usuarios/1 (401) ahora exigen JWT, pero siguen públicos sin token: /empresas (HTTP 200), /contratos/1 (HTTP 200). | **CRITICO** |
| SEG-04 | Regresión | Seguridad - OWASP A03 | DEFECTO PERSISTENTE (OWASP A03): React escapa la ejecución en DOM, pero el nuevo clienteSchema (Yup) en backend sigue aceptando y persistiendo etiquetas HTML/JS sin sanitizar en PostgreSQL. | **MODERADO** |
| SEG-05 | Regresión Ajustada | Seguridad - OWASP A04 | VULNERABILIDAD GRAVE PERSISTENTE (OWASP A04 / NFR-SEG-5): Aunque el frontend bloquea .html, el backend (Multer sin fileFilter ni validación de magic bytes) aceptó y almacenó exploit.html, backdoor.js y falso_contrato.pdf (HTTP 201). | **GRAVE** |
| SEG-08 | Nuevo EFT | Seguridad - OWASP A07 | INCUMPLIMIENTO RF-1.3 / OWASP A07 (Identification and Authentication Failures): Tras 7 logins fallidos seguidos sobre 'admin', el servidor respondió [401, 401, 401, 401, 401, 401] sin aplicar bloqueo temporal de 15 min ni rate-limiting (HTTP 429). | **ALTO / GRAVE** |
| SEG-09 | Nuevo EFT | Seguridad - OWASP A02/A04 | NUEVA VULNERABILIDAD GRAVE (OWASP A02 / A04 / Ley 21.719): Aunque valida 401/403, el módulo de contratos compartidos almacena share_password_hash en texto plano en BD y transmite la contraseña en la URL (?password=...) en GET /public/contratos/:token/files y /file/:fileId. | **GRAVE** |
| SCA-01 | Nuevo EFT | Seguridad SCA - OWASP A06 | VULNERABILIDADES SCA DETECTADAS (OWASP A06 - Vulnerable and Outdated Components): BACKEND=10 (Critical:1, High:7, Moderate:2, Low:0) | FRONTEND=25 (Critical:1, High:17, Moderate:6, Low:1). | **GRAVE** |
| ZAP-01 | Regresión DAST | Seguridad DAST - OWASP ZAP | HALLAZGOS DAST FRONTEND PERSISTENTES (16 instancias High/Medium vía librería ZAP): Content Security Policy (CSP) Header Not Set [Medium], Missing Anti-clickjacking Header [Medium], Sub Resource Integrity Attribute Missing [Medium]. | **MODERADO** |
| ZAP-02 | Regresión DAST | Seguridad DAST - OWASP ZAP | HALLAZGOS DAST API PERSISTENTES (1 instancias High/Medium vía librería ZAP): Cross-Domain Misconfiguration [Medium]. | **MODERADO** |
