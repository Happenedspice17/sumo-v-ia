# Lecciones aprendidas — robot de laberinto (UNO Q)

Proyecto terminado (Microcontroladores 2, 2.º lugar, 2:06.4). Este archivo junta en un solo lugar lo que se aprendió, para aplicarlo desde el inicio en proyectos siguientes. Fuentes: [bitácora](docs/historial_cambios.md) (sección "Lecciones aprendidas"), [manual para jueces](docs/manual_jueces.md) y las [decisiones de ingeniería del README](README.md#-decisiones-de-ingeniería-y-por-qué).

## Checklist para el siguiente proyecto
- [ ] Divide el trabajo entre MCU y Linux (o entre procesos) por **requisito de tiempo**, no por complejidad.
- [ ] La distancia y el giro se cierran con un **sensor** (ToF, giroscopio, encoder), nunca por tiempo.
- [ ] Umbrales **a la mitad de dos lecturas reales medidas**, no de la geometría.
- [ ] Cada sensor con **papel y jerarquía escritos**; ninguna lectura sola cambia el estado (mínimo de lecturas, confirmación, votos con tope).
- [ ] **Calibración desde una página web** (celular en la pista), sin reprogramar.
- [ ] **Graba cada corrida cruda** (CSV) y ten un script que la repita contra el modelo.
- [ ] **Simulador que reproduzca la falla real** antes de afinar parámetros.
- [ ] **Mide las piezas reales** (calibrador) antes de modelar el CAD.
- [ ] Prueba en pista temprano; calibra colores/sensores en el lugar antes de competir.
- [ ] Cuida la carga lateral (web, pantalla, archivos) sobre el lazo de control.
- [ ] Bitácora por etapa: problema, hipótesis, cambio, prueba, decisión.
- [ ] Quitar código que no ayuda también es una decisión de ingeniería.

## Lecciones (bitácora)
- **Calibrar desde la página web fue de lo más útil del proyecto.** Colores, distancia, simulador de decisiones y cámara se ajustan desde el celular en la pista, sin reprogramar ni copiar valores; por eso cada nueva calibración se agregó ahí.
- Un número geométrico no sirve si el sensor no lo alcanza. `D_FRENTE = 55` nunca se cumplía porque el VL53L0X "nunca llega a 50"; con 130 mm, medido, el robot dejó de empujar la pared.
- Los umbrales se ponen a la mitad de las dos lecturas reales, no pegados a una. El frente a 150 mm dejaba 20 mm de margen entre 130 y 310; a 220 mm el margen es de unos 90 mm por cada lado.
- Cada fuente de información debe tener un papel y una jerarquía escritos. La cámara pasó de mandar a encarecer, a desempatar y a buscar amarillo en varios commits; el resto se resolvió cuando los ToF quedaron como autoridad para paredes.
- Una lectura mala no debe cambiar nada sola. Tres defensas lo muestran: mínimo de 3 lecturas, confirmación del salto en 2 lecturas y votos con tope en el mapa.
- Medir las piezas reales antes de modelar ahorra impresiones. La rueda real (45 x 17), el módulo VL53L0X (11 mm) y el motor (12 x 11) corrigieron el CAD, y el hueco del motor pasó por cinco valores entre 11.85 y 12.05 mm.
- El tiempo no es una unidad de distancia: el avance por tiempo deriva con batería, piso y carga, y los giros por tiempo acumulan error de rumbo. La referencia debe venir de un sensor.
- La carga lateral importa: la web que consulta al Bridge, la OLED que bloquea 25 ms y los archivos en `/app` pueden causar fallos que no son del algoritmo.
- Probar en pista temprano evitó seguir afinando ideas que no servían: el avance y el giro por tiempo fallaban por la batería, y alinear con giros de 5 grados volvía al robot súper lento.
- Un seguidor de pared solo es completo si siempre prefiere el lado de su mano; mezclar "frente primero" lo dejó atorado en una zona.
- Una zona de color delgada se puede saltar: el sensor RGB pasa por un lado, así que las marcas deben ser grandes. Y un componente "tonto" (el adaptador OTG) puede resolver un problema de alimentación que parecía de diseño.
- Grabar la corrida cruda es lo que más rinde en pista. El CSV de la v2 mostró un reloj que saltó 525 s, un giroscopio sin signo en el primer tramo y un motor más débil; ninguno se veía mirando al robot.
- Un simulador solo sirve si reproduce la falla real. Hasta que el frontal del simulador vio las puntas de pared (`ROZA`), v1 y v2 parecían iguales; con eso v1 cayó a 34–81 % y v2 quedó en 98–100 %.
- Sin encoders, las paredes son la referencia y los milímetros una suposición. La v2 usa las orillas de pared para saber dónde está y el tiempo solo para contar celdas.
- Lo que no se calibra cuesta en la competencia: los colores mal calibrados restaron puntos en la corrida del 2.º lugar.
- Quitar código también es una decisión de ingeniería. `alinear()` se retiró tras 15 minutos y la reescritura quitó unos 500 renglones de `main.py` sin perder capacidad, porque los ToF ya hacían ese trabajo.

## Lecciones (manual para jueces)

| Lección | De dónde salió |
|---|---|
| **Sin encoders, los mm son una suposición; las paredes no** | La v1 contaba celdas con el frontal y se perdía. La v2 usa las orillas de pared como regla: de 34–81 % a 98–100 % de llegadas simuladas |
| **El cono del sensor importa más que su precisión** | El frontal leyó 407 mm con la pared a 4 celdas porque su cono de 25° ve puntas de pared. Se usa solo de cerca y cada ToF dice solo 0, 1 o "2 o más" celdas |
| **Grabar todo y repetir** | Con el CSV de cada corrida y `repite.py` se encontraron el reloj que saltó 525 s, el rumbo chueco y el motor más débil, sin adivinar |
| **El simulador debe fallar como la pista** | Hasta que el frontal vio las laterales en simulación, la v1 parecía buena. Reproducir la falla real fue lo que permitió corregirla |
| **Cada sensor necesita un papel y una jerarquía** | De cerca manda el ToF; la cámara se diseñó para pesar solo cuando el frontal dice "2 o más", y para competir se dejó solo en la web porque los reflejos del piso la engañaron |
| **Quitar también es ingeniería** | Corregir el mapa en marcha y la corrección de rumbo por cámara se apagaron porque en pista o en simulación no ayudaban |

## Lo que mejoraríamos
Calibrar los colores en la pista antes de competir; encoders en cuadratura para los tramos sin pared, y un puente H MOSFET (TB6612FNG o DRV8833) en lugar del L298N, que pierde 2–3 V.

## Pendientes que quedaron abiertos
Están en la bitácora, sección "Pendientes" (`python3 tools/mapa.py docs/historial_cambios.md` da la línea).
