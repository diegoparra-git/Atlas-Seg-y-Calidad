# Contenido Técnico y Resultados de Ejecución para Completar el Informe EFT — Sistema de Gestión Atlas v2.0 (`CodigoFuenteETA`)

> [!IMPORTANT]
> Todas las capturas PNG sin recortes, reportes HTML (`reporte_selenium.html`, `zap_frontend.html`, `zap_api.html`, `zap_libreria_*.html`), auditorías JSON (`npm_audit_*.json`, `benchmark_api_crud.json`, `resultados_ejecucion.json`) y tablas Markdown quedaron consolidadas en la carpeta raíz solicitada: [capturas](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas).

---

## 1. Introducción y Contexto de Cambios en Atlas v2.0 (Para Sección 1 — Pág. 3)

### 1.1 Resumen técnico de modificaciones verificadas en `CodigoFuenteETA`
Al auditar por hash criptográfico SHA-256 el repositorio anterior (`deprecado/Atlas-Seg-y-Calidad`, Eva 3) frente a la versión entregada para el Examen Transversal (`CodigoFuenteETA`, v2.0), se constataron **39 archivos modificados y 15 archivos nuevos**:

| Capa / Componente | Versión Eva 3 (`deprecado`) | Versión EFT v2.0 (`CodigoFuenteETA`) | Cambios Técnicos Identificados |
|---|---|---|---|
| **Infraestructura Docker** | Proyecto `atlas` (`:3350`, `:4450`, `:15432`) | Proyecto `atlas-et` (`:3351`, `:4451`, `:15433`) | Nuevos contenedores `atlas-frontend-et`, `atlas-backend-et` y `atlas-postgres-et` sobre `atlas-network`, añadiendo variable `FRONTEND_URL`. |
| **Frontend SPA** | React 19.1.1, MUI 7.3.4, Vite 7, Axios 1.13.1 | + `formik` 2.4.9, `yup` 1.7.1, `react-dropzone` 14.3.8, `@fdograph/rut-utilities` 1.4.0 | Nuevos esquemas de validación cliente, `Autocomplete` de comunas/regiones/bancos/giros ([utils.js](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/FRONTEND/src/lib/utils.js)), ficha de cliente de 23 campos, estados visuales de contratos y nueva vista pública [ContratoCompartido.jsx](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/FRONTEND/src/pages/contratos/ContratoCompartido.jsx). |
| **Backend API REST** | Node.js 18 + Express 4.19.2, `pg` 8.12.0, `multer` 1.4.5-lts.1, `jsonwebtoken` 9.0.2 | + `yup` 1.7.1, middleware [validate.js](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/BACKEND/src/middleware/validate.js) y ruta [public-contracts.js](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/BACKEND/src/routes/public-contracts.js) | Eliminación de latencia artificial `delay(4000)`, incorporación de `rolId`/`rolNombre` en JWT, validación `fecha_fin >= fecha_inicio`, protección JWT en `/auditoria` y `/usuarios`, carga múltiple `upload.array("files", 10)` y endpoints `/contratos/:id/share` + `/public/contratos/:token`. |
| **Base de Datos** | PostgreSQL 15 Alpine (tablas base) | PostgreSQL 15 Alpine (esquema extendido en [init.sql](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/BACKEND/sql/init.sql)) | Columnas `share_token`, `share_password_hash`, `share_enabled` e índice `idx_contratos_share_token` en `contratos`; columna `nombre_archivo` en `documentos_contrato`. |

---

## 2. Clasificación y Verificación de Requerimientos (Para Sección 2 — Pág. 4)

| Código ERS v2.0 | Categoría | Descripción del Requerimiento | Estado Verificado en EFT v2.0 | Caso Asociado |
|---|---|---|---|---|
| **RF-1.1 / RF-1.2** | Funcional | Autenticación JWT con rol real (`administrador`/`editor`) y registro en 2 pasos con comuna/región. | **Cumple** | `CP-01`, `CP-02`, `CP-03` |
| **RF-1.3** | Funcional / Seguridad | Bloqueo temporal de cuenta (15 min / HTTP 429) tras 5 intentos fallidos consecutivos. | **No Cumple** (responde HTTP 401 indefinidamente) | `SEG-08` |
| **RF-2.1 / RF-2.2** | Funcional | Gestión de usuarios por empresa y edición del propio perfil autenticado (`Editar cuenta`). | **Cumple funcionalmente / Falla RBAC listado** | `CP-06`, `SEG-01` |
| **RF-3.1 a RF-4.4** | Funcional | CRUD integral de Clientes con 23 atributos obligatorios (identificación, representante, contacto y datos bancarios). | **Cumple funcionalmente** | `CP-04` |
| **RF-5.1 / RB-2** | Funcional / Regla Negocio | Creación de contratos validando coherencia temporal (`fecha_fin >= fecha_inicio`). | **Cumple (Corregido en v2.0)** | `CP-05` |
| **RF-5.2** | Funcional | Carga múltiple de hasta 10 documentos por contrato (`<= 10 s`) en formatos PDF/DOC/PPT/JPG/PNG. | **Cumple Parcial** (multi-PDF en `1.79 s`, pero UI bloquea PNG/JPG/DOC/PPT) | `CP-07` |
| **RF-5.4** | Funcional | Cálculo automático de estado de vigencia (`Vencido`, `Vence en X días`, `Vigente`). | **Cumple** | `CP-08` |
| **RF-5.5 (Nuevo 2.2)** | Funcional | Compartir contrato con terceros mediante enlace único y contraseña de verificación. | **Cumple funcionalmente / Con brecha criptográfica** | `CP-09`, `SEG-09` |
| **RF-6.1** | Funcional | Trazabilidad en módulo de Auditoría filtrada por empresa autenticada. | **Cumple (Corregido en v2.0)** | `SEG-03` |
| **NFR-PERF-1..3** | No Funcional (Rendimiento) | Carga de Home y vistas `< 2.0 s`; operaciones API CRUD `< 300 ms`. | **Cumple (Corregido: 8.7–12.4 ms API / ~0.8–1.5 s UI)** | `REND-01`, `REND-02` |
| **NFR-USAB-1..4** | No Funcional (Usabilidad) | Diseño responsivo sin solapamientos en móvil (`375x812`) apto para adultos mayores. | **No Cumple** (Drawer permanente fijo de `240 px` = `64%` del ancho móvil) | `USAB-01` |
| **NFR-COMPAT-1..2** | No Funcional (Compatibilidad) | Operación consistente en Chrome/Edge y viewports Desktop, Tablet y Móvil. | **Cumple Parcial** (OK Desktop/Tablet en Chrome y Edge; falla móvil) | `COMP-01` |
| **NFR-SEG-1..9** | Seguridad / Normativo | RBAC estricto, JWT HttpOnly, endpoints protegidos, sanitización XSS, validación MIME/magic bytes, cabeceras HTTP y dependencias sin CVEs. | **Cumple Parcial** (persisten brechas OWASP A01, A02, A03, A04, A05, A06, A07) | `SEG-01..09`, `SCA-01`, `ZAP-01..02` |

---

## 3. Ajustes del Plan de Pruebas y Pipeline DevSecOps (Para Sección 3 — Pág. 5)

![Diagrama Pipeline DevSecOps](/C:/Users/felip/.gemini/antigravity/brain/44f21686-f294-4e4b-b2d0-7c16908ba0c9/DIAGRAMA_3_7_pipeline_devsecops.png)

### Evaluación de Criterios de Aceptación (Sección 3.4)
* **Tiempo CRUD `< 300 ms` y Home `< 2 s`:** **APROBADO.** El benchmark ([benchmark_api_crud.json](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/benchmark_api_crud.json)) registró promedios de **`12.06 ms`** (`POST /autenticacion/login`), **`12.37 ms`** (`GET /metricas`), **`8.79 ms`** (`GET /clientes`), **`8.71 ms`** (`GET /contratos`), **`10.62 ms`** (`GET /usuarios`) y **`10.07 ms`** (`GET /auditoria`).
* **Bloqueo tras 5 intentos fallidos (`RF-1.3`):** **RECHAZADO** (`SEG-08` comprobó 7 intentos fallidos seguidos con HTTP 401 sin bloqueo).
* **Soporte seguro de 5 formatos de archivo (`RF-5.2` / `NFR-SEG-5`):** **RECHAZADO** (`CP-07` demostró que el frontend solo admite `.pdf`, mientras que `SEG-05` demostró que el backend admite `.html`, `.js` y cabeceras ejecutables `MZ` renombradas a `.pdf`).
* **0 hallazgos críticos/altos de seguridad:** **RECHAZADO** (persisten endpoints sin JWT en `/empresas` y `/contratos/:id`, exposición de clave en URL en contratos compartidos y 2 CVEs Críticos + 24 Altos en `npm audit`).

---

## 4. Matriz de Trazabilidad Completa (Para Sección 4.3 — Pág. 7)

| Requerimiento ERS v2.0 | Caso de Prueba | Suite | Tipo / Herramienta | Norma / Marco Legal Asociado | Resultado EFT |
|---|---|---|---|---|---|
| `RF-1.1` | `CP-01`, `CP-02` | Regresión | Funcional E2E (Selenium) | ISO/IEC 25010 (Adecuación Funcional) · ISO 27001 A.8.5 | **PASÓ** |
| `RF-1.2` | `CP-03` | Regresión | Funcional E2E (Selenium) | ISO/IEC 25010 · Ley 19.628 (Calidad de datos) | **PASÓ** |
| `RF-1.3` / `NFR-SEG-2` | `SEG-08` | Nuevo EFT | Seguridad (Requests + Selenium) | OWASP A07 · ISO 27001 A.8.5 · Ley 21.459 | **FALLÓ** |
| `RF-2.2` | `CP-06` | Regresión | Funcional E2E (Selenium) | Ley 19.628 / Ley 21.719 (Integridad de cuenta) | **PASÓ (Corregido)** |
| `RF-2.1` / `NFR-SEG-1` | `SEG-01` | Regresión | Seguridad RBAC (Selenium) | OWASP A01 · ISO 27001 A.5.15 · Ley 21.719 | **FALLÓ (Parcial)** |
| `RF-4.1..4.4` / `RB-1` | `CP-04` | Regresión | Funcional E2E (Selenium) | Ley 19.628 / Ley 21.719 (Datos personales y financieros) | **PASÓ** |
| `RF-5.1` / `RB-2` | `CP-05` | Regresión | Funcional E2E (Selenium) | ISO/IEC 25010 (Exactitud funcional) | **PASÓ (Corregido)** |
| `RF-5.2` | `CP-07` | Nuevo EFT | Funcional / Integración (Selenium + API) | ISO/IEC 25010 (Adecuación y Eficiencia `<=10s`) | **FALLÓ (Parcial)** |
| `RF-5.4` / `RB-4` | `CP-08` | Nuevo EFT | Funcional E2E (Selenium + API) | ISO/IEC 25010 (Adecuación Funcional) | **PASÓ** |
| `RF-5.5` (Nuevo 2.2) | `CP-09` | Nuevo EFT | Funcional E2E (Selenium + API) | ISO/IEC 25010 · Ley 21.719 (Acceso controlado) | **PASÓ** |
| `RF-5.5` / `NFR-SEG-8` | `SEG-09` | Nuevo EFT | Seguridad API/UI (Selenium + Requests) | OWASP A02 / A04 · Ley 21.719 (Confidencialidad) | **FALLÓ** |
| `NFR-PERF-1..3` | `REND-01`, `REND-02` | Regresión | Rendimiento (Selenium + Requests) | ISO/IEC 25010 (Comportamiento temporal `<2s` / `<300ms`) | **PASÓ (Corregido)** |
| `NFR-USAB-1..4` | `USAB-01` | Regresión | Usabilidad Móvil (Selenium CDP) | ISO/IEC 25010 (Usabilidad/Accesibilidad) · Ley 20.422 | **FALLÓ** |
| `NFR-COMPAT-1..2` | `COMP-01` | Nuevo EFT | Compatibilidad (Chrome + Edge) | ISO/IEC 25010 (Coexistencia y Adaptabilidad) | **FALLÓ (Parcial)** |
| `NFR-SEG-3` | `SEG-02` | Regresión | Seguridad Sesión (Selenium JS) | OWASP A07 · ISO 27001 A.8.5 | **FALLÓ (Parcial)** |
| `RF-6.1` / `NFR-SEG-4` | `SEG-03` | Regresión | Seguridad API (Requests + Selenium) | OWASP A01 · Ley 21.459 (Acceso ilícito) · Ley 21.719 | **FALLÓ (Parcial)** |
| `NFR-SEG-6` | `SEG-04` | Regresión | Seguridad Inyección (Selenium) | OWASP A03 · ISO 27001 A.8.28 (Codificación segura) | **FALLÓ** |
| `NFR-SEG-5` | `SEG-05` | Regresión Ajustada | Seguridad Carga Archivos (Selenium + API) | OWASP A04 · Ley 21.459 (Integridad de sistema) | **FALLÓ** |
| `NFR-SEG-7` | `SCA-01` | Nuevo EFT | Seguridad SCA (`npm audit`) | OWASP A06 · ISO 27001 A.8.8 (Vulnerabilidades técnicas) | **FALLÓ** |
| `NFR-SEG-9` | `ZAP-01`, `ZAP-02` | Regresión DAST | Seguridad DAST (Librería `zaproxy` + ZAP) | OWASP A05 · ISO 27001 A.8.25 / A.8.26 | **FALLÓ** |

---

## 5. Ejecución de Pruebas y Métricas Comparativas (Para Sección 5 — Pág. 8)

![Gráfico de Eficiencia y Evolución Eva 3 vs EFT](/C:/Users/felip/.gemini/antigravity/brain/44f21686-f294-4e4b-b2d0-7c16908ba0c9/GRAFICO_5_1_eficiencia_y_regresion.png)

### 5.1 Tabla Estadística Comparativa (Eva 3 vs. EFT v2.0)

| Indicador / Métrica | Iteración Eva 3 (`deprecado`) | EFT — Solo Regresión Base (14 casos) | EFT — Suite Total Ampliada (23 casos) | Variación / Interpretación |
|---|---|---|---|---|
| **Casos diseñados / ejecutados** | 14 / 14 | 14 / 14 | **23 / 23** | **+9 casos nuevos** (funcionales, compatibilidad, fuerza bruta, share, SCA y librería ZAP) |
| **Casos aprobados (`PASÓ`)** | 4 (28,6%) | **8 (57,1%)** | **10 (43,5%)** | **Se duplicó la tasa de aprobación en regresión (+100%)** tras cerrarse `CP-05`, `CP-06`, `REND-01` y `REND-02` |
| **Casos con hallazgo (`FALLÓ`)** | 10 (71,4%) | 6 (42,9%) | **13 (56,5%)** | 6 brechas persistentes en regresión + 5 en alcance nuevo EFT + 2 reportes DAST ZAP |
| **Casos bloqueados** | 0 | 0 | **0** | 100% de cobertura ejecutada sin bloqueos |
| **Tiempo total automatizado** | 113,26 s (1,89 min) | 56,50 s (0,94 min) | **102,44 s (1,71 min)** | Más rápido incluso con 9 casos adicionales gracias al retiro de `delay(4000)` |
| **Tiempo manual estimado (3 min/caso)** | 2.520 s (42,0 min) | 2.520 s (42,0 min) | **4.140 s (69,0 min)** | Basado en setup, llenado de 23 campos, inspección HTTP y captura manual |
| **Ahorro de tiempo por automatización** | 95,5% | 97,8% | **97,5%** | **+2,0 puntos de mejora en eficiencia operativa** |

### 5.2 Tabla Detallada Caso a Caso (Lista para pegar en Sección 5)

| Caso | Suite | Tipo de Prueba | Responsable | Resultado Eva 3 | Resultado EFT v2.0 | Duración | Fecha Ejecución | Evidencia en `/capturas` |
|---|---|---|---|---|---|---|---|---|
| **CP-01** | Regresión | Funcional | Diego Parra | PASÓ | **PASÓ** | 1,80 s | 2026-12-05 20:02 | `CP-01_home_admin.png` |
| **CP-02** | Regresión | Funcional | Diego Parra | PASÓ | **PASÓ** | 1,55 s | 2026-12-05 20:02 | `CP-02_login_rechazado.png` |
| **CP-03** | Regresión | Funcional | Diego Parra | PASÓ | **PASÓ** | 3,69 s | 2026-12-05 20:02 | `EVI-3_CP-03_registro_exitoso.png` |
| **CP-04** | Regresión | Funcional | Diego Parra | PASÓ | **PASÓ** | 13,57 s | 2026-12-05 20:03 | `EVI-4_CP-04_cliente_creado_y_listado.png` |
| **CP-05** | Regresión | Funcional | Joaquín Medina | FALLÓ | **PASÓ (Cerrado)** | 5,04 s | 2026-12-05 20:03 | `EVI-5A_CP-05_fechas_invalidas_bloqueadas.png` |
| **CP-06** | Regresión | Funcional | Joaquín Medina | FALLÓ | **PASÓ (Cerrado)** | 2,18 s | 2026-12-05 20:03 | `EVI-5B_CP-06_perfil_editor_correcto.png` |
| **CP-07** | Nuevo EFT | Funcional / Int. | Joaquín Medina | N/A | **FALLÓ (Parcial)** | 5,20 s | 2026-12-05 20:03 | `CP-07_carga_multiple_archivos_ui.png` |
| **CP-08** | Nuevo EFT | Funcional | Joaquín Medina | N/A | **PASÓ** | 2,64 s | 2026-12-05 20:03 | `CP-08_estados_contrato_listado.png` |
| **CP-09** | Nuevo EFT | Funcional | Joaquín Medina | N/A | **PASÓ** | 2,36 s | 2026-12-05 20:03 | `CP-09_contrato_compartido_autorizado.png` |
| **REND-01** | Regresión | Rendimiento | Felipe Vásquez | FALLÓ (4,12 s) | **PASÓ (Cerrado: 12,4 ms API)** | 1,55 s | 2026-12-05 20:03 | `REND-01_dashboard_cargado.png` |
| **REND-02** | Regresión | Rendimiento | Felipe Vásquez | FALLÓ (4,21 s) | **PASÓ (Cerrado: 8,8 ms API)** | 2,04 s | 2026-12-05 20:03 | `REND-02_listado_clientes.png` |
| **USAB-01** | Regresión | Usabilidad | Felipe Vásquez | FALLÓ | **FALLÓ (Persiste)** | 2,44 s | 2026-12-05 20:03 | `EVI-6_USAB-01_vista_movil_home.png` |
| **COMP-01** | Nuevo EFT | Compatibilidad | Felipe Vásquez | N/A | **FALLÓ (Parcial)** | 7,97 s | 2026-12-05 20:04 | `COMP-01_edge_desktop_1366x900.png` |
| **SEG-01** | Regresión | Seguridad RBAC | Felipe Vásquez | FALLÓ | **FALLÓ (Mitigado Parcial)** | 3,75 s | 2026-12-05 20:04 | `EVI-7_SEG-01_editor_en_usuarios.png` |
| **SEG-02** | Regresión | Seguridad JWT | Felipe Vásquez | FALLÓ | **FALLÓ (Mitigado Parcial)** | 2,07 s | 2026-12-05 20:04 | `SEG-02_post_logout.png` |
| **SEG-03** | Regresión | Seguridad API | Diego Parra | FALLÓ | **FALLÓ (Mitigado Parcial)** | 1,24 s | 2026-12-05 20:04 | `SEG-03_redireccion_frontend.png` |
| **SEG-04** | Regresión | Seguridad XSS | Diego Parra | FALLÓ | **FALLÓ (Persiste)** | 12,64 s | 2026-12-05 20:04 | `EVI-8A_SEG-04_resultado_xss.png` |
| **SEG-05** | Regresión Ajust. | Seguridad Upload | Joaquín Medina | FALLÓ | **FALLÓ (Persiste en API)** | 2,38 s | 2026-12-05 20:04 | `EVI-8B_SEG-05_bloqueo_frontend_html.png` |
| **SEG-08** | Nuevo EFT | Seguridad Auth | Diego Parra | N/A | **FALLÓ** | 1,72 s | 2026-12-05 20:04 | `SEG-08_intento_fuerza_bruta_sin_bloqueo.png` |
| **SEG-09** | Nuevo EFT | Seguridad Share | Joaquín Medina | N/A | **FALLÓ (Nueva Vuln.)** | 1,90 s | 2026-12-05 20:04 | `SEG-09_rechazo_401_contrato_compartido.png` |
| **SCA-01** | Nuevo EFT | Seguridad SCA | Felipe Vásquez | N/A | **FALLÓ (35 CVEs)** | 5,72 s | 2026-12-05 20:04 | `EVI-11_SCA-01_npm_audit_resumen.png` |
| **ZAP-01** | Regresión DAST | Librería ZAP Web | Felipe Vásquez | 3 Medium / 7 Low | **FALLÓ (3 Medium / 7 Low)** | 16,06 s | 2026-12-05 20:05 | `EVI-9_zap_frontend_resumen.png` |
| **ZAP-02** | Regresión DAST | Librería ZAP API | Felipe Vásquez | 1 Medium / 3 Low | **FALLÓ (1 Medium / 3 Low)** | 2,93 s | 2026-12-05 20:05 | `EVI-10_zap_api_resumen.png` |

---

## 6. Análisis Estructurado de Hallazgos y Evidencias (Para Sección 6 — Pág. 9 y Anexos Págs. 13–17)

````carousel
![EVI-1 Reporte completo Pytest 23 casos](/C:/Users/felip/.gemini/antigravity/brain/44f21686-f294-4e4b-b2d0-7c16908ba0c9/EVI-1_reporte_selenium_completo.png)
<!-- slide -->
![EVI-2 Resumen de consola de los 13 hallazgos](/C:/Users/felip/.gemini/antigravity/brain/44f21686-f294-4e4b-b2d0-7c16908ba0c9/EVI-2_consola_short_test_summary.png)
<!-- slide -->
![EVI-5A CP-05 Fechas inválidas bloqueadas por Yup](/C:/Users/felip/.gemini/antigravity/brain/44f21686-f294-4e4b-b2d0-7c16908ba0c9/EVI-5A_CP-05_fechas_invalidas_bloqueadas.png)
<!-- slide -->
![EVI-5B CP-06 Perfil editor cargado correctamente](/C:/Users/felip/.gemini/antigravity/brain/44f21686-f294-4e4b-b2d0-7c16908ba0c9/EVI-5B_CP-06_perfil_editor_correcto.png)
<!-- slide -->
![CP-08 Estados automáticos de contrato Vencido, Por vencer y Vigente](/C:/Users/felip/.gemini/antigravity/brain/44f21686-f294-4e4b-b2d0-7c16908ba0c9/CP-08_estados_contrato_listado.png)
<!-- slide -->
![EVI-9 Resumen OWASP ZAP Frontend](/C:/Users/felip/.gemini/antigravity/brain/44f21686-f294-4e4b-b2d0-7c16908ba0c9/EVI-9_zap_frontend_resumen.png)
<!-- slide -->
![EVI-10 Resumen OWASP ZAP API](/C:/Users/felip/.gemini/antigravity/brain/44f21686-f294-4e4b-b2d0-7c16908ba0c9/EVI-10_zap_api_resumen.png)
<!-- slide -->
![EVI-11 Auditoría SCA npm audit Backend y Frontend](/C:/Users/felip/.gemini/antigravity/brain/44f21686-f294-4e4b-b2d0-7c16908ba0c9/EVI-11_SCA-01_npm_audit_resumen.png)
````

### 6.1 Defectos Cerrados (Corregidos al 100% y verificados por regresión)
1. **`CP-05` — Validación temporal de contratos (`RB-2`):** Se implementó `createContractSchema` con `yup.ref("fecha_inicio")`, impidiendo persistir contratos con fecha de término anterior al inicio.
2. **`CP-06` — Integridad de sesión en "Editar cuenta":** Se corrigió `Layout.jsx` (`user?.usuarioId` en lugar de `user?.id || 1`) y se incluyó `rolId`/`rolNombre` en el payload del JWT firmado en `auth.js`.
3. **`REND-01` y `REND-02` — Eliminación de cuellos de botella de rendimiento:** Al removerse `await delay(4000)`, la respuesta API cayó de `> 4.000 ms` a **`8,7–12,4 ms`** (reducción del **99,7%** en latencia backend).

### 6.2 Defectos Parcialmente Mitigados o Persistentes
* **`SEG-01` (Crítico — OWASP A01):** Aunque `RequireAdminOrOwnUser` ahora bloquea que `editor` modifique a `admin` (`/usuarios/1/editar`), en [App.jsx](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/FRONTEND/src/App.jsx#L49) se retiró `<RequireAdmin>` de la ruta `/usuarios`, permitiendo a un `editor` listar cuentas y correos de la organización.
* **`SEG-03` (Crítico — OWASP A01):** CreaLab protegió `GET /auditoria` (`HTTP 401`) y `GET /usuarios/:id` (`HTTP 401`), pero **olvidó proteger `GET /empresas` (`HTTP 200`) y `GET /contratos/:id` (`HTTP 200`)**, permitiendo extracción no autenticada (IDOR) de empresas y contratos.
* **`SEG-05` (Grave — OWASP A04):** Solo se validó `file.type === "application/pdf"` en el navegador (`ContratoForm.jsx`). En [contracts.js](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/BACKEND/src/routes/contracts.js#L14), `multer` carece de `fileFilter` y de inspección de firma mágica (`%PDF-`), aceptando `exploit.html`, `backdoor.js` y binarios ejecutables (`MZ`) renombrados con `HTTP 201`.
* **`SEG-02` (Grave — OWASP A07):** Se eliminó la clave `role` en `localStorage`, pero el JWT permanece expuesto en `localStorage`.
* **`SEG-04` (Moderado — OWASP A03):** `clienteSchema` valida longitudes, pero no sanitiza etiquetas `<img src=x onerror=...>`, persistiendo XSS potencial en base de datos. *(Observación adicional SAST/UX en `ClienteForm.jsx`: el regex `replace(/[^0-9kK-]/g, "")` conserva guiones intermedios y el esquema Yup no invoca `validateRut` de Módulo 11)*.
* **`USAB-01` y `COMP-01` (Moderado — Usabilidad/Compatibilidad):** El `Drawer` lateral permanece con `variant="permanent"` y `width: 240px`, ocupando el **64% de una pantalla móvil de `375 px`**, dificultando severamente la lectura para adultos mayores.
* **`ZAP-01` y `ZAP-02` (Moderado — OWASP A05):** Se mantienen idénticas las alertas DAST respecto a Eva 3: en Nginx faltan `Content-Security-Policy`, `X-Frame-Options` y `X-Content-Type-Options: nosniff`; en Express persisten `cors()` abierto (`Access-Control-Allow-Origin: *`) y `X-Powered-By: Express`.

### 6.3 Nuevos Incidentes Detectados en la Iteración EFT v2.0
* **`SEG-09` (Grave — Nueva Vulnerabilidad en Contratos Compartidos, OWASP A02/A04):** En [contracts.js](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/BACKEND/src/routes/contracts.js#L607-L614) la clave del enlace compartido se guarda en **texto plano** en `share_password_hash` (sin `bcrypt`), y en [public-contracts.js](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/BACKEND/src/routes/public-contracts.js#L80-L150) se exige enviar la contraseña como parámetro en la URL (`GET /public/contratos/:token/files?password=...`), quedando expuesta en texto claro en logs de Nginx/Express, proxies e historial del navegador.
* **`SEG-08` (Grave — Incumplimiento `RF-1.3`, OWASP A07):** No existe `express-rate-limit` ni contador de intentos fallidos en `POST /autenticacion/login`, permitiendo ataques de fuerza bruta ilimitados sobre credenciales que además se comparan en texto plano en `usuarios.contrasena_hash`.
* **`SCA-01` (Grave — OWASP A06, `npm audit`):** Se detectaron **35 vulnerabilidades en dependencias** (**10 en Backend**: 1 Crítica `proxy-addr` CVSS 9.1 `GHSA-jqcg-44mw-7w3h`, 7 Altas incluyendo `express` 4.19.2, `body-parser`, `path-to-regexp`, `jws` HMAC CWE-347, y 2 Moderadas `morgan`, `qs`; **25 en Frontend**: 1 Crítica `cross-spawn` CWE-78, 17 Altas incluyendo `axios` 1.13.1 SSRF/Prototype Pollution CVSS 8.7, `react-router` 7.9.5 XSS/Open Redirect CVSS 8.2, `vite`, `rollup`, `lodash`, y 6 Moderadas).
* **`CP-07` (Moderado — Brecha contra `RF-5.2`):** Aunque la carga múltiple de PDFs opera en `1,79 s` (`<= 10 s`), el filtro cliente `file.type !== "application/pdf"` impide adjuntar respaldos en formatos `DOC`, `PPT`, `JPG` y `PNG` definidos en el ERS v2.0.

---

## 7. Propuestas de Mitigación y Plan de Mantenimiento (Para Sección 7 — Pág. 10)

### 7.1 Remediación Técnica Priorizada (Para hallazgos persistentes y nuevos)
1. **Cierre de Endpoints Expuestos y RBAC (`SEG-01`, `SEG-03`):** Incorporar un middleware global `requireAuth` y `requireRole('administrador')` en `GET/PUT/DELETE /empresas`, `GET/DELETE /contratos/:id`, `GET /contratos/:id/files` y restaurar `<RequireAdmin>` sobre `/usuarios` en `App.jsx`.
2. **Rediseño Criptográfico de Contratos Compartidos (`SEG-09`):** Hashear `share_password_hash` y `usuarios.contrasena_hash` con `bcrypt` (`saltRounds = 12`). Al verificar la clave en `POST /public/contratos/:token/verify`, emitir un JWT efímero de alcance limitado (`scope: "share:read"`, `expiresIn: "15m"`) enviado por cabecera `Authorization` o cookie `HttpOnly`, eliminando `?password=` de las URLs `GET`.
3. **Protección Anti-Fuerza Bruta (`SEG-08` / `RF-1.3`):** Integrar `express-rate-limit` (`max: 5`, `windowMs: 15 * 60 * 1000`, código `HTTP 429`) en `/autenticacion/login` y `/public/contratos/:token/verify`, registrando alertas en la tabla `auditoria`.
4. **Validación Estricta de Archivos en Servidor (`SEG-05` / `CP-07`):** Configurar `fileFilter` en Multer junto a la librería `file-type` para verificar **magic bytes** reales (`%PDF-`, `89 50 4E 47`, `FF D8 FF`, firmas OLE/OOXML) habilitando los 5 formatos del ERS v2.0 y forzando `Content-Disposition: attachment` + `X-Content-Type-Options: nosniff`.
5. **Hardening HTTP, Sanitización XSS, Responsividad y Actualización SCA (`ZAP-01/02`, `SEG-04`, `USAB-01`, `SCA-01`):** Añadir `helmet()` y `cors({ origin: process.env.FRONTEND_URL })` en Express; cabeceras `CSP` y `X-Frame-Options: DENY` en `FRONTEND/nginx.conf`; sanitización con `sanitize-html` en el middleware `validate.js`; cambiar el `Drawer` de `Layout.jsx` a `variant={isMobile ? "temporary" : "permanent"}` con `useMediaQuery('(max-width:900px)')`; y ejecutar actualización controlada de `express@^4.22.3`, `axios@^1.19.1`, `react-router-dom@^7.19.0` y `vite@^7.3.7`.

### 7.2 Plan de Mantenimiento del Ciclo de Vida (ISO/IEC 14764 — Cubre IE11 y IE12)

| Tipo de Mantenimiento (ISO/IEC 14764) | Actividades Concretas para Atlas | Frecuencia / SLA | Impacto en Calidad, Seguridad y Normativa |
|---|---|---|---|
| **Correctivo** | Parcheo inmediato de bloqueantes detectados en EFT: cierre de IDOR en `/empresas` y `/contratos/:id`, eliminación de `?password=` en URL, migración a `bcrypt` y Drawer móvil colapsable. | Inmediato (Sprint Hotfix `< 72 h` previo a puesta en marcha) | Restablece confidencialidad e integridad exigidas por **Ley 19.628 / 21.719** y **Ley 21.459**, además de accesibilidad móvil para adultos mayores. |
| **Preventivo** | Ejecución programada en CI/CD de la suite Pytest + Selenium + librería `zaproxy`, escaneo semanal `npm audit` / Dependabot, rotación de `JWT_SECRET` y respaldo cifrado de PostgreSQL. | En cada Pull Request y auditoría semanal automática | Previene regresiones (como la pérdida de `<RequireAdmin>` ocurrida en v2.0) y controla **OWASP A06** e **ISO/IEC 27001 A.8.8**. |
| **Adaptativo** | Adecuación plena a la entrada en vigencia de la **Ley 21.719** (Agencia de Protección de Datos Personales, portabilidad/supresión ARSOP+), actualizaciones de Node LTS 22 y políticas de navegadores Chromium. | Trimestral o ante cambios regulatorios/infraestructura | Garantiza continuidad legal en Chile sin interrupción operativa ni obsolescencia tecnológica (**ISO/IEC 25010 Adaptabilidad**). |
| **Perfectivo / Evolutivo** | Incorporación de controles de accesibilidad WCAG 2.1 AA (selector de tamaño tipográfico y alto contraste para adultos mayores), caducidad automática de enlaces compartidos y 2FA opcional. | Semestral según roadmap de producto CreaLab | Eleva la usabilidad inclusiva, trazabilidad y madurez de seguridad a lo largo de todo el ciclo de vida del producto. |

---

## 8. Veredicto Técnico y Conclusiones (Para Sección 8 — Pág. 11)

* **Veredicto de Liberación:** **NO APTO PARA PRODUCCIÓN (BLOQUEADO CONDICIONALMENTE).** Si bien CreaLab logró avances sustanciales en Atlas v2.0 —duplicando la aprobación de la suite de regresión del **28,6% al 57,1%**, reduciendo la latencia API un **99,7%** (`~10 ms`) y corrigiendo los defectos `CP-05` y `CP-06`—, persisten **2 vulnerabilidades Críticas (`SEG-01`, `SEG-03`)** y **6 Graves (`SEG-02`, `SEG-05`, `SEG-08`, `SEG-09`, `SCA-01`)**, incluyendo exposición de contraseñas en texto plano/URL dentro de la nueva función de contratos compartidos. Liberar el sistema en este estado expondría RUTs, documentos contractuales y cuentas bancarias de clientes pymes, configurando incumplimiento frente a las **Leyes N° 19.628, N° 21.719 y N° 21.459**, además de mantener barreras de usabilidad móvil (`USAB-01`) para usuarios adultos mayores.

---

## 9. Catálogo de Evidencias Listas en `CodigoFuenteETA/capturas/` (Para Sección 9 — Págs. 12–17)

| Código en Borrador | Archivo Exacto en `CodigoFuenteETA/capturas/` | Qué Evidencia |
|---|---|---|
| **Diagrama 3.7** | [DIAGRAMA_3_7_pipeline_devsecops.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/DIAGRAMA_3_7_pipeline_devsecops.png) | Pipeline DevSecOps de 5 etapas y Quality Gate exportado sin recortes. |
| **Gráfico 5.1** | [GRAFICO_5_1_eficiencia_y_regresion.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/GRAFICO_5_1_eficiencia_y_regresion.png) | Comparativa Manual (69 min) vs Automatizado (1,71 min = 97,5%) y evolución Eva 3 vs EFT. |
| **EVI-1** | [EVI-1_reporte_selenium_completo.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/EVI-1_reporte_selenium_completo.png) | Tabla completa de `reporte_selenium.html` con los 23 casos (10 Passed / 13 Failed). |
| **EVI-2** | [EVI-2_consola_short_test_summary.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/EVI-2_consola_short_test_summary.png) | Salida técnica resumida de consola con las 13 aserciones detectadas. |
| **EVI-3** | [EVI-3_CP-03_registro_exitoso.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/EVI-3_CP-03_registro_exitoso.png) y [CP-03_paso2_empresa.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/CP-03_paso2_empresa.png) | Registro en 2 pasos con nuevos `Autocomplete` de Comuna/Región y confirmación exitosa. |
| **EVI-4** | [EVI-4_CP-04_cliente_creado_y_listado.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/EVI-4_CP-04_cliente_creado_y_listado.png) y [CP-04_formulario_cliente_23_campos.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/CP-04_formulario_cliente_23_campos.png) | Ficha extendida de 23 campos obligatorios validada y cliente creado en el listado. |
| **EVI-5** | [EVI-5A_CP-05_fechas_invalidas_bloqueadas.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/EVI-5A_CP-05_fechas_invalidas_bloqueadas.png) y [EVI-5B_CP-06_perfil_editor_correcto.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/EVI-5B_CP-06_perfil_editor_correcto.png) | **Defectos corregidos en v2.0:** bloqueo de fechas invertidas (`CP-05`) y carga correcta del perfil `editor` (`CP-06`). |
| **EVI-6** | [EVI-6_USAB-01_vista_movil_home.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/EVI-6_USAB-01_vista_movil_home.png) y [COMP-01_vista_tablet_768x1024.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/COMP-01_vista_tablet_768x1024.png) | Drawer lateral fijo de `240 px` ocupando el 64% del viewport móvil (`375 px`) vs vista Tablet y Edge (`COMP-01`). |
| **EVI-7** | [EVI-7_SEG-01_editor_en_usuarios.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/EVI-7_SEG-01_editor_en_usuarios.png) y [SEG-01B_bloqueo_edicion_admin_por_editor.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/SEG-01B_bloqueo_edicion_admin_por_editor.png) | Acceso de `editor` a `/usuarios` por retiro de `<RequireAdmin>` vs bloqueo en `/usuarios/1/editar`. |
| **EVI-8** | [EVI-8A_SEG-04_resultado_xss.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/EVI-8A_SEG-04_resultado_xss.png) y [EVI-8B_SEG-05_bloqueo_frontend_html.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/EVI-8B_SEG-05_bloqueo_frontend_html.png) | Persistencia de payload XSS en tabla de clientes (`SEG-04`) y validación parcial de archivos (`SEG-05`). |
| **EVI-9** | [EVI-9_zap_frontend_resumen.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/EVI-9_zap_frontend_resumen.png) y [zap_frontend.html](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/zap_frontend.html) | Resumen de alertas OWASP ZAP sobre Frontend (`http://atlas-web`: 3 Medium, 7 Low). |
| **EVI-10** | [EVI-10_zap_api_resumen.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/EVI-10_zap_api_resumen.png) y [zap_api.html](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/zap_api.html) | Resumen de alertas OWASP ZAP sobre Backend OpenAPI v2.0 (`http://atlas-api:4000`: 1 Medium, 3 Low). |
| **EVI-11 (Nuevo)** | [EVI-11_SCA-01_npm_audit_resumen.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/EVI-11_SCA-01_npm_audit_resumen.png) | Auditoría SCA `npm audit` con las 10 vulnerabilidades Backend y 25 Frontend. |
| **EVI-12 (Nuevo)** | [CP-07_carga_multiple_archivos_ui.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/CP-07_carga_multiple_archivos_ui.png) y [CP-08_estados_contrato_listado.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/CP-08_estados_contrato_listado.png) | Carga múltiple de PDFs + rechazo de `.png` (`CP-07`) y cálculo de estados `Vigente` / `Vence en 5 días` / `Vencido` (`CP-08`). |
| **EVI-13 (Nuevo)** | [CP-09_contrato_compartido_autorizado.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/CP-09_contrato_compartido_autorizado.png), [SEG-09_rechazo_401_contrato_compartido.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/SEG-09_rechazo_401_contrato_compartido.png) y [SEG-08_intento_fuerza_bruta_sin_bloqueo.png](file:///C:/Users/felip/Downloads/EFT/CodigoFuenteETA/capturas/SEG-08_intento_fuerza_bruta_sin_bloqueo.png) | Nuevos casos EFT: acceso a contrato compartido (`CP-09`), rechazo 401 (`SEG-09`) y ausencia de bloqueo por fuerza bruta (`SEG-08`). |
