# Se usan módulos estándar para escribir CSV, registrar errores y manejar rutas.
import csv
import logging
from datetime import datetime
from pathlib import Path

from reglas import calcular_riesgo


# Estas rutas apuntan a archivos dentro de la carpeta del proyecto.
BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "errores.log"
CARPETA_REPORTES = BASE_DIR / "reportes"
COLUMNAS_REPORTE = ["archivo", "puntaje", "riesgo", "razones"]


# Lee un correo con encabezados De y Asunto, y devuelve sus partes en un diccionario.
def leer_correo(ruta: str | Path) -> dict[str, str]:
    ruta = Path(ruta)
    contenido = ruta.read_text(encoding="utf-8")

    if not contenido.strip():
        raise ValueError("el archivo está vacío")

    # Se separan el remitente y el asunto del cuerpo usando la línea vacía como límite.
    remitente = None
    asunto = None
    cuerpo = []
    leyendo_encabezados = True

    for linea in contenido.splitlines():
        if leyendo_encabezados:
            if not linea.strip():
                leyendo_encabezados = False
            elif linea.startswith("De:"):
                if remitente is not None:
                    raise ValueError("el remitente aparece más de una vez")
                remitente = linea.partition(":")[2].strip()
            elif linea.startswith("Asunto:"):
                if asunto is not None:
                    raise ValueError("el asunto aparece más de una vez")
                asunto = linea.partition(":")[2].strip()
            else:
                raise ValueError("formato mal formado en los encabezados")
        else:
            cuerpo.append(linea)

    if not remitente or not asunto:
        raise ValueError("falta el remitente o el asunto")

    cuerpo_texto = "\n".join(cuerpo).strip()
    if not cuerpo_texto:
        raise ValueError("falta el cuerpo del correo")

    return {
        "archivo": ruta.name,
        "remitente": remitente,
        "asunto": asunto,
        "cuerpo": cuerpo_texto,
    }


# Guarda en errores.log los archivos que no se pueden leer o tienen formato incorrecto.
def registrar_error(ruta: Path, error: Exception) -> None:
    logger = logging.getLogger("phishcheck")
    logger.setLevel(logging.ERROR)
    logger.propagate = False

    if not logger.handlers:
        manejador = logging.FileHandler(LOG_FILE, encoding="utf-8")
        manejador.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        )
        logger.addHandler(manejador)

    logger.error("%s: %s", ruta.name, error)


# Lee todos los .txt de una carpeta y cuenta los que tienen errores.
def leer_todos_los_correos(carpeta: str | Path) -> tuple[list[dict[str, str]], int]:
    carpeta = Path(carpeta)
    if not carpeta.exists():
        raise SystemExit(f"Error: no existe la carpeta de correos: {carpeta}")
    if not carpeta.is_dir():
        raise SystemExit(f"Error: la ruta no es una carpeta: {carpeta}")

    correos = []
    fallidos = 0

    for ruta in sorted(carpeta.glob("*.txt")):
        try:
            correos.append(leer_correo(ruta))
        except (OSError, ValueError) as error:
            registrar_error(ruta, error)
            fallidos += 1

    return correos, fallidos


# Publica el reporte solo después de terminar de escribirlo.
def _guardar_reporte(ruta: Path, resultados: list[dict[str, str]]) -> None:
    temporal = ruta.with_suffix(".tmp")
    creado = False
    try:
        with temporal.open("x", newline="", encoding="utf-8") as archivo_csv:
            creado = True
            escritor = csv.DictWriter(archivo_csv, fieldnames=COLUMNAS_REPORTE)
            escritor.writeheader()
            escritor.writerows(resultados)
        temporal.rename(ruta)
    finally:
        if creado and temporal.exists():
            temporal.unlink()


# Analiza todo lo que hay en emails/ y crea un CSV nuevo con fecha y hora.
def crear_reporte(
    carpeta: str | Path = BASE_DIR / "emails",
    carpeta_reportes: str | Path = CARPETA_REPORTES,
) -> tuple[Path, list[dict[str, str]], int]:
    carpeta_reportes = Path(carpeta_reportes)
    carpeta_reportes.mkdir(parents=True, exist_ok=True)

    correos, fallidos = leer_todos_los_correos(carpeta)
    resultados = []

    for correo in correos:
        puntaje, riesgo, razones = calcular_riesgo(correo)
        resultados.append(
            {
                "archivo": correo["archivo"],
                "puntaje": str(puntaje),
                "riesgo": riesgo,
                "razones": razones,
            }
        )

    nombre = datetime.now().strftime("reporte_%Y-%m-%d_%H-%M-%S-%f.csv")
    ruta_reporte = carpeta_reportes / nombre
    _guardar_reporte(ruta_reporte, resultados)
    return ruta_reporte, resultados, fallidos


# Crea el reporte y muestra en consola los resultados y el resumen por riesgo.
def main() -> None:
    ruta, resultados, fallidos = crear_reporte()
    print(f"Reporte guardado en {ruta}")
    print(f"PhishCheck - {len(resultados)} correos analizados")
    print("ARCHIVO        PUNTOS  RIESGO  RAZONES")
    conteos = {"ALTO": 0, "MEDIO": 0, "BAJO": 0}

    for resultado in resultados:
        puntaje = int(resultado["puntaje"])
        riesgo = resultado["riesgo"]
        conteos[riesgo] += 1
        print(
            f"{resultado['archivo']:<15} {puntaje:>6}  "
            f"{riesgo:<5}  {resultado['razones']}"
        )

    print(
        f"Alto: {conteos['ALTO']} | Medio: {conteos['MEDIO']} | "
        f"Bajo: {conteos['BAJO']}"
    )
    print(f"Correos fallidos: {fallidos}")


# Ejecuta el resumen solo al iniciar este archivo directamente.
if __name__ == "__main__":
    main()
