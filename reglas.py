# re permite encontrar frases, dominios e IPs dentro del texto del correo.
import re


# Frases que indican presión o urgencia, en español e inglés.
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

# Dominios ficticios que se consideran confiables para este proyecto.
DOMINIOS_CONFIABLES = {
    "tiendaejemplo.example",
    "empresaejemplo.test",
    "bancoejemplo.test",
    "congresoejemplo.example",
    "telcoejemplo.example",
    "nubeejemplo.test",
}

# Patrones para extraer dominios de enlaces y reconocer direcciones IPv4.
URL_RE = re.compile(r"https?://([a-z0-9.-]+)", re.IGNORECASE)
IPV4_RE = re.compile(r"\d{1,3}(?:\.\d{1,3}){3}")


# Suma 30 puntos si el asunto o el cuerpo contiene alguna frase de urgencia.
def regla_urgencia(correo: dict[str, str]) -> tuple[int, str]:
    texto = f"{correo['asunto']} {correo['cuerpo']}".lower()

    if any(frase in texto for frase in FRASES_URGENCIA):
        return 30, "urgencia"

    return 0, ""


# Verifica que una dirección tenga cuatro números y que cada uno esté entre 0 y 255.
def _es_direccion_ipv4(host: str) -> bool:
    if not IPV4_RE.fullmatch(host):
        return False

    return all(int(octeto) <= 255 for octeto in host.split("."))


# Detecta nombres de dominio que usan una marca confiable sin ser ese dominio real.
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


# Suma 40 puntos si un enlace usa una IP o imita un dominio confiable.
def regla_enlace(correo: dict[str, str]) -> tuple[int, str]:
    texto = f"{correo['asunto']} {correo['cuerpo']}"

    for host in URL_RE.findall(texto):
        host = host.lower().rstrip(".")
        if _es_direccion_ipv4(host) or _imita_dominio_confiable(host):
            return 40, "enlace"

    return 0, ""


# Suma 30 puntos si el dominio del remitente no está en la lista confiable.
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


# Combina las reglas y convierte el puntaje total en BAJO, MEDIO o ALTO.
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
