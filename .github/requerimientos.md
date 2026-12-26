# PhishCheck – Requerimientos

## 1. Propósito

PhishCheck automatiza la **primera revisión de correos sospechosos**. Lee correos sintéticos, busca señales de phishing, asigna un nivel de riesgo, explica el porqué, aísla los peligrosos y lo muestra todo en un panel.

Ayuda a decidir **qué revisar primero (triage)**. No reemplaza una herramienta de seguridad real.

## 2. Arquitectura

```
Generador de ataques simulados → emails/ → PhishCheck (Python) → reportes/*.csv
                                                                     │
                                          UiPath (ALTO a cuarentena/, el resto a procesados/)
                                                                     │
                                                       Dashboard (Streamlit)
```

| Componente | Rol |
|---|---|
| Generador | Ataca (genera correos sintéticos) |
| Python (`phishcheck.py`, `reglas.py`, `reporte.py`) | Lee los correos de `emails/`, aplica reglas y genera un CSV por ejecución |
| UiPath | Opera y actúa |
| Dashboard (`dashboard.py`) | Muestra |

## 3. Requerimientos funcionales

| ID | Requerimiento | Estado |
|---|---|---|
| RF-01 | Leer todos los `.txt` de `emails/` (remitente, asunto, cuerpo). | [x] |
| RF-02 | **Regla de urgencia (30 puntos):** frases como "urgente", "cuenta suspendida". | [x] |
| RF-03 | **Regla de enlaces (40 puntos):** direcciones IP o dominios que imitan a otros. | [x] |
| RF-04 | **Regla de remitente (30 puntos):** dominio fuera de la lista de confianza. | [x] |
| RF-05 | Calcular el nivel de riesgo: 0-29 **BAJO**, 30-59 **MEDIO**, 60-100 **ALTO**. | [x] |
| RF-06 | Generar en cada ejecución un CSV fechado en `reportes/` con archivo, puntaje, riesgo y razones de todos los correos que están en `emails/`. | [x] |
| RF-07 | Mostrar un resumen en consola. | [x] |
| RF-08 | **Modo vigilancia:** revisar `emails/` cada pocos segundos y analizar solo los archivos nuevos. | [ ] |
| RF-09 | **Cuarentena:** mover los correos de riesgo ALTO a `cuarentena/` y los demás a `procesados/` (lo hace UiPath). | [ ] |
| RF-10 | **Dashboard** con contadores, tabla, gráfico, lista de cuarentena y métricas de detección. | [ ] |

## 4. Requerimientos no funcionales

| ID | Requerimiento | Estado |
|---|---|---|
| RNF-01 | Archivo vacío o mal formado: registrar en `errores.log` y continuar. | [x] |
| RNF-02 | Carpeta inexistente: mensaje claro y terminar. | [x] |
| RNF-03 | Rendimiento: analizar 30 correos en menos de 5 segundos. | [ ] |
| RNF-04 | Todo corre local; solo datos sintéticos. | [ ] |
| RNF-05 | La API key (si se usa) va en una variable de entorno, nunca en el código ni en GitHub. | [ ] |

## 5. Salida esperada en consola

```
PhishCheck - 4 correos analizados
ARCHIVO        PUNTOS  RIESGO  RAZONES
correo_01.txt     100  ALTO    urgencia, enlace, remitente
correo_02.txt      70  ALTO    enlace, remitente
correo_03.txt      30  MEDIO   urgencia
correo_04.txt       0  BAJO    -
Alto: 2 | Medio: 1 | Bajo: 1
Reporte guardado en reportes/reporte_FECHA_HORA.csv
```

## 6. Rol de UiPath (operador)

UiPath **no analiza** (eso lo hace Python). Su flujo:

1. **Python Scope:** ejecuta `main()` de `reporte.py` con la carpeta del proyecto como Working Folder. Crea un CSV nuevo.
2. **Read CSV:** lee el CSV más reciente de `reportes/` en una variable (DataTable).
3. **For Each Row in Data Table:** recorre cada fila.
4. **If** riesgo = "ALTO": **Move File** del correo de `emails/` a `cuarentena/`. **Else:** **Move File** a `procesados/`. Lo que no se mueva vuelve a aparecer en el siguiente CSV.
5. **Log Message:** registra cada acción (ej. "correo_07.txt movido a cuarentena").
6. **While + Delay (30-60 s):** repite el ciclo de forma continua, sin ejecutar ciclos en paralelo.

En una empresa real la acción podría ser abrir un ticket, avisar al equipo de seguridad o bloquear al remitente.

## 7. Red teaming con IA

- Un modelo de IA actúa como **atacante simulado**: genera correos de phishing sintéticos y correos legítimos de control.
- **Reglas de seguridad:** marcas ficticias (ej. "BancoEjemplo"), dominios `.test` o `.example`, sin enlaces reales, sin imitar organizaciones reales, todo local. Solo para probar el detector.
- **Dificultad variable:** fáciles (urgencia y enlaces obvios), medios (un solo indicio) y difíciles (casi sin señales).
- **Primera ronda:** 30 correos (20 phishing, 10 legítimos) para construir las reglas.
- **Segunda ronda:** 20 correos nuevos y más difíciles, sin haber ajustado las reglas a ellos.
- **Métricas:** detectados, falsos positivos y falsos negativos, antes y después de mejorar las reglas.

## 8. Simulación continua de ataques

- `generador.py` crea cada 30-60 s un correo sintético en `emails/` y guarda su etiqueta real (phishing o legítimo) en `pruebas/etiquetas.csv`.
- **Modo plantillas:** combina frases y estructuras al azar (gratis; se construye primero).
- **Modo IA:** llama a la API de Claude (requiere API key; cuesta centavos por cientos de correos).
- **Métrica final:** corrida de 10 minutos con detectados, falsos positivos y falsos negativos.

## 9. Dashboard (opcional)

- Archivo: `dashboard.py` con Streamlit.
- Instalar: `pip install streamlit`. Ejecutar: `streamlit run dashboard.py`.
- Muestra: contadores (analizados, alto, medio, bajo), tabla con colores por riesgo y razones, gráfico de barras, lista de cuarentena y métricas de detección (usando `pruebas/etiquetas.csv`).
- El dashboard aún debe adaptarse para leer el historial de `reportes/`.
- **El proyecto base debe funcionar sin él.**

## 10. Tecnologías

- Python 3.10+ (librerías estándar: `pathlib`, `re`, `csv`, `logging`, `time`)
- VS Code
- Git / GitHub
- Markdown (README y documentación)
- UiPath Studio (cuenta gratuita)
- Streamlit (frontend)
- API de Claude (opcional, para el generador)

## 11. Estructura de carpetas

```
phishcheck/
├── phishcheck.py      # analizador, con modo vigilancia
├── reglas.py          # reglas de detección y cálculo de riesgo
├── reporte.py         # genera el reporte para UiPath
├── generador.py       # atacante simulado
├── dashboard.py       # frontend Streamlit
├── emails/            # bandeja de entrada: solo lo pendiente
├── pruebas/
│   ├── correos/       # los 30 correos de la primera ronda
│   └── etiquetas.csv  # etiqueta real de cada correo
├── cuarentena/        # correos ALTO aislados
├── procesados/        # correos MEDIO y BAJO ya revisados
├── reportes/          # bitácora: un CSV fechado por ejecución
├── errores.log        # errores registrados
├── requerimientos.md  # este documento
└── README.md
```

## 12. Ciberseguridad en el proyecto

- **Detección de phishing:** reglas que buscan señales conocidas.
- **El puntaje es triage:** prioriza qué revisar primero, no da un veredicto final.
- **La cuarentena** es una respuesta básica ante la amenaza.
- **El generador** es red teaming: un atacante simulado que pone a prueba el detector.
- **Falsos positivos** (correo legítimo marcado como phishing) y **falsos negativos** (phishing que pasa sin detectar) se explican con los números reales del proyecto.

## 13. Fuera de alcance

- Analizar correos reales o conectarse a un servidor de correo.
- Reemplazar una herramienta de seguridad profesional.
- Bloquear remitentes o abrir tickets (se mencionan solo como mejora futura).

## 14. Prioridad si hay retrasos

Se recorta en este orden: **1)** dashboard, **2)** generador con IA.
Nunca se recorta el README ni el ensayo de la presentación.

## Progreso

- [x] Día 6: generar el reporte CSV y mostrar el resumen en consola.
- What I did: I started learning UiPath and finished creating the report.
- Problem I solved: I began addressing my lack of experience with UiPath.
