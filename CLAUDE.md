# Robot de laberinto (UNO Q) — instrucciones para Claude

Proyecto **terminado** de Microcontroladores 2: 2.º lugar, 2:06.4. Arduino UNO Q (STM32U585 con Zephyr + QRB2210 con Linux/Python). `uno_q_v2/` es la versión que compitió; `uno_q/` la v1; `atmega328p/` la iteración A. Detalle en `README.md`.

## Lecciones aprendidas → `LECCIONES.md`
Charles quiere reaplicarlas desde el inicio en proyectos siguientes. Si te piden "las lecciones del robot" desde otro repo, lee `LECCIONES.md` (checklist + lecciones completas). Si una decisión nueva va en contra de una lección, díselo. Si aparece una lección nueva, agrégala ahí y en la bitácora.

## Trabajo completo
Charles no revisa GitHub: lo que entregues es lo que queda. Por eso:
- **Termina, no te detengas en el primer paso.** Una tarea acaba cuando el resultado existe y lo verificaste: corre el script, la prueba, el render o el export, lee la salida y arregla lo que falle antes de reportar.
- **Si algo falla, busca otra vía** (otro comando, otro script, otra fuente) antes de decir que no se puede. Di qué probaste.
- **Decide tú lo reversible** (nombres, carpetas, formato, el valor por defecto razonable) y di en una línea qué elegiste. Pregunta solo lo que cuesta dinero, se publica o no se puede deshacer.
- **PRs:** rama → commit → PR → espera los checks → si están verdes, haz merge tú (squash) y borra la rama. Si un check falla, arréglalo en la misma rama; no lo desactives. Nunca push directo ni force-push a `main`.
- **Deja el repo mejor que como lo encontraste:** si falta una ruta, un script o una regla, o una está mal, arréglala en el mismo PR (tabla "Pide → Haz", `tools/README.md`, `MAPA.md`).
- **Cierra con el siguiente paso:** al reportar, di qué sigue; si es reversible y está dentro del repo, hazlo.

## Reglas del proyecto
- Los PDF de `docs/pdf/` son la referencia vigente. Si cambias un `.md` de `docs/`, regenera su PDF en el mismo PR.
- Cambios de lógica en `uno_q*/python/main.py` se prueban en su `sim/` (mismo código) antes de subir.
- Cada cambio de producto va como etapa en `docs/historial_cambios.md` (problema, cambio, prueba, decisión).
- `graphify-out/` (foto del grafo del 11-nov que cita la bitácora) se quitó del árbol el 22-dic y está en `.gitignore`. Si hace falta verla: `git show d2c2e4c:graphify-out/GRAPH_REPORT.md`. No se regenera.
- No hay CI: la verificación es correr los comandos de abajo.

## Rutas: lee MAPA.md antes de explorar
`MAPA.md` es el mapa (una línea por carpeta). No recorras el repo con find/ls ni leas archivos completos que la ruta no pide (la bitácora pesa 140 KB):
- carpeta: `python3 tools/mapa.py <carpeta>` · archivo: `python3 tools/mapa.py <archivo>` (funciones o títulos con líneas) y lee solo ese rango
- dónde se define: `python3 tools/mapa.py def <nombre>` · quién lo usa: `python3 tools/mapa.py usa <texto>`

Tras crear, mover o borrar archivos corre `python3 tools/mapa.py` y sube `MAPA.md`. Si una tarea se repite y no tiene ruta, agrégala a la tabla. Script antes que subagente; contexto fijo bajo 15 KB (`python3 tools/mapa.py costo`).

| Pide | Haz |
|---|---|
| ¿Dónde está algo? | `MAPA.md` → `mapa.py <carpeta>` → `mapa.py <archivo>` |
| ¿Dónde se define / quién usa X? | `python3 tools/mapa.py def X` · `usa X` |
| ¿Qué aprendimos? | `LECCIONES.md` |
| ¿Qué quedó pendiente? | `python3 tools/mapa.py docs/historial_cambios.md` → sección "Pendientes" |
| Sintaxis del Python del robot | `python3 -m py_compile uno_q_v2/python/main.py uno_q/python/main.py` |
| Autoprueba de la localización (v2) | `cd uno_q_v2/sim && python3 repite.py --prueba` (debe decir `OK`) |
| Repetir una corrida grabada | `cd uno_q_v2/sim && python3 repite.py <archivo_crudo.csv>` |
| Llegadas por esquina (v2) | `cd uno_q_v2/sim && python3 partida.py 300 normal` · ruido alto: `tontos` |
| Lote de parámetros (v2) | `cd uno_q_v2/sim && echo "PARAM=valor" \| NS=200 python3 corre.py` (`-` = valores base) |
| Prueba de `cuadrar()` | `cd uno_q_v2/sim && python3 barrido.py 1000` |
| Reconstruir la corrida del video | `cd uno_q_v2/sim && python3 reconstruye.py corridas/corrida2.csv salida.json` |
| PDF de manuales y bitácora | `sh docs/md_pdf.sh` (pandoc + Playwright/Chromium + `npm install` en `docs/`) |
| Manual de armado, BOM y cables | `python3 docs/generar_manuales.py` (matplotlib; openscad opcional) |
| Diagrama de conexiones | `python3 docs/diagrama_conexiones.py` (matplotlib) |
| Renders y planos del chasis | `python3 chasis/renders.py` (openscad + xvfb-run) → `python3 chasis/generar_pdf.py` |
| Firmware ATmega (iteración A) | `make -C atmega328p/laberinto` (avr-gcc) · cargar: `make -C atmega328p/laberinto cargar PUERTO=...` |

Para la v1, `uno_q/sim/` tiene `partida.py`, `corre.py` y `barrido.py` con los mismos comandos (no tiene `repite.py` ni `reconstruye.py`).

## Terminado es
- **Lógica del robot:** `py_compile` limpio, `repite.py --prueba` en OK y `partida.py 300 normal` sin bajar llegadas contra la versión anterior; etapa nueva en la bitácora.
- **Docs:** `.md` editado y su PDF regenerado en `docs/pdf/`.
- **CAD:** STL y renders regenerados desde `chasis/chasis.scad`; manual de armado regenerado si cambió una pieza.
