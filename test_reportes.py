import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from phishcheck import crear_reporte

BAJO = "De: persona@bancoejemplo.test\nAsunto: Hola\n\nMensaje de prueba"
ALTO = "De: x@otro.test\nAsunto: Urgente\n\nEntre a http://192.0.2.1/clave"


class PruebasReportes(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.emails = Path(temporal.name) / "emails"
        self.emails.mkdir()
        self.reportes = Path(temporal.name) / "reportes"

    def correo(self, nombre, contenido=BAJO):
        ruta = self.emails / nombre
        ruta.write_text(contenido, encoding="utf-8")
        return ruta

    def ejecutar(self):
        ruta, _, fallidos = crear_reporte(self.emails, self.reportes)
        with ruta.open(encoding="utf-8", newline="") as archivo:
            filas = [(f["archivo"], f["riesgo"]) for f in csv.DictReader(archivo)]
        return ruta, filas, fallidos

    def test_cada_ejecucion_crea_un_csv_con_lo_que_sigue_en_emails(self):
        ruta_alto = self.correo("alto.txt", ALTO)
        ruta_bajo = self.correo("bajo.txt")
        primera, filas, _ = self.ejecutar()
        self.assertEqual(filas, [("alto.txt", "ALTO"), ("bajo.txt", "BAJO")])

        ruta_alto.unlink()
        segunda, filas, _ = self.ejecutar()
        self.assertEqual(filas, [("bajo.txt", "BAJO")])

        ruta_bajo.unlink()
        tercera, filas, _ = self.ejecutar()
        self.assertEqual(filas, [])
        self.assertEqual(
            sorted(self.reportes.iterdir()), [primera, segunda, tercera]
        )

    def test_correo_invalido_no_frena_a_los_demas(self):
        self.correo("a.txt", "")
        self.correo("b.txt")
        with patch("phishcheck.registrar_error"):
            self.assertEqual(self.ejecutar()[1:], ([("b.txt", "BAJO")], 1))


if __name__ == "__main__":
    unittest.main()
