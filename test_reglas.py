import csv
import unittest

from phishcheck import BASE_DIR, leer_correo
from reglas import calcular_riesgo, regla_enlace, regla_remitente

PRUEBAS = BASE_DIR / "pruebas"


def correo(remitente="persona@bancoejemplo.test", cuerpo="Mensaje de prueba"):
    return {"remitente": remitente, "asunto": "Hola", "cuerpo": cuerpo}


class PruebasReglas(unittest.TestCase):
    def test_enlace_con_ip_suma_40(self):
        resultado = regla_enlace(correo(cuerpo="Entre a http://192.0.2.1/clave"))
        self.assertEqual(resultado, (40, "enlace"))

    def test_dominio_imitado_suma_40_y_el_real_no_suma(self):
        imitado = correo(cuerpo="http://bancoejemplo.verifica.test/clave")
        real = correo(cuerpo="https://www.bancoejemplo.test/cuenta")
        self.assertEqual(regla_enlace(imitado), (40, "enlace"))
        self.assertEqual(regla_enlace(real), (0, ""))

    def test_remitente_no_confiable_suma_30_y_el_confiable_no_suma(self):
        falso = correo(remitente="seguridad@bancoejemplo-verifica.test")
        self.assertEqual(regla_remitente(falso), (30, "remitente"))
        self.assertEqual(regla_remitente(correo()), (0, ""))


class PruebasDeteccion(unittest.TestCase):
    # Si este test falla al mejorar las reglas, actualizá también el README.
    def test_resultados_contra_las_etiquetas(self):
        grupos = {
            "detectados": [],
            "falsos_negativos": [],
            "falsos_positivos": [],
            "legitimos_correctos": [],
        }
        with (PRUEBAS / "etiquetas.csv").open(encoding="utf-8", newline="") as archivo:
            for fila in csv.DictReader(archivo):
                ruta = PRUEBAS / "correos" / fila["archivo"]
                _, nivel, _ = calcular_riesgo(leer_correo(ruta))
                # Un correo cuenta como marcado si su riesgo es MEDIO o ALTO.
                marcado = nivel != "BAJO"
                if fila["etiqueta"] == "phishing":
                    grupo = "detectados" if marcado else "falsos_negativos"
                else:
                    grupo = "falsos_positivos" if marcado else "legitimos_correctos"
                grupos[grupo].append(fila["archivo"])

        self.assertEqual(
            grupos["falsos_negativos"], ["correo_15.txt", "correo_19.txt"]
        )
        self.assertEqual(
            grupos["falsos_positivos"], ["correo_13.txt", "correo_16.txt"]
        )
        self.assertEqual(len(grupos["detectados"]), 18)
        self.assertEqual(len(grupos["legitimos_correctos"]), 8)


if __name__ == "__main__":
    unittest.main()
