import re


FRASES_URGENCIA = [
    "urgente",
    "cuenta suspendida",
    "actúe ya",
    "actue ya",
    "de inmediato",
    "acción inmediata",
    "accion inmediata",
    "último aviso",
    "ultimo aviso",
    "en 12 horas",
    "en 24 horas",
    "urgent",
    "account suspended",
    "act now",
    "act immediately",
    "immediate action",
    "final notice",
    "within 12 hours",
    "within 24 hours",
]

DOMINIOS_CONFIABLES = {
    "tiendaejemplo.example",
    "empresaejemplo.test",
    "bancoejemplo.test",
    "congresoejemplo.example",
    "telcoejemplo.example",
    "nubeejemplo.test",
}

URL_RE = re.compile(r"https?://([a-z0-9.-]+)", re.IGNORECASE)
IPV4_RE = re.compile(r"\d{1,3}(?:\.\d{1,3}){3}")


def regla_urgencia(correo: dict[str, str]) -> tuple[int, str]:
    texto = f"{correo['asunto']} {correo['cuerpo']}".lower()

    if any(frase in texto for frase in FRASES_URGENCIA):
        return 30, "urgencia"

    return 0, ""


def _es_direccion_ipv4(host: str) -> bool:
    if not IPV4_RE.fullmatch(host):
        return False

    return all(int(octeto) <= 255 for octeto in host.split("."))


def _imita_dominio_confiable(host: str) -> bool:
    if any(
        host == dominio or host.endswith(f".{dominio}")
        for dominio in DOMINIOS_CONFIABLES
    ):
        return False

    for dominio in DOMINIOS_CONFIABLES:
        marca = dominio.split(".", 1)[0]
        if re.search(rf"(^|[.-]){re.escape(marca)}([.-]|$)", host):
            return True

    return False


def regla_enlace(correo: dict[str, str]) -> tuple[int, str]:
    texto = f"{correo['asunto']} {correo['cuerpo']}"

    for host in URL_RE.findall(texto):
        host = host.lower().rstrip(".")
        if _es_direccion_ipv4(host) or _imita_dominio_confiable(host):
            return 40, "enlace"

    return 0, ""


def regla_remitente(correo: dict[str, str]) -> tuple[int, str]:
    remitente = correo["remitente"].strip().lower()
    if "@" not in remitente:
        return 30, "remitente"

    dominio = remitente.rsplit("@", 1)[1].rstrip(".")
    if any(
        dominio == confiable or dominio.endswith(f".{confiable}")
        for confiable in DOMINIOS_CONFIABLES
    ):
        return 0, ""

    return 30, "remitente"


def calcular_riesgo(correo: dict[str, str]) -> tuple[int, str, str]:
    puntaje = 0
    razones = []

    for regla in (regla_urgencia, regla_enlace, regla_remitente):
        puntos, razon = regla(correo)
        puntaje += puntos
        if razon:
            razones.append(razon)

    if puntaje < 30:
        nivel = "BAJO"
    elif puntaje < 60:
        nivel = "MEDIO"
    else:
        nivel = "ALTO"

    return puntaje, nivel, ", ".join(razones) or "-"
