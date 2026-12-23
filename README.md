# PhishCheck
Automatiza la primera revision de correos sospechosos (triage de phishing).

## Generar el reporte para UiPath

Desde la carpeta del proyecto, ejecuta:

```powershell
python reporte.py
```

`emails/` es la bandeja de entrada: todo lo que está ahí está pendiente. Cada
ejecución analiza esos correos y crea en `reportes/` un CSV nuevo, con fecha y
hora en el nombre y las columnas `archivo`, `puntaje`, `riesgo` y `razones`. Si
no hay correos, el CSV tiene solo los encabezados.

Los CSV son la bitácora: el script no los lee, así que borrar uno no afecta los
análisis siguientes.

### Flujo de UiPath

1. Ejecutar `main()` de `reporte.py` con **Python Scope**.
2. Leer con **Read CSV** el archivo más reciente de `reportes/`.
3. Por cada fila, mover el correo fuera de `emails/`:
   - riesgo `ALTO`: a `cuarentena/`;
   - riesgo `MEDIO` o `BAJO`: a `procesados/`.
4. Esperar el intervalo elegido y repetir, sin ejecutar dos ciclos a la vez.

Si UiPath falla a mitad de camino, los correos que no se movieron siguen en
`emails/` y aparecen en el siguiente CSV. Cada correo necesita un nombre único
para no chocar con otro ya movido. Los correos vacíos o mal formados no entran
en el CSV: quedan en `emails/` y se registran en `errores.log`.

`phishcheck.py` usa el mismo proceso, también crea un CSV y muestra el resumen
en consola.
