# Bienvenido/a — Sistema de Gestión Atlas (v2 - EFT)

Este proyecto fue desarrollado para la asignatura **ISY1102 - Seguridad y calidad en el desarrollo de software**. En este repositorio se incluye el Frontend y Backend actualizados (v2 / Examen Final Transversal) asociados al Caso A de la asignatura llamado **"Sistema de Gestión Atlas"**, tomando como base el repositorio original [`diegoparra-git/Atlas-Seg-y-Calidad`](https://github.com/diegoparra-git/Atlas-Seg-y-Calidad).

Este software permitirá a usuarios registrados (por empresas) gestionar clientes, contratos y documentos asociados, administrar usuarios y roles internos de la empresa, auditar acciones, compartir contratos mediante enlaces protegidos con contraseña y garantizar cumplimiento de normativa de protección de datos y estándares de seguridad. Debe ser accesible desde desktop, tablets y móviles, con especial atención a la usabilidad para adultos mayores.

Este proyecto está pensado para ser utilizado de las siguientes maneras:
 - Podrás inicializar el backend y frontend por separado y según tú lo requieras.
 - Podrás efectuar análisis de código estático (SAST) y auditoría de dependencias (SCA) para frontend y backend.
 - Podrás efectuar análisis dinámico (DAST) y pruebas funcionales/no funcionales automatizadas con **Selenium, Pytest y la librería oficial de OWASP ZAP (`zaproxy`)** al levantar los servicios.
 - Utilizar Docker en lugar de levantar manualmente cada servicio, ya que se incluye una configuración completa que inicializa y configura cada elemento del software construido.

## Estructura

Abre el proyecto mediante terminal o editor de código de preferencia (Visual Studio Code). El software tiene la siguiente estructura de carpetas y archivos:

```text
root
	|/BACKEND
	|/FRONTEND
	|/tests_selenium
	|/reportes_zap
	|/capturas
	|.env
	|.gitignore
	|docker-compose.yml
	|iniciar_zap_daemon.ps1
	|ejecutar_zap.ps1
	|package.json
	|README.md
```

En el archivo `.env` se definen las variables de entorno que utilizará Docker al momento de crear las imágenes, por lo que puedes modificarlas en el caso de tener otros servicios corriendo en tu equipo que utilicen los mismos puertos:

1. `JWT_SECRET`: `0d1d8132f0fde5beabb417b434ff10f1cae8635a461686b0f46ac9c2bbfbd0e8` Llave utilizada para cifrar y generar los tokens de sesión.
2. `PORT_POSTGRES`: `15433` Puerto expuesto que utilizará tu equipo para permitir acceder a la conexión a la base de datos.
3. `PORT_BACKEND`: `4451` Puerto expuesto que utilizará tu equipo para acceder a la API.
4. `PORT_FRONTEND`: `3351` Puerto expuesto que utilizará tu equipo para acceder al cliente - frontend.
5. `COMPOSE_PROJECT_NAME`: `atlas-et` Nombre del proyecto en Docker Compose.

## Inicialización con Docker

Abre la terminal, sitúate en la raíz del proyecto y ejecuta el comando:

1. Ejecuta `docker-compose up -d` para levantar todos los servicios.
2. El frontend estará disponible en `http://localhost:3351` (o el puerto configurado en `.env`).
3. El backend estará disponible en `http://localhost:4451` (o el puerto configurado en `.env`).
4. La base de datos estará disponible para conectarse mediante:
	- **Host:** `localhost`
	- **Port:** `15433` (o el configurado en `.env`)
	- **Database:** `atlas`
	- **Nombre de usuario:** `postgres`
	- **Contraseña:** `postgres`

## Ejecución de Pruebas Automatizadas (Selenium + Librería OWASP ZAP)

1. Levantar los contenedores de Atlas (`docker-compose up -d`) y el daemon de OWASP ZAP en `atlas-network`:
   ```powershell
   .\iniciar_zap_daemon.ps1
   ```
2. Ejecutar la suite completa desde `tests_selenium` (23 casos: funcionales, rendimiento, usabilidad, compatibilidad, seguridad API/Web, SCA `npm audit` y DAST vía `zaproxy`):
   ```powershell
   cd tests_selenium
   .\.venv\Scripts\pytest.exe
   .\.venv\Scripts\python.exe generar_resumen.py
   ```
3. Las evidencias, capturas PNG, reportes HTML y resultados JSON se almacenan en `/capturas`.
