# Auditoría FURPS+ del código actual

## Alcance y fuentes

La auditoría se basa en la revisión estática del backend FastAPI, los casos de uso y repositorios Python, las pantallas y cliente API React, el README y los archivos de pruebas encontrados en el workspace.

El archivo `Informe_XAI_con_FURPS_OWASP (2).pdf` no se encontró en el workspace. Los valores informados por el usuario (73,3 % global; Usability 60 %; Reliability 60 %; Performance 46,7 %; Supportability 100 %) se registran como cifras citadas del informe, no como valores verificados independientemente.

Los documentos solicitados no existían bajo `docs/` al iniciar esta tarea. Había un archivo distinto, `01_Auditoria_FURPS.md`, en la raíz y sin seguimiento por Git; se conservó sin modificar.

## Estado observado antes de implementar

| Aspecto | Estado | Evidencia |
|---|---|---|
| Validación de formularios | Parcial | Login y registro usan validaciones HTML básicas. |
| Validación de carga | Parcial | Se comprueba extensión y presencia de columnas; las conversiones de valores y errores de lectura no se validan de forma controlada. |
| Mensajes de error | Parcial | Hay mensajes en frontend, pero los errores HTTP de carga se reemplazan por mensajes genéricos. |
| Resultados vacíos | Parcial | Algunos flujos contemplan listas vacías; el listado de estudiantes y algunos cálculos no establecen una respuesta de vacío consistente para toda la UI. |
| Accesibilidad | Parcial | Existen etiquetas y algunos roles; la zona de arrastre/clic de archivos no es un control de teclado equivalente. |
| Transacciones | Parcial | El repositorio de estudiantes confirma una carga en un `commit`; no hay pruebas de atomicidad ni manejo explícito de error/rollback en ese flujo. |
| Duplicados | Parcial | El repositorio actual actualiza por `id_estudiante`; no se detectan identificadores repetidos dentro de un mismo archivo antes de guardarlo. |
| Paginación | Parcial | Dashboard pagina localmente, pero la API y el repositorio cargan listas completas. |
| Límites de archivos | Ausente | No se observaban límites de bytes ni de filas en la carga. |
| Pruebas | Insuficientes | Se encontró una prueba React de plantilla sin cobertura de flujos del dominio; no se encontraron pruebas backend. |
| Soportabilidad | Parcialmente verificada | El README explica el arranque básico, pero no documenta configuración de entorno y operación en detalle. El 100 % citado para Supportability no se pudo comprobar con el PDF ausente. |

## Mejoras priorizadas

### FURPS-01 — Validación y límites de importación

- **Problema:** Cargas excesivas, filas mal formadas o duplicadas pueden terminar en errores sin mensaje de validación y antes no había límite de tamaño/cantidad.
- **Archivos:** `backend/application/useCases/cargar_datos_estudiantes.py`, `backend/main.py`, `frontend/src/api.js`, `frontend/src/pantallas/CargarDatos.js`.
- **Solución:** Limitar a 10 MiB y 10 000 filas; validar encabezados y valores/duplicados antes de llamar al repositorio; traducir entradas inválidas a 400, archivos grandes a 413 y mostrar el detalle en la interfaz.
- **Impacto esperado:** Menos errores opacos y memoria/tiempo acotados; no se persisten archivos parcialmente validados. El máximo de filas deja margen sobre los 7 500 registros citados.
- **Prueba necesaria:** Casos de 7 500 válidos, exceder bytes/filas, extensión inválida, valor fuera de rango y duplicado; comprobar que el repositorio no recibe lotes inválidos; comprobar que el frontend muestra el detalle HTTP.

### FURPS-02 — Paginación de servidor para consultas de alto volumen

- **Problema:** Listado, riesgo por lote, historial, auditoría y reportes recuperan conjuntos completos; la paginación del dashboard ocurre después de descargar los resultados.
- **Archivos:** `backend/main.py`, `backend/infrastructure/adapters/output/estudiante_repository_postgres.py`, `frontend/src/api.js`, `frontend/src/pantallas/Dashboard.js`, y pantallas de historial/reportes según endpoint.
- **Solución:** Añadir paginación y límites validados a los endpoints/repositorios que devuelven colecciones; adaptar la UI preservando filtros y navegación existentes.
- **Impacto esperado:** Menor memoria, transferencia y demora al crecer el padrón.
- **Prueba necesaria:** Límites de página, páginas vacías/finales y filtros; medir consultas y tiempo con un conjunto sintético de 7 500 estudiantes sin usar ni alterar la base productiva.

### FURPS-03 — Transacciones y errores de persistencia consistentes

- **Problema:** Las escrituras confirman mediante `commit`, pero no hay evidencia de rollback, respuestas controladas ni pruebas de atomicidad en fallos.
- **Archivos:** `backend/infrastructure/adapters/output/estudiante_repository_postgres.py`, `backend/infrastructure/adapters/output/usuario_repository_postgres.py`, `backend/main.py`.
- **Solución:** Definir límites de transacción y errores recuperables dentro de los repositorios/casos de uso actuales, sin cambiar tablas ni el diseño hexagonal.
- **Impacto esperado:** Evitar estados de escritura inciertos y respuestas internas con detalles técnicos.
- **Prueba necesaria:** Simular un error durante persistencia y comprobar rollback, respuesta API segura y consistencia del resultado.

### FURPS-04 — Cobertura automatizada de flujos críticos

- **Problema:** La prueba existente es de plantilla y no prueba carga, errores, predicción, transacciones ni paginación; no hay pruebas backend localizadas.
- **Archivos:** `frontend/src/App.test.js`, nuevas pruebas frontend y `backend/tests/`.
- **Solución:** Añadir pruebas focalizadas en los criterios de aceptación y mantener pruebas de regresión para cada mejora.
- **Impacto esperado:** Detección temprana de regresiones de integración frontend/backend.
- **Prueba necesaria:** Ejecutar suites focalizadas de frontend y backend en CI/entorno local; reportar resultados reales.

### FURPS-05 — Feedback UX, accesibilidad y estados vacíos

- **Problema:** Mensajes y estados de carga no son uniformes; la zona de carga no ofrece interacción de teclado equivalente.
- **Archivos:** `frontend/src/pantallas/CargarDatos.js`, `Login.js`, `Registro.js`, `Dashboard.js`, `Historial.js`, `Auditoria.js`.
- **Solución:** Asegurar feedback comprensible para error/vacío/carga, controles de teclado y anuncio accesible de resultados.
- **Impacto esperado:** Menos confusión y mejor acceso a funciones principales.
- **Prueba necesaria:** Pruebas de componentes para errores/vacíos/cargando y verificación manual de teclado/foco.

### FURPS-06 — Verificación de soporte y operación

- **Problema:** Las instrucciones actuales son de arranque básico; el informe indicado no está disponible para contrastar su evaluación de 100 %.
- **Archivos:** `README.md` y guía operativa solo si la verificación confirma brechas.
- **Solución:** Verificar variables requeridas, preparación de PostgreSQL, pruebas y recuperación de errores antes de cambiar documentación existente.
- **Impacto esperado:** Ejecución reproducible sin duplicar instrucciones que ya estén correctas.
- **Prueba necesaria:** Seguir las instrucciones en un entorno limpio y anotar dependencias/variables confirmadas.
