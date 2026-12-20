import logging
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "errores.log"


def leer_correo(ruta: str | Path) -> dict[str, str]:
    ruta = Path(ruta)
    contenido = ruta.read_text(encoding="utf-8")

    if not contenido.strip():
        raise ValueError("el archivo está vacío")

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


def leer_todos(carpeta: str | Path) -> tuple[list[dict[str, str]], int]:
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


def main() -> None:
    correos, fallidos = leer_todos(BASE_DIR / "emails")
    print(f"Correos leídos correctamente: {len(correos)}")
    print(correos)
    print(f"Correos fallidos: {fallidos}")


if __name__ == "__main__":
    main()
