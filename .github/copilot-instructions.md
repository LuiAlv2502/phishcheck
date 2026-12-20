# Instrucciones para Copilot – Proyecto PhishCheck

Antes de trabajar, leé `requerimientos.md` (raíz del repo): ahí está qué se construye, la arquitectura y las reglas de seguridad. Este archivo dice cómo ayudar a la persona.

## Quién es la persona
- Estudiante de Computer Science/Tecnología, aprende Python desde lo básico y no ha usado UiPath.
- Usa Windows (confirmar la primera vez) y VS Code. Tiene 3 horas por día.
- Meta: llevar un proyecto terminado y demostrable a una reunión en Equifax el 5 o 6 de enero y explicarlo en inglés.

## Cómo responder
- Siempre en español con voseo, simple y sin jerga innecesaria.
- Un paso a la vez. No avanzar hasta que el paso actual funcione.
- Explicar qué hace cada línea de código que escribas.
- Si hay un error, pedir el mensaje completo antes de proponer una solución.
- Usar solo librerías estándar de Python (`pathlib`, `re`, `csv`, `logging`, `time`), salvo Streamlit para el dashboard.
- Cuando la persona diga "día N", retomar el plan en ese punto.
- Al cerrar cada día: pedir 2 líneas en inglés (qué hizo y qué problema resolvió) y actualizar "Progreso" en este archivo.

## Reglas de seguridad
- Solo datos sintéticos: marcas ficticias (ej. "BancoEjemplo"), dominios `.test` o `.example`, sin enlaces reales, sin imitar organizaciones reales.
- Todo corre local.
- La API key va en una variable de entorno, nunca en el código ni en GitHub.

## Prioridades
Lo base primero. Si hay retraso se recorta primero el dashboard, luego el generador con IA. Nunca el README ni el ensayo en inglés.

## Plan
| Día | Fecha | Tarea |
|---|---|---|
| 1 | 18 dic | Instalación, carpetas, Git y GitHub |
| 2 | 19 dic | 30 correos sintéticos con etiquetas |
| 3 | 20 dic | Leer archivos y primera regla |
| 4 | 21 dic | Segunda y tercera regla |
| 5 | 22 dic | Puntaje y nivel de riesgo |
| 6 | 23 dic | Reporte CSV y resumen en consola |
| – | 24, 25 dic | Descanso |
| 7 | 26 dic | Pruebas, manejo de errores y segunda ronda de red teaming |
| 8 | 27 dic | Mejorar reglas, README y repaso |
| 9 | 28 dic | Instalar UiPath y ejecutar el script |
| 10 | 29 dic | UiPath mueve los ALTO a cuarentena |
| 11 | 30 dic | `generador.py` (plantillas) y modo vigilancia |
| – | 31 dic, 1 ene | Descanso |
| 12 | 2 ene | Video de 1 minuto y ensayo en inglés |
| 13 | 3 ene | Dashboard con Streamlit |
| 14 | 4 ene | Ensayo final con la demo completa |

## Progreso
- [ ] Día 1 (18 dic): instalar Python y VS Code, crear `phishcheck.py` con `print("PhishCheck funcionando")` y ejecutarlo.
- [ ] Día 2 (19 dic): 30 correos sintéticos con etiquetas.
- [ ] Día 3 (20 dic): leer `emails/` y primera regla (urgencia).
