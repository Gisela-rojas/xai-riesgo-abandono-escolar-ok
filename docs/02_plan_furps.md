# Plan de implementación FURPS+

Este plan prioriza las brechas observadas en el código y los énfasis del informe descritos por el usuario. El PDF citado no estaba disponible en el workspace; sus porcentajes se consideran referencia proporcionada, no verificación documental.

| Prioridad | ID | Mejora | Archivos principales | Criterio de aceptación |
|---:|---|---|---|---|
| 1 | FURPS-01 | Acotar y validar importaciones CSV/Excel; errores de validación comprensibles | `backend/application/useCases/cargar_datos_estudiantes.py`, `backend/main.py`, `frontend/src/api.js`, `frontend/src/pantallas/CargarDatos.js` | Hasta 10 MiB y 10 000 filas; soporta al menos 7 500 registros válidos; entradas inválidas no llaman al repositorio; API devuelve 400/413; UI muestra detalle claro. |
| 2 | FURPS-02 | Paginación de servidor para listados/resultados que cargan conjuntos completos | `backend/main.py`, `backend/infrastructure/adapters/output/estudiante_repository_postgres.py`, `frontend/src/api.js`, `frontend/src/pantallas/Dashboard.js` y consumidores | Respuestas acotadas, parámetros validados, filtros y navegación actuales preservados. |
| 3 | FURPS-03 | Atomicidad y comunicación segura de fallos de escritura | Repositorios PostgreSQL y endpoints actuales | Fallo durante escritura no deja cambios parciales; respuestas no exponen errores internos. |
| 4 | FURPS-04 | Pruebas automatizadas de negocio e integración | `backend/tests/`, `frontend/src/` | Pruebas focalizadas cubren cargas, errores, transacciones, paginación y estados UI; resultados ejecutados y registrados. |
| 5 | FURPS-05 | Feedback UX, estados vacíos y accesibilidad básica | Pantallas de carga, dashboard, login, registro, historial y auditoría | Acciones principales utilizables por teclado; mensajes y estados anunciables y comprensibles. |
| 6 | FURPS-06 | Verificación de documentación de soporte | `README.md` y documentación operativa si hace falta | Instrucciones confirmadas en entorno limpio; no modificar soporte si la verificación demuestra que cumple. |

## Reglas de implementación

- Ejecutar una prioridad por iteración y detenerse para autorización antes de iniciar la siguiente.
- Mantener arquitectura hexagonal, tablas, datos existentes, tecnologías y reglas XGBoost/SHAP.
- Cada mejora debe incluir pruebas del criterio de aceptación y un registro de resultados reales en `docs/03_avance_implementacion_furps.md`.
- No se considera implementada una mejora por existir solo en este plan o en la documentación.
