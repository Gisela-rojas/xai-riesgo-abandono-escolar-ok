# Avance de implementación FURPS+

## Estado de la implementación

Este documento registra únicamente cambios y comprobaciones realizadas en el código. Las pruebas aprobadas fueron ejecutadas con el virtualenv indicado por el usuario en `C:\xampp\htdocs\xai-riesgo-backend\venv\Scripts\python.exe` y con npm para el frontend.

El PDF `Informe_XAI_con_FURPS_OWASP (2).pdf` no fue encontrado en el workspace.

## Cambios implementados

### FURPS-01: Validación y límites de carga

- Se mantienen CSV y XLSX como formatos compatibles.
- XLS quedó explícitamente rechazado porque el entorno virtual no tiene `xlrd`.
- El límite es de 10 MiB y 10 000 filas.
- Se rechazan columnas faltantes, filas vacías, IDs duplicados, valores no numéricos, asistencia fuera de 0-100, género distinto de F/M, cursos o inasistencias negativas y valores que no caben en los enteros PostgreSQL.
- Las respuestas HTTP son 400 para datos inválidos y 413 para archivos grandes.
- El frontend muestra el detalle devuelto por el backend y conserva la compatibilidad con cargas exitosas.

### FURPS-03: Transacciones de escritura

- El repositorio PostgreSQL envuelve las consultas y el `commit` de un lote en una transacción lógica.
- Ante una excepción, ejecuta `rollback`.
- Convierte el fallo interno en `EstudianteRepositoryError`.
- FastAPI devuelve un mensaje seguro al usuario y no expone la excepción técnica.
- No se modificaron tablas ni estructuras.

## Archivos modificados

- `backend/application/useCases/cargar_datos_estudiantes.py`
- `backend/infrastructure/adapters/output/estudiante_repository_postgres.py`
- `backend/main.py`
- `backend/tests/test_cargar_datos_estudiantes.py`
- `frontend/src/pantallas/CargarDatos.js`
- `frontend/src/api.js`
- `frontend/src/api.test.js`
- `docs/01_auditoria_furps.md`
- `docs/02_plan_furps.md`
- `docs/03_avance_implementacion_furps.md`

## Pruebas unitarias aprobadas

Las pruebas backend aprobadas cubren validación, formatos y transacciones:

1. Acepta 7 500 registros válidos.
2. Rechaza un archivo mayor de 10 MiB sin guardar.
3. Rechaza más de 10 000 filas sin guardar.
4. Rechaza asistencia fuera de 0-100 sin persistir.
5. Rechaza IDs duplicados dentro del archivo.
6. Rechaza extensiones no soportadas.
7. Rechaza XLS por falta de soporte real de `xlrd`.
8. Rechaza género distinto de F/M.
9. Rechaza cursos desaprobados negativos.
10. Rechaza inasistencias consecutivas negativas.
11. Ejecuta rollback y no devuelve éxito si falla el commit.
12. Backend mantiene un error seguro si también falla el rollback.
13. Lee y acepta un archivo XLSX real mediante openpyxl.

Las pruebas frontend aprobadas son:

1. Muestra el detalle de validación devuelto por el backend.
2. Muestra el mensaje de conexión cuando falla la petición.

Los casos incluidos actualmente en el workspace suman 13 pruebas backend y 2 pruebas frontend.

En el avance anterior se registraron 6 pruebas backend aprobadas y 2 pruebas frontend aprobadas. Esta iteración confirma esas 8 pruebas iniciales y añade casos focalizados adicionales.

## Comprobación real de formatos

- CSV: compatible mediante pandas; no requiere motor adicional propio.
- XLSX: compatible mediante openpyxl 3.1.5, instalado en el entorno virtual.
- XLS: no declarado compatible. La comprobación encontró que `xlrd` no está instalado en el entorno virtual.

## Pruebas de integración pendientes

No se realizaron pruebas de integración contra PostgreSQL real ni contra FastAPI ejecutándose como servidor. Pendientes:

- Validar que un commit real persista todo el lote una sola vez.
- Validar que una excepción SQL real haga rollback completo.
- Probar carga HTTP de un CSV y un XLSX válidos.
- Probar respuestas HTTP 400, 413 y 500.
- Medir memoria y tiempo reales con 7 500 registros.

No se modificaron OWASP, XGBoost, SHAP, tablas ni datos existentes.
