# PhishCheck

PhishCheck lee correos, busca señales de phishing y le asigna a cada uno un
riesgo ALTO, MEDIO o BAJO, con las razones. Python analiza y UiPath mueve los
peligrosos a cuarentena, para decidir qué revisar primero (triage).

Todos los correos son sintéticos: marcas ficticias y dominios `.test` o
`.example`. No reemplaza una herramienta de seguridad real.

![Salida de PhishCheck con los 30 correos de prueba](docs/salida.png)

## Instalación

Necesitas Python 3.10 o superior.

```powershell
git clone https://github.com/LuiAlv2502/phishcheck.git
cd phishcheck
pip install -r requirements.txt
```

Hoy el proyecto usa solo la librería estándar, así que `requirements.txt` no
instala ningún paquete.

El alcance y la arquitectura están en
[docs/requerimientos.md](docs/requerimientos.md).

## Probarlo

`emails/` empieza vacía. Copia los correos de prueba y ejecuta el análisis:

```powershell
Copy-Item pruebas\correos\*.txt emails\
python phishcheck.py
```

Salida (recortada):

```
PhishCheck - 30 correos analizados
ARCHIVO        PUNTOS  RIESGO  RAZONES
correo_03.txt       40  MEDIO  enlace
correo_05.txt        0  BAJO   -
correo_06.txt      100  ALTO   urgencia, enlace, remitente
...
Alto: 8 | Medio: 12 | Bajo: 10
Correos fallidos: 0
```

## Cómo calcula el riesgo

| Regla | Puntos | Qué busca |
|---|---|---|
| Urgencia | 30 | Frases como "urgente" o "cuenta suspendida" |
| Enlace | 40 | Una dirección IP o un dominio que imita a uno confiable |
| Remitente | 30 | Un dominio fuera de la lista de confianza |

De 0 a 29 es BAJO, de 30 a 59 MEDIO y de 60 a 100 ALTO.

## Resultados

Con 30 correos etiquetados (20 de phishing y 10 legítimos), contando como
marcado todo lo que sale MEDIO o ALTO:

| | Marcado | No marcado |
|---|---|---|
| **Phishing** | 18 detectados | 2 falsos negativos |
| **Legítimo** | 2 falsos positivos | 8 correctos |

- **Falsos negativos** (`correo_15`, `correo_19`): vienen de un dominio
  confiable, sin enlaces ni frases de urgencia. Piden tarjetas de regalo y una
  contraseña, algo que ninguna regla busca.
- **Falsos positivos** (`correo_13`, `correo_16`): un enlace legítimo a la
  intranet por IP y un aviso de mantenimiento que dice "es urgente".
- De los 18 detectados, 8 son ALTO y van a `cuarentena/`. Los otros 10 son MEDIO
  y van a `procesados/`, así que todavía necesitan que alguien los revise.

Las reglas se construyeron con estos mismos correos, así que los números no
predicen cómo le iría con correos nuevos.

## Pruebas

```powershell
python -m unittest
```

Las pruebas cubren las reglas de enlace y remitente, los reportes y los
resultados de la tabla anterior, calculados contra `pruebas/etiquetas.csv`.

## Limitaciones y mejoras

- La urgencia se busca como texto exacto, así que "urgente" también marca
  correos legítimos.
- Exigir más que una señal débil (30 puntos) para llegar a MEDIO quitaría 1 falso
  positivo, pero dejaría pasar 7 correos de phishing que hoy se detectan. Antes
  hay que sumar señales, como pedidos de contraseñas o datos personales, y
  ajustar los pesos.
- Falta medir con una segunda ronda de correos nuevos y más difíciles.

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
4. Pendiente: esperar el intervalo elegido y repetir, sin ejecutar dos ciclos a
   la vez. Por ahora, cada ciclo se inicia a mano.

Si UiPath falla a mitad de camino, los correos que no se movieron siguen en
`emails/` y aparecen en el siguiente CSV. Cada correo necesita un nombre único
para no chocar con otro ya movido. Los correos vacíos o mal formados no entran
en el CSV: quedan en `emails/` y se registran en `errores.log`.

`phishcheck.py` usa el mismo proceso, también crea un CSV y muestra el resumen
en consola.
