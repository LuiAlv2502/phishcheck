# PhishCheck – Requerimientos

## 1. Propósito

PhishCheck automatiza la **primera revisión de correos sospechosos**. Lee correos sintéticos, busca señales de phishing, asigna un nivel de riesgo, explica el porqué, aísla los peligrosos y lo muestra todo en un panel.

Ayuda a decidir **qué revisar primero (triage)**. No reemplaza una herramienta de seguridad real.

## 2. Arquitectura

```
Generador de ataques simulados → emails/ → PhishCheck (Python) → reporte.csv
                                                                     │
                                          UiPath (mueve los ALTO a cuarentena/)
                                                                     │
                                                       Dashboard (Streamlit)
```

| Componente | Rol |
|---|---|
| Generador | Ataca (genera correos sintéticos) |
| Python (`phishcheck.py`, `reglas.py`) | Lee correos y aplica reglas |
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
| RF-06 | Generar `reporte.csv` con las columnas: archivo, puntaje, riesgo, razones. | [ ] |
| RF-07 | Mostrar un resumen en consola. | [x] |
| RF-08 | **Modo vigilancia:** revisar `emails/` cada pocos segundos y analizar solo los archivos nuevos. | [ ] |
| RF-09 | **Cuarentena:** mover los correos de riesgo ALTO a `cuarentena/` (lo hace UiPath). | [ ] |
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
Reporte guardado en reporte.csv
```

## 6. Rol de UiPath (operador)

UiPath **no analiza** (eso lo hace Python). Su flujo:

1. **Invoke Process:** ejecuta `phishcheck.py` (FileName `python`, Arguments `phishcheck.py`, Working Directory = ruta del proyecto). Si no encuentra `python`, usar la ruta completa de `python.exe` (comando: `where python`).
2. **Read CSV:** lee `reporte.csv` en una variable (DataTable).
3. **For Each Row in Data Table:** recorre cada fila.
4. **If** riesgo = "ALTO": **Move File** del correo de `emails/` a `cuarentena/`.
5. **Log Message:** registra cada acción (ej. "correo_07.txt movido a cuarentena").
6. **While + Delay (30-60 s):** repite el ciclo de forma continua.

En una empresa real la acción podría ser abrir un ticket, avisar al equipo de seguridad o bloquear al remitente.

## 7. Red teaming con IA

- Un modelo de IA actúa como **atacante simulado**: genera correos de phishing sintéticos y correos legítimos de control.
- **Reglas de seguridad:** marcas ficticias (ej. "BancoEjemplo"), dominios `.test` o `.example`, sin enlaces reales, sin imitar organizaciones reales, todo local. Solo para probar el detector.
- **Dificultad variable:** fáciles (urgencia y enlaces obvios), medios (un solo indicio) y difíciles (casi sin señales).
- **Primera ronda:** 30 correos (20 phishing, 10 legítimos) para construir las reglas.
- **Segunda ronda:** 20 correos nuevos y más difíciles, sin haber ajustado las reglas a ellos.
- **Métricas:** detectados, falsos positivos y falsos negativos, antes y después de mejorar las reglas.

## 8. Simulación continua de ataques

- `generador.py` crea cada 30-60 s un correo sintético en `emails/` y guarda su etiqueta real (phishing o legítimo) en `emails/results/etiquetas.csv`.
- **Modo plantillas:** combina frases y estructuras al azar (gratis; se construye primero).
- **Modo IA:** llama a la API de Claude (requiere API key; cuesta centavos por cientos de correos).
- **Métrica final:** corrida de 10 minutos con detectados, falsos positivos y falsos negativos.

## 9. Dashboard (opcional)

- Archivo: `dashboard.py` con Streamlit.
- Instalar: `pip install streamlit`. Ejecutar: `streamlit run dashboard.py`.
- Muestra: contadores (analizados, alto, medio, bajo), tabla con colores por riesgo y razones, gráfico de barras, lista de cuarentena y métricas de detección (usando `emails/results/etiquetas.csv`).
- Se actualiza solo cada pocos segundos leyendo `reporte.csv`.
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
├── generador.py       # atacante simulado
├── dashboard.py       # frontend Streamlit
├── emails/            # correos entrantes
│   └── results/
│       └── etiquetas.csv  # etiqueta real de cada correo generado
├── cuarentena/        # correos ALTO aislados
├── reporte.csv        # resultado del análisis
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
