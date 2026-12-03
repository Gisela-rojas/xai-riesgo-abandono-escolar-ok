# Auditoría FURPS+ — Sistema XAI para la predicción del riesgo de abandono escolar

## 1. Resumen ejecutivo

El proyecto presenta una base funcional sólida como prototipo académico o MVP de gestión de riesgo escolar. Se evidencia una arquitectura en capas en backend, un frontend con navegación y pantallas de negocio, y una integración clara entre API REST, modelos predictivos XGBoost y análisis de explicabilidad mediante SHAP. Sin embargo, la madurez operacional aún es limitada: no se observan pruebas automatizadas específicas del negocio, la documentación técnica es parcial y la configuración de entorno/deploy depende de variables de entorno no documentadas de forma completa.

En términos de FURPS+, el sistema cumple con una parte importante de la funcionalidad principal, pero aún tiene brechas relevantes en fiabilidad, soporte y desempeño a escala. La solución es viable y demostrable, pero requiere reforzar control de calidad, seguridad operativa y consistencia de UX antes de considerarla lista para producción institucional.

Puntaje estimado por categoría:

- Functionality (F): 78/100
- Usability (U): 72/100
- Reliability (R): 66/100
- Performance (P): 62/100
- Supportability (S): 68/100
- Promedio general: 69/100

## 2. Puntaje por categoría

| Categoría | Puntaje | Nivel | Observación |
|---|---:|---|---|
| Functionality | 78 | Aceptable | Funcionalidades principales presentes y conectadas, aunque con cobertura parcial de negocio y algunos flujos sin validación exhaustiva. |
| Usability | 72 | Aceptable | Panel visual claro y navegación funcional, pero aún presenta limitaciones en accesibilidad y consistencia de validación. |
| Reliability | 66 | Parcial | Hay manejo de errores básico y controles de validación, pero faltan mecanismos más robustos de recuperación, tolerancia a fallos y configuración segura. |
| Performance | 62 | Parcial | El diseño permite trabajo con lotes, pero el cargue completo de datos y el procesamiento por fila no escalan bien para volúmenes altos. |
| Supportability | 68 | Parcial | Arquitectura ordenada, pero falta una base real de pruebas, documentación operativa y estándares de calidad continuos. |

## 3. Hallazgos principales

### Hallazgo 1 — Funcionalidad central implementada con cobertura importante
Evidencia:
- `backend/main.py` expone endpoints para carga de estudiantes, cálculo de riesgo individual y por lote, explicación del riesgo, historial, intervenciones, auditoría de sesgo y acceso a identidad con permisos.
- `frontend/src/api.js` conecta el frontend con esos endpoints.
- `frontend/src/App.js` orquesta la navegación entre dashboard, carga de datos, explicación, historial, reportes y auditoría.

Conclusión:
- Se implementan las funcionalidades core del sistema: login/registro, carga masiva de datos, análisis predictivo, explicabilidad, auditoría y seguimiento.
- Esto supera la base mínima de un MVP funcional.

### Hallazgo 2 — La arquitectura está bien segmentada, pero no es completa para producción
Evidencia:
- `backend/application/useCases/*.py` separa casos de uso del acceso a datos.
- `backend/infrastructure/db.py` define modelos ORM y acceso a base de datos.
- `backend/infrastructure/adapters/output/*.py` encapsula repositorios y predictores.
- El modelo de riesgo usa `PredictorRiesgoXGBoost` con cache y carga de modelo y SHAP.

Conclusión:
- Hay una buena intención de arquitectura DDD/clean-ish con separación de capas, lo cual favorece mantenibilidad.
- No obstante, la solución aún depende de decisiones operativas no controladas (por ejemplo, `DATABASE_URL` necesario al iniciar la aplicación) y no tiene una estrategia clara de pruebas ni despliegue.

### Hallazgo 3 — Hay validaciones de negocio relevantes, pero no una capa robusta de control de calidad
Evidencia:
- `backend/application/useCases/cargar_datos_estudiantes.py` valida formato `.csv`, `.xlsx` y `.xls` y comprueba columnas requeridas.
- `backend/main.py` valida errores 400/401/403/404 según el caso.
- `backend/application/useCases/auditar_sesgo.py` calcula F1 por subgrupo con umbral configurable.
- `frontend/src/pantallas/Login.js` y `Registro.js` muestran mensajes de error para autenticación y validación básica.

Conclusión:
- Existe una base de control de error útil.
- Pero no hay evidencias de pruebas de integración, pruebas de regresión ni automatización de validación del flujo completo.

### Hallazgo 4 — La UX es clara y visualmente coherente, pero la accesibilidad y la práctica de validación no están reforzadas
Evidencia:
- `frontend/src/App.js` ofrece un menú estructurado y agrupado por contexto.
- `frontend/src/pantallas/Dashboard.js` presenta tarjetas, gráficos de barras, filtros por género, grado, aula y búsqueda.
- `frontend/src/pantallas/Login.js` incluye opción de mostrar/ocultar contraseña y mensajes de error.

Conclusión:
- La usabilidad general es aceptable y la experiencia visual es consistente.
- Sin embargo, no se observan atributos accesibles claros (ARIA, labels semánticos, manejo explícito de foco), ni un conjunto de validaciones UX más exhaustivas en pantallas críticas.

### Hallazgo 5 — El desempeño funcional es razonable para datasets pequeños, pero débil para crecimiento
Evidencia:
- `backend/main.py` en `/estudiantes/riesgo` obtiene todos los estudiantes y los procesa por lote con `predecir_lote`.
- `frontend/src/pantallas/Dashboard.js` carga el total de estudiantes y luego realiza filtros y paginación local.
- `backend/application/useCases/auditar_sesgo.py` recorre el conjunto completo de estudiantes y llama al predictor para cada uno.

Conclusión:
- La solución es adecuada para volúmenes académicos modestos.
- Para datasets grandes, la estrategia de cargar todo en memoria y procesar en frontend/backend sin paginación en el servidor puede degradar rendimiento y escalabilidad.

### Hallazgo 6 — La sostenibilidad técnica requiere reforzarse
Evidencia:
- La estructura en capas es clara, pero no se observan suites de pruebas reales fuera de una prueba generada por CRA (`frontend/src/App.test.js`).
- La documentación del proyecto (`README.md`) describe objetivos y ejecución, pero no incluye entorno completo, configuración de PostgreSQL, variables de entorno, puntos de falla ni guías de despliegue/operación.
- El repositorio no presenta evidencia de CI/CD, inspección estática ni linters específicos del backend.

Conclusión:
- La mantenibilidad conceptual es buena, pero la base de soporte técnico y calidad continua es insuficiente para una solución que eventualmente podría ser usada por más de un equipo o institución.

## 4. Evidencias directas revisadas

- `README.md`: descripción del proyecto, stack tecnológico y alcance funcional.
- `backend/main.py`: API principal, endpoints y validaciones de acceso.
- `backend/infrastructure/db.py`: definición de modelos de base de datos y conexión con SQLAlchemy.
- `backend/application/useCases/cargar_datos_estudiantes.py`: carga de archivos CSV/Excel y validación de columnas.
- `backend/application/useCases/auditar_sesgo.py`: lógica de auditoría por subgrupo y criterio de umbral.
- `backend/application/useCases/login_usuario.py`: lógica de autenticación.
- `backend/infrastructure/adapters/output/usuario_repository_postgres.py`: hash SHA-256 para contraseñas.
- `backend/infrastructure/adapters/output/predictor_riesgo_xgboost.py`: modelo predictivo XGBoost y cálculo de SHAP.
- `frontend/src/App.js`: organización de menú y navegación principal.
- `frontend/src/api.js`: consumo de API REST.
- `frontend/src/pantallas/Login.js`: autenticación con retroalimentación.
- `frontend/src/pantallas/Registro.js`: registro de usuarios y validación básica.
- `frontend/src/pantallas/Dashboard.js`: vista principal con métricas, filtros y riesgos por nivel.
- `frontend/src/App.test.js`: prueba default de React que no cubre funcionalidad del dominio.

## 5. Funcionalidades implementadas, parcialmente implementadas y ausentes

### Funcionalidades implementadas
- Registro de usuarios.
- Inicio de sesión con validación básica.
- Carga de datos masivos desde CSV/Excel.
- Predicción de riesgo de abandono escolar individual y por lote.
- Visualización de estudiantes por nivel de riesgo.
- Explicación del riesgo con factores influyentes.
- Historial de predicciones e intervenciones.
- Auditoría de sesgo por género.
- Control de acceso a identidad con roles autorizados.

### Funcionalidades parcialmente implementadas
- Explicabilidad SHAP: existe infraestructura y cálculo de aportes, pero la documentación del proyecto indica que la integración completa sigue siendo una tarea en desarrollo.
- Gestión de roles: hay validación por rol para identidad, pero no se evidencia un sistema completo de permisos granularizado para todas las pantallas.
- UX de reportes y seguimiento: las pantallas existentes son funcionales, pero no se evidencia un conjunto completo de reportes exportables o análisis avanzado más allá del dashboard básico.

### Funcionalidades ausentes o no evidenciadas
- Pruebas automatizadas del negocio y el flujo de riesgo.
- Entorno de despliegue reproducible con variables de entorno y procedimientos de migración.
- Pipeline de CI/CD.
- Validación de accesibilidad y pruebas de usabilidad con estándares formales.
- Monitorización y observabilidad operativa (logs estructurados, métricas, alertas).
- Carga escalable y paginación del lado del servidor para grandes volúmenes de datos.

## 6. Brechas identificadas

1. Falta de pruebas automáticas relevantes al dominio del sistema.
2. Dependencia fuerte de variables de entorno y falta de configuración documentada completa.
3. Ausencia de políticas de seguridad más sólidas para acceso, autenticación y manejo de secretos.
4. Limitación en performance y escalabilidad para grandes volúmenes de estudiantes.
5. UX parcialmente adecuada, pero limitada en accesibilidad y validación guiada.
6. Ausencia de evidencia de monitoreo, recuperación ante fallos y operación en producción.

## 7. Riesgos detectados

- Riesgo de despliegue: `engine = create_engine(DATABASE_URL)` en `backend/infrastructure/db.py` requiere `DATABASE_URL` definido al importar el módulo; si no existe, el sistema puede fallar en arranque.
- Riesgo de disponibilidad: no hay manejo explícito de reintentos, timeouts, health checks ni tolerancia a caídas de base de datos.
- Riesgo de seguridad: el hash de contraseña usa SHA-256 sin salt y no se observan controles más avanzados de autenticación o sesiones robustas.
- Riesgo funcional: el flujo de auditoría y predicción depende de que el modelo XGBoost y SHAP estén presentes en la ruta esperada; si el artefacto no existe o cambia de ubicación, el sistema puede romperse.
- Riesgo de calidad: la prueba generada por CRA `frontend/src/App.test.js` no valida ni la lógica ni los flujos del proyecto, por lo que podría ocultar regresiones relevantes.
- Riesgo de escalabilidad: se asume carga completa de estudiantes en memoria para filtrar y visualizar en frontend.

## 8. Recomendaciones de alto nivel

1. Fortalecer pruebas automáticas: unitarias, de integración y de flujo crítico.
2. Documentar entorno y despliegue: variables de entorno, migraciones, instalación, datos de ejemplo y pasos de operación.
3. Mejorar seguridad: uso de autenticación más robusta, hashing seguro con salt, manejo de sesiones y políticas de permisos más explícitas.
4. Preparar la arquitectura para producción: health checks, logs, observabilidad y estrategias de recuperación ante fallos.
5. Revisar performance: paginación y consultas por lotes en backend para evitar carga masiva en memoria.
6. Mejorar accesibilidad y consistencia UX: navegación por teclado, labels semánticos y mensajes de validación más claros.
7. Consolidar el modelo de explicabilidad y auditoría: validar resultados con datasets reales y definir umbrales y procesos de revisión más formales.

## 9. Conclusión

El proyecto cumple con una base funcional clara y con varios objetivos de negocio bien planteados. Tiene una arquitectura razonablemente ordenada y un conjunto de características útiles para un sistema de apoyo a la decisión en riesgo de abandono escolar. Sin embargo, aún no alcanza un nivel de madurez suficiente para una operación institucional sin reforzar pruebas, seguridad, confiabilidad, performance y soporte técnico. El estado actual es más propio de un MVP funcional y validable que de un sistema completamente preparado para producción.
