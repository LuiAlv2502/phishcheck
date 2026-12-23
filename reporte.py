# Se reutiliza el analizador común para no duplicar las reglas.
from phishcheck import crear_reporte


# UiPath llama a esta función: crea un CSV nuevo e informa el resultado.
def main() -> None:
    ruta, resultados, fallidos = crear_reporte()
    print(f"Reporte guardado en {ruta}")
    print(f"Correos analizados: {len(resultados)} | Correos fallidos: {fallidos}")


# Ejecuta el reporte solo cuando este archivo se inicia directamente.
if __name__ == "__main__":
    main()
