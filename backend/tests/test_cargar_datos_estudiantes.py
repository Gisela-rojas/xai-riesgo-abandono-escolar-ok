import io
import unittest
from types import SimpleNamespace

import pandas as pd
from openpyxl import Workbook

from application.useCases.cargar_datos_estudiantes import (
    MAX_FILE_SIZE_BYTES,
    MAX_FILAS,
    ArchivoDemasiadoGrandeError,
    ArchivoInvalidoError,
    CargarDatosEstudiantesUseCase,
)
from infrastructure.adapters.output.estudiante_repository_postgres import (
    EstudianteRepositoryError,
    EstudianteRepositoryPostgres,
)
from infrastructure.db import EstudianteModel


COLUMNAS = [
    "id_estudiante", "genero", "asistencia", "promedio_academico",
    "cursos_desaprobados", "inasistencias_consecutivas", "rendimiento_academico",
    "grado", "aula",
]


class RepositorioFalso:
    def __init__(self):
        self.estudiantes_guardados = None

    def guardar_lote(self, estudiantes):
        self.estudiantes_guardados = estudiantes
        return len(estudiantes)


def crear_archivo(contenido: bytes, nombre: str = "estudiantes.csv"):
    return SimpleNamespace(filename=nombre, file=io.BytesIO(contenido))


def crear_csv(cantidad: int = 1, asistencia: str = "92.5") -> bytes:
    filas = [",".join(COLUMNAS)]
    filas.extend(
        f"{indice},F,{asistencia},15,1,2,medio,2,A"
        for indice in range(1, cantidad + 1)
    )
    return "\n".join(filas).encode("utf-8")


class CargarDatosEstudiantesTests(unittest.TestCase):
    def setUp(self):
        self.repositorio = RepositorioFalso()
        self.caso = CargarDatosEstudiantesUseCase(self.repositorio)

    def test_acepta_los_7500_registros_del_volumen_de_referencia(self):
        resultado = self.caso.ejecutar(crear_archivo(crear_csv(7500)))

        self.assertEqual(resultado, {"exito": True, "registros_guardados": 7500})
        self.assertEqual(len(self.repositorio.estudiantes_guardados), 7500)

    def test_rechaza_archivo_que_supera_el_limite_de_bytes_sin_guardar(self):
        archivo = crear_archivo(b"x" * (MAX_FILE_SIZE_BYTES + 1))

        with self.assertRaises(ArchivoDemasiadoGrandeError):
            self.caso.ejecutar(archivo)

        self.assertIsNone(self.repositorio.estudiantes_guardados)

    def test_rechaza_archivo_que_supera_el_limite_de_filas_sin_guardar(self):
        archivo = crear_archivo(crear_csv(MAX_FILAS + 1))

        with self.assertRaisesRegex(ArchivoInvalidoError, "límite"):
            self.caso.ejecutar(archivo)

        self.assertIsNone(self.repositorio.estudiantes_guardados)

    def test_rechaza_valores_invalidos_y_no_persiste_parcialmente(self):
        archivo = crear_archivo(crear_csv(2, asistencia="101"))

        with self.assertRaisesRegex(ArchivoInvalidoError, "asistencia"):
            self.caso.ejecutar(archivo)

        self.assertIsNone(self.repositorio.estudiantes_guardados)

    def test_rechaza_ids_duplicados_dentro_del_archivo(self):
        encabezado = ",".join(COLUMNAS)
        fila = "1,F,92.5,15,1,2,medio,2,A"
        archivo = crear_archivo(f"{encabezado}\n{fila}\n{fila}".encode("utf-8"))

        with self.assertRaisesRegex(ArchivoInvalidoError, "duplicado"):
            self.caso.ejecutar(archivo)

        self.assertIsNone(self.repositorio.estudiantes_guardados)

    def test_rechaza_extensiones_no_soportadas(self):
        archivo = crear_archivo(crear_csv(), "estudiantes.txt")

        with self.assertRaisesRegex(ArchivoInvalidoError, "Formato no soportado"):
            self.caso.ejecutar(archivo)

        self.assertIsNone(self.repositorio.estudiantes_guardados)

    def test_rechaza_xls_por_falta_de_dependencia_soportada(self):
        archivo = crear_archivo(b"contenido legacy", "estudiantes.xls")

        with self.assertRaisesRegex(ArchivoInvalidoError, "XLS no compatible"):
            self.caso.ejecutar(archivo)

        self.assertIsNone(self.repositorio.estudiantes_guardados)

    def test_rechaza_genero_fuera_de_f_y_m(self):
        archivo = crear_archivo(crear_csv(1, asistencia="92.5").replace(b",F,", b",X,", 1))

        with self.assertRaisesRegex(ArchivoInvalidoError, "'genero'.*F.*M"):
            self.caso.ejecutar(archivo)

        self.assertIsNone(self.repositorio.estudiantes_guardados)

    def test_rechaza_cursos_desaprobados_negativos(self):
        encabezado = ",".join(COLUMNAS)
        fila = "1,F,92.5,15,-1,2,medio,2,A"
        archivo = crear_archivo(f"{encabezado}\n{fila}".encode("utf-8"))

        with self.assertRaisesRegex(ArchivoInvalidoError, "cursos_desaprobados"):
            self.caso.ejecutar(archivo)

        self.assertIsNone(self.repositorio.estudiantes_guardados)

    def test_rechaza_inasistencias_consecutivas_negativas(self):
        encabezado = ",".join(COLUMNAS)
        fila = "1,F,92.5,15,1,-1,medio,2,A"
        archivo = crear_archivo(f"{encabezado}\n{fila}".encode("utf-8"))

        with self.assertRaisesRegex(ArchivoInvalidoError, "inasistencias_consecutivas"):
            self.caso.ejecutar(archivo)

        self.assertIsNone(self.repositorio.estudiantes_guardados)

    def test_lee_xlsx_con_openpyxl(self):
        libro = Workbook()
        hoja = libro.active
        hoja.append(COLUMNAS)
        hoja.append([
            1, "F", 92.5, 15.0, 1, 2, "medio", "2", "A",
        ])
        contenido = io.BytesIO()
        libro.save(contenido)

        archivo = crear_archivo(contenido.getvalue(), "estudiantes.xlsx")
        resultado = self.caso.ejecutar(archivo)

        self.assertEqual(resultado, {"exito": True, "registros_guardados": 1})
        self.assertEqual(len(self.repositorio.estudiantes_guardados), 1)


class ConsultaFalsa:
    def __init__(self, resultado):
        self.resultado = resultado

    def filter(self, *_args):
        return self

    def first(self):
        return self.resultado


class SesionQueFalla:
    def __init__(self, commit_error=True, rollback_error=False):
        self.commit_error = commit_error
        self.rollback_error = rollback_error
        self.rollback_llamado = False
        self.commit_llamado = False
        self.agregados = []

    def query(self, _modelo):
        return ConsultaFalsa(None)

    def add(self, modelo):
        self.agregados.append(modelo)

    def commit(self):
        self.commit_llamado = True
        if self.commit_error:
            raise RuntimeError("fallo SQL simulado")

    def rollback(self):
        self.rollback_llamado = True
        if self.rollback_error:
            raise RuntimeError("fallo de rollback simulado")


class TransaccionEstudianteTests(unittest.TestCase):
    def test_commit_falla_ejecuta_rollback_y_no_reporta_exito(self):
        sesion = SesionQueFalla(commit_error=True)
        repositorio = EstudianteRepositoryPostgres(sesion)
        from domain.entities.estudiante import Estudiante

        datos = Estudiante(
            id_estudiante=1,
            genero="F",
            asistencia=92.5,
            promedio_academico=15.0,
            cursos_desaprobados=1,
            inasistencias_consecutivas=2,
            rendimiento_academico="medio",
            grado="2",
            aula="A",
        )

        with self.assertRaises(EstudianteRepositoryError):
            repositorio.guardar_lote([datos])

        self.assertTrue(sesion.rollback_llamado)
        self.assertTrue(sesion.commit_llamado)

    def test_fallo_de_rollback_sigue_devolviendo_error_seguro(self):
        sesion = SesionQueFalla(commit_error=True, rollback_error=True)
        repositorio = EstudianteRepositoryPostgres(sesion)
        from domain.entities.estudiante import Estudiante

        datos = Estudiante(
            id_estudiante=1,
            genero="M",
            asistencia=80.0,
            promedio_academico=14.0,
            cursos_desaprobados=0,
            inasistencias_consecutivas=1,
            rendimiento_academico="alto",
            grado="3",
            aula="B",
        )

        with self.assertRaises(EstudianteRepositoryError):
            repositorio.guardar_lote([datos])

        self.assertTrue(sesion.rollback_llamado)


if __name__ == "__main__":
    unittest.main()
