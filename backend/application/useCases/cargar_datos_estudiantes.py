import math
from zipfile import BadZipFile

import pandas as pd
from openpyxl.utils.exceptions import InvalidFileException

from domain.entities.estudiante import Estudiante
from domain.ports.estudiante_repository_port import EstudianteRepositoryPort

COLUMNAS_REQUERIDAS = [
    "id_estudiante", "genero", "asistencia", "promedio_academico",
    "cursos_desaprobados", "inasistencias_consecutivas", "rendimiento_academico",
    "grado", "aula",
]

FORMATOS_VALIDOS = (".csv", ".xlsx")
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024
MAX_FILAS = 10_000
MAX_ENTERO_POSTGRES = 2_147_483_647


class ArchivoInvalidoError(ValueError):
    pass


class ArchivoDemasiadoGrandeError(ArchivoInvalidoError):
    pass


def _genero(valor, fila: int) -> str:
    texto = _texto(valor, "genero", fila, 1).upper()
    if texto not in {"F", "M"}:
        raise _fallo(
            f"Fila {fila}: 'genero' debe ser 'F' o 'M'."
        )
    return texto


def _fallo(mensaje: str) -> ArchivoInvalidoError:
    return ArchivoInvalidoError(mensaje)


def _numero(valor, columna: str, fila: int, opcional: bool = False):
    if pd.isna(valor):
        if opcional:
            return None
        raise _fallo(f"Fila {fila}: falta el valor de '{columna}'.")

    try:
        numero = float(valor)
    except (TypeError, ValueError, OverflowError) as error:
        raise _fallo(f"Fila {fila}: '{columna}' debe ser numérico.") from error

    if not math.isfinite(numero):
        raise _fallo(f"Fila {fila}: '{columna}' debe ser un número finito.")
    return numero


def _entero(valor, columna: str, fila: int, minimo: int = 0, maximo=None, opcional: bool = False):
    numero = _numero(valor, columna, fila, opcional=opcional)
    if numero is None:
        return None
    if not numero.is_integer():
        raise _fallo(f"Fila {fila}: '{columna}' debe ser un número entero.")

    resultado = int(numero)
    if resultado < minimo or (maximo is not None and resultado > maximo):
        raise _fallo(f"Fila {fila}: '{columna}' está fuera del rango permitido.")
    return resultado


def _texto(valor, columna: str, fila: int, maximo: int) -> str:
    if pd.isna(valor):
        raise _fallo(f"Fila {fila}: falta el valor de '{columna}'.")

    texto = str(valor).strip()
    if not texto:
        raise _fallo(f"Fila {fila}: falta el valor de '{columna}'.")
    if len(texto) > maximo:
        raise _fallo(
            f"Fila {fila}: '{columna}' supera el máximo de {maximo} caracteres."
        )
    return texto


class CargarDatosEstudiantesUseCase:
    def __init__(self, repositorio: EstudianteRepositoryPort):
        self.repositorio = repositorio

    def ejecutar(self, archivo) -> dict:
        nombre = getattr(archivo, "filename", None)
        if not nombre:
            raise _fallo("El archivo no tiene un nombre válido.")
        nombre = nombre.lower()

        if not nombre.endswith(FORMATOS_VALIDOS):
            if nombre.endswith(".xls"):
                raise _fallo(
                    "Formato XLS no compatible. Convierta el archivo a CSV o XLSX."
                )
            raise _fallo("Formato no soportado. Use CSV (.csv) o Excel XLSX (.xlsx).")

        archivo.file.seek(0, 2)
        tamano = archivo.file.tell()
        archivo.file.seek(0)
        if tamano > MAX_FILE_SIZE_BYTES:
            raise ArchivoDemasiadoGrandeError(
                "El archivo supera el límite permitido de 10 MiB."
            )

        try:
            if nombre.endswith(".csv"):
                df = pd.read_csv(archivo.file, nrows=MAX_FILAS + 1)
            else:
                df = pd.read_excel(archivo.file, nrows=MAX_FILAS + 1)
        except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError) as error:
            raise _fallo("No se pudo leer el CSV. Verifica que no esté vacío y use UTF-8.") from error
        except (ValueError, BadZipFile, InvalidFileException) as error:
            raise _fallo(
                "No se pudo leer el archivo Excel. Verifica que sea un libro válido."
            ) from error
        except ImportError as error:
            raise _fallo(
                "No se pudo leer este formato Excel. Guárdalo como .xlsx e inténtalo de nuevo."
            ) from error

        faltantes = [columna for columna in COLUMNAS_REQUERIDAS if columna not in df.columns]
        if faltantes:
            raise _fallo(f"Faltan columnas requeridas: {', '.join(faltantes)}.")
        if df.empty:
            raise _fallo("El archivo no contiene filas de estudiantes.")
        if len(df) > MAX_FILAS:
            raise _fallo(
                f"El archivo supera el límite de {MAX_FILAS:,} filas de datos."
            )

        estudiantes = []
        ids_vistos = set()
        for numero_fila, valores in enumerate(df.itertuples(index=False, name=None), start=2):
            fila = dict(zip(df.columns, valores))
            id_estudiante = _entero(
                fila["id_estudiante"], "id_estudiante", numero_fila,
                minimo=1, maximo=MAX_ENTERO_POSTGRES,
            )
            if id_estudiante in ids_vistos:
                raise _fallo(
                    f"Fila {numero_fila}: el id_estudiante {id_estudiante} está duplicado "
                    "en el archivo."
                )
            ids_vistos.add(id_estudiante)

            asistencia = _numero(fila["asistencia"], "asistencia", numero_fila)
            if asistencia < 0 or asistencia > 100:
                raise _fallo(
                    f"Fila {numero_fila}: 'asistencia' debe estar entre 0 y 100."
                )

            promedio = _numero(
                fila["promedio_academico"], "promedio_academico",
                numero_fila, opcional=True,
            )
            if promedio is not None and abs(promedio) > 999.99:
                raise _fallo(
                    f"Fila {numero_fila}: 'promedio_academico' supera el rango "
                    "almacenable."
                )

            genero = _genero(fila["genero"], numero_fila)
            rendimiento = _texto(
                fila["rendimiento_academico"], "rendimiento_academico",
                numero_fila, 20,
            )
            grado = _texto(fila["grado"], "grado", numero_fila, 5)
            aula = _texto(fila["aula"], "aula", numero_fila, 5)
            abandono = (
                _entero(
                    fila["abandono"], "abandono", numero_fila,
                    minimo=0, maximo=1, opcional=True,
                )
                if "abandono" in df.columns
                else None
            )

            estudiantes.append(Estudiante(
                id_estudiante=id_estudiante,
                genero=genero,
                asistencia=asistencia,
                promedio_academico=promedio,
                cursos_desaprobados=_entero(
                    fila["cursos_desaprobados"], "cursos_desaprobados",
                    numero_fila, maximo=MAX_ENTERO_POSTGRES,
                ),
                inasistencias_consecutivas=_entero(
                    fila["inasistencias_consecutivas"],
                    "inasistencias_consecutivas", numero_fila,
                    maximo=MAX_ENTERO_POSTGRES,
                ),
                rendimiento_academico=rendimiento,
                grado=grado,
                aula=aula,
                abandono=abandono,
            ))

        total = self.repositorio.guardar_lote(estudiantes)
        return {"exito": True, "registros_guardados": total}
