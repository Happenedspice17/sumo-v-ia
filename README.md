<div align="center">

<img src="docs/assets/banner.svg" alt="Robot de laberinto · Arduino UNO Q" width="100%">

### 🤖 Robot resolvedor de laberintos · Microcontroladores 2 · Arduino UNO Q (STM32U585 + Qualcomm QRB2210)

![Estado](https://img.shields.io/badge/estado-terminado%20·%20nov%202026-2ea44f)
![Plataforma](https://img.shields.io/badge/plataforma-Arduino%20UNO%20Q-00979D?logo=arduino&logoColor=white)
![MCU](https://img.shields.io/badge/tiempo%20real-STM32U585%20·%20Zephyr-03234B)
![Linux](https://img.shields.io/badge/decisión-Debian%20·%20Python%20·%20OpenCV-3776AB?logo=python&logoColor=white)
![Sensores](https://img.shields.io/badge/sensores-3×%20VL53L0X%20·%20TCS34725%20·%20MPU--6050-orange)
![Chasis](https://img.shields.io/badge/chasis-OpenSCAD%20·%20impresión%203D-yellow)
![Licencia](https://img.shields.io/badge/licencia-MIT-lightgrey)
![Competencia](https://img.shields.io/badge/competencia-2.º%20lugar%20·%202%3A06.4-gold)

<img src="chasis/img/q_iso.png" alt="Render del robot con Arduino UNO Q" width="720">

*Robot diferencial de 120 × 120 mm que sale desde cualquier esquina, se ubica solo comparando lo que ven sus láser con el mapa de la pista, se detiene en la meta amarilla y en la siguiente corrida recorre la ruta más corta conocida.*

</div>

> ✅ **Proyecto terminado.** Compitió en noviembre de 2026 y quedó en **2.º lugar (2:06.4)**. Los documentos finales son la Revisión B9 (19 nov 2026). Lo aprendido para el siguiente proyecto está en [`LECCIONES.md`](LECCIONES.md).

---

## 📑 Índice
- [Resultado en competencia](#-resultado-en-competencia)
- [Equipo](#-equipo)
- [Documentación para evaluar el proyecto](#-documentación-para-evaluar-el-proyecto)
- [El problema](#-el-problema)
- [Arquitectura](#-arquitectura-dos-procesadores-dos-dominios-de-tiempo)
- [Máquina de estados](#-máquina-de-estados)
- [Decisiones de ingeniería](#-decisiones-de-ingeniería-y-por-qué)
- [Resultados en pista](#-resultados-en-pista)
- [Hardware](#-hardware)
- [Estructura del repositorio](#️-estructura-del-repositorio)
- [Inicio rápido](#-inicio-rápido)
- [Para Claude y otras IAs](#-para-claude-y-otras-ias)
- [Licencia](#-licencia)

---

## 🏆 Resultado en competencia

| | |
|---|---|
| **Lugar** | 🥈 **2.º lugar** |
| **Mejor corrida** | Llegó al amarillo en **2:06.4** |
| **Versión que compitió** | [`uno_q_v2/`](uno_q_v2/) (App `Laberinto v2`) |
| **Video de la corrida** | [`docs/video/corrida2.mp4`](docs/video/corrida2.mp4) (37 s, a 4x) |
| **Animación interactiva** | [`docs/corrida2.html`](docs/corrida2.html) (ábrela en el navegador) |

El recorrido del video y de la animación es una **reconstrucción** a partir del registro de la corrida: el camino más probable sobre el mapa que cuadra con lo que leyeron los láser en cada decisión. El robot no tiene encoders, así que no hay una trayectoria medida. Detalles en [`uno_q_v2/README.md`](uno_q_v2/README.md).

---

## 👥 Equipo

| Integrante |
|---|
| **Manuel Harari López** |
| **Víctor Miguel Vázquez** |
| **Carlos Emiliano Escamilla Garibay** |

---

## 📚 Documentación para evaluar el proyecto

Los cuatro documentos finales están en [`docs/pdf/`](docs/pdf/). Se generan desde los `.md` de [`docs/`](docs/) y son la referencia vigente (**Revisión B9, 19 de noviembre de 2026**). Si otro archivo del repositorio no coincide con ellos, los PDF tienen prioridad.

| Documento | Para quién | Contenido |
|---|---|---|
| 📄 [**Documento de entrega final**](docs/pdf/documento_entrega_final.pdf) | Entrega | Resumen, arquitectura, entregables, uso, resultados y limitaciones |
| 🏅 [**Manual para jueces**](docs/pdf/manual_jueces.pdf) ([fuente](docs/manual_jueces.md)) | Evaluación | 13 páginas a color para imprimir a doble cara: lo que hace distinto a este robot |
| 📘 [**Manual técnico**](docs/pdf/manual_tecnico.pdf) ([fuente](docs/manual_tecnico.md)) | Evaluación técnica | Arquitectura de dos procesadores, sensado, control, máquina de estados, autolocalización, simulador, parámetros y glosario |
| 📗 [**Manual de uso**](docs/pdf/manual_uso.pdf) ([fuente](docs/manual_uso.md)) | Operación en pista | Encendido, salida desde cualquier esquina, calibración desde la web, ajuste del movimiento y solución de fallas |
| 📙 [**Bitácora de diseño**](docs/pdf/historial_cambios.pdf) ([fuente](docs/historial_cambios.md)) | Proceso de ingeniería | 59 etapas desde la V1: problema, hipótesis, cambio, pruebas, decisiones y lecciones |
| 🎓 [**Lecciones aprendidas**](LECCIONES.md) | Proyectos siguientes | Checklist y lecciones del robot para aplicar desde el inicio en el próximo proyecto |
| 🛠️ [Manual de armado](docs/manual_ensamble.pdf) · [BOM](docs/bom.csv) · [cables](docs/cables.csv) | Construcción | Ensamble paso a paso, lista de materiales y arnés |
| 🔌 [Diagrama de conexiones](docs/diagrama_conexiones.pdf) | Construcción | Alimentación, puente H, bus I²C y líneas XSHUT |
| 🧭 [Documento técnico de la UNO Q](docs/uno_q.md) · [Guía de programación](docs/GUIA_PROGRAMACION.md) | Referencia | Justificación de la placa y cómo programar ambas iteraciones |

---

## 🎯 El problema

El robot entra a un laberinto de **celdas de 180 mm** que no conoce, con piso negro y paredes de madera pintadas de blanco. En el piso hay marcas de color (rojo, verde, azul) y una **meta amarilla**. El objetivo tiene dos partes:

1. **Exploración:** encontrar la meta sin chocar y, en el camino, registrar paredes y marcas.
2. **Explotación:** en la corrida siguiente, ir del inicio a la meta por el **camino más corto conocido**.

La dificultad no es el algoritmo de búsqueda, que es clásico, sino que todo se hace con **sensores ruidosos y actuadores sin realimentación**. Los motores N20 no tienen encoder, los ToF tienen ±15 mm de error, las paredes no están perfectamente alineadas y la batería cambia la velocidad conforme se descarga. Por eso la mayor parte del trabajo fue de **estimación robusta**: tolerar errores sin que se acumulen.

---

## 🧠 Arquitectura: dos procesadores, dos dominios de tiempo

El Arduino UNO Q integra en una misma placa un **microcontrolador de tiempo real** y un **procesador de aplicaciones con Linux**. Se dividió el trabajo según el **requisito temporal** de cada tarea, no según su complejidad:

```mermaid
flowchart LR
    subgraph RT["⚡ STM32U585 · Cortex-M33 · Zephyr — lazo de 10 ms"]
        direction TB
        TOF["3× VL53L0X<br/>distancia (I²C)"] --> CTRL
        TCS["TCS34725<br/>color (I²C)"] --> CTRL
        MPU["MPU-6050<br/>giroscopio (opcional)"] -.-> CTRL
        CTRL["Control de movimiento<br/>avance por distancia · giro por ángulo<br/>centrado P-D · frenado"] --> MOT["L298N<br/>2 motores N20"]
        CTRL --> OLED["OLED SSD1306"]
    end
    subgraph AP["🐧 QRB2210 · Cortex-A53 · Debian — decisiones por celda"]
        direction TB
        FSM["Máquina de estados<br/>SENSA → DECIDE → GIRA → AVANZA"] --> MAPA["Mapa de la pista<br/>autolocalización (16 hipótesis)"]
        MAPA --> BFS["Ruta más corta (BFS)"]
        CAM["Cámara OV9281 mono · OpenCV<br/>lista, apagada (USAR_CAM = False)"] -.-> FSM
        WEB["Página web :7000<br/>calibración y diagnóstico"]
    end
    CTRL <== "Bridge RPC (MessagePack)<br/>mover · girar · ajustar · odo · set_ref · set_tof" ==> FSM
```

| Dominio | Qué corre ahí | Por qué ahí |
|---|---|---|
| **Tiempo real** (STM32) | Lazo de control de 10 ms, lectura de ToF y color, frenado ante pared o amarillo | Necesita latencia determinista. Un GC de Python o una consulta web no pueden retrasar un frenado |
| **Decisión** (Linux) | Máquina de estados, autolocalización, mapa, BFS, visión, persistencia, servidor web | Necesita memoria, archivos, OpenCV y red. Decide **con el robot quieto**, así que su latencia no afecta la dinámica |

**Principio de diseño:** el STM32 ejecuta cada orden de forma **autónoma y segura**. Frena solo a 30 mm de una pared y al confirmar amarillo, sin esperar a Linux. Si el procesador de aplicaciones se retrasa, el robot se queda quieto en lugar de chocar.

---

## 🔁 Máquina de estados

```mermaid
stateDiagram-v2
    direction LR
    [*] --> SENSA: toque corto D2
    SENSA --> DECIDE: 3 ToF (mín. de 3 lecturas)<br/>votos al mapa
    DECIDE --> GIRA: salida elegida
    GIRA --> AVANZA
    AVANZA --> SENSA: llegó a la celda
    AVANZA --> ESCANEA: cambio brusco en un ToF
    ESCANEA --> DECIDE: 5 lecturas<br/>prefiere celda no mapeada
    AVANZA --> META: amarillo confirmado (STM32)
    META --> [*]
```

La fase actual se ve en la OLED y en la página web. Eso permite saber **en qué estado se equivocó** el robot, no solo que se equivocó.

---

## 🔬 Decisiones de ingeniería (y por qué)

Cada decisión vino de un fallo observado en pista. La bitácora completa está en [`docs/historial_cambios.md`](docs/historial_cambios.md).

### 1. Avance por distancia en lugar de por tiempo
**Observación:** avanzando "una celda = 600 ms" el robot casi nunca quedaba centrado, y el error crecía conforme se descargaba la batería.
**Causa:** sin encoders, el tiempo es un estimador de distancia que depende del voltaje, del piso y de la carga. Es una integración en lazo abierto, así que el error se acumula.
**Solución:** el ToF frontal es un **sensor absoluto**. El STM32 toma la lectura inicial y detiene el avance cuando la lectura bajó 180 mm. El tiempo queda solo como respaldo cuando no hay pared a menos de 1 m. Así cada celda **re-ancla** la odometría y el error deja de acumularse.

### 2. Votos en el mapa en lugar de sobrescribir
**Observación:** una sola lectura falsa borraba una pared bien vista y el BFS trazaba rutas que la atravesaban.
**Solución:** cada lectura suma **+1 (pared)** o **−1 (libre)** a cada lado de la celda, saturando en ±5. Es en esencia un **filtro de mayoría con histéresis**, una forma discreta del mapa de ocupación log-odds. Una lectura mala no alcanza para revertir tres buenas, y las celdas recorridas quedan como "libre seguro" (−5).

### 3. Umbrales con margen medido
Sin calibrar, el frontal leía ~130 mm con la pared en su propia celda y ~310 mm con la pared una celda más allá. El umbral original de 150 mm dejaba **20 mm de margen** contra un ruido de ±15 mm; se movió al punto medio. Después, la calibración en pista mostró que el frontal medía **~87 mm de más**: con el sensor calibrado los mismos umbrales quedaron en milímetros reales, frena a **30 mm** (el eje queda al centro de la celda, según la geometría del CAD) y el frente cuenta como libre desde **120 mm** (a la mitad entre ~30 y ~210). Para los laterales (pared ~50, libre > 200) el umbral de 120 mm deja 70 mm de margen.

### 4. Detección de discontinuidades ("saltos")
Si un ToF lateral cambia ≥ 120 mm **en dos lecturas consecutivas**, se abrió un pasillo. Pedir dos lecturas elimina los picos de una muestra. El robot avanza **110 mm más** (`TRAS_SALTO`: 124 mm del CAD, 90 al centro de celda + 40 de adelanto del sensor − 6 de media pared, menos 20 mm que recorre mientras confirma el salto) para quedar centrado en la intersección. La discontinuidad también sirve como **landmark** que corrige la posición.

### 5. Calibración lineal de los ToF
Cada sensor se ajusta con **mínimos cuadrados**, `real = a·crudo + b`, a partir de 3 a 5 distancias medidas con vernier y flexómetro desde la página web. Los coeficientes viajan al STM32 y la corrección se aplica **antes** de cualquier umbral.

### 6. Giroscopio para los giros
Por tiempo, los giros de "90°" medían **~70°** en pista. Con el **MPU-6050** (opcional, se detecta solo) el giro se cierra por ángulo integrado, con bias medido al encender (200 muestras), rumbo absoluto acumulado (cada giro corrige el error del anterior) y compensación de inercia (`ADELANTO`). En recta sostiene el rumbo con un control proporcional.

### 7. La cámara como sensor auxiliar, no primario
> [!NOTE]
> Hoy la cámara está **lista pero apagada** (`USAR_CAM = False`): la estrategia actual usa solo los ToF. Lo siguiente describe lo que hace al encenderla.

La primera versión usaba la cámara para ver paredes y el robot **chocaba constantemente**. Desde arriba veía demasiadas paredes, zapatos y reflejos, y no había forma robusta de priorizar. Hoy la cámara **asiste y nunca decide sola**. Es una OV9281 **monocromática con obturador global**: no ve el amarillo (la meta queda en el sensor de color), pero separa muy bien el piso negro de la pared blanca y no deforma la imagen en movimiento. Antes de cada avance toma una foto y:

- **Fija la exposición** (desde la web) para que el gris del piso no cambie con la luz del lugar.
- **Umbral de Otsu:** el histograma piso/pared es bimodal, y Otsu encuentra el corte en cada foto. Si hay blanco en el camino, el robot va lento y el ToF frontal confirma.
- **Rumbo por punto de fuga:** ajusta una recta a la base de cada pared (mínimos cuadrados con rechazo de atípicos). Las dos rectas se cortan en el punto de fuga, cuya columna depende **solo del ángulo** del robot respecto al pasillo, no de su posición lateral ni de la inclinación de la cámara. Con MPU, eso corrige la **deriva del giroscopio** sin girar (fusión tipo filtro complementario). Sin MPU, endereza al robot con un giro corto. En imágenes sintéticas el error fue de ±0.1° entre −12° y 12°.

La versión **experimental** agrega distancia a la pared en 5 columnas, calibrada con el ToF frontal como regla, que funcionan como "ToF virtuales" en diagonal. También detecta aberturas laterales una celda antes de llegar.

### 8. Se ubica solo en la pista
**Observación:** sin encoders, la posición propia se desfasaba y explorar con un mapa construido sobre la marcha daba vueltas.
**Solución:** con `ESTRATEGIA = "pista"` el robot trae el mapa de la pista y no sabe desde cuál de las 4 esquinas ni con qué rumbo sale: son **16 hipótesis**. En cada celda compara lo que ven los 3 ToF con lo que cada hipótesis predice y actualiza sus pesos con Bayes (localización de Markov). Cuando una supera el 60 % de confianza, va a la meta por la ruta más corta. Si la pierde, vuelve a ubicarse; como respaldo quedan las estrategias `"brujula"` y `"mapa"` (Trémaux).

### 9. Simular antes de afinar
El simulador 2D ([`uno_q/sim/`](uno_q/sim/)) corre el mismo Python contra 200 laberintos con ruido de sensores y motores. Encontró un bug real del sketch (reportaba "avancé 180 mm" sin moverse) y mostró que los umbrales de los ToF casi no importaban. Las llegadas pasaron de **26 %** con el código anterior a **90 %** en laberintos aleatorios y **98 %** en la pista.

### 10. Página web sin interferir con la corrida
Cada consulta web eran 5 a 9 llamadas RPC que competían con el robot por el Bridge y por la cámara. Durante una corrida la página **solo muestra datos en caché** (última lectura y última foto), y la OLED no se refresca en movimiento porque un refresco I²C bloquea ~25 ms.

---

## 📊 Resultados en pista

Pruebas en un laberinto de **2 × 2 m** con paredes de madera pintadas de blanco (en simulación, la v2 llega en 98–100 % de las corridas sobre la pista según la esquina de salida):

| Aspecto | Resultado | Acción |
|---|---|---|
| Competencia (v2) | 🥈 2.º lugar, mejor corrida 2:06.4 | [Video](docs/video/corrida2.mp4) · [animación](docs/corrida2.html) |
| Sensor de color calibrado | ✅ Componente más confiable | Se usa como única fuente para la meta |
| Meta amarilla | ✅ La encuentra y se estaciona | Marcas grandes funcionan mejor que líneas delgadas |
| ToF | ✅ ±15 mm, sin lecturas espurias | Umbrales al punto medio + calibración lineal |
| Giros por tiempo | ⚠️ ~70° en vez de 90° | MPU-6050 o ajuste de `MS_90` |
| Avance por tiempo | ⚠️ Inconsistente con la batería | Avance por distancia |
| Cámara para paredes | ❌ Choques por exceso de información; en la v2 (13-nov) vio paredes falsas por reflejos del piso | Relegada a asistencia; en la v2 solo se ve en la web (`CAM_LOC = False`) |
| Mano derecha vs. izquierda | Derecha llegó más lejos | Análisis: priorizar "de frente" rompe la garantía del seguidor de pared |
| Autonomía | ~3 h de pruebas continuas | Batería 2S 18650 |

> **Hallazgo:** un seguidor de pared garantiza recorrer todo el muro conexo solo si **siempre** prefiere el lado de su mano. Priorizar "de frente" lo convierte en una heurística que puede ciclar alrededor de islas. Eso explica que con la mano izquierda se quedara atorado y motivó el contador de visitas por celda (3 visitas → salida menos usada).

---

## 🧩 Hardware

<div align="center">
<img src="docs/diagrama_conexiones.png" alt="Diagrama de conexiones" width="760">
</div>

| Subsistema | Componente | Interfaz |
|---|---|---|
| Cómputo | Arduino UNO Q (STM32U585 + QRB2210) | — |
| Distancia | 3× VL53L0X (izquierda, frente, derecha) | I²C, direcciones 0x30–0x32 asignadas por XSHUT (A0–A2) |
| Color | TCS34725 | I²C 0x29 |
| Orientación | MPU-6050 (opcional) | I²C 0x68, ±500 °/s |
| Pantalla | OLED SSD1306 128×64 | I²C 0x3C |
| Visión | innomaker U20CAM-9281M: OV9281 monocromática 1 MP, obturador global, 120 fps + hub USB-C (adaptador OTG) | USB 2.0 UVC |
| Potencia | L298N + 2 motores N20 | PWM D5/D6, dirección D7–D10 |
| Energía | Batería 2S 18650 (7.4 V) | VIN |

El chasis es **paramétrico en OpenSCAD**. Pasó por entre 20 y 50 iteraciones de geometría y tolerancias, y acepta tanto la UNO Q como la UNO R3 de respaldo sin recablear.

---

## 🗂️ Estructura del repositorio

| Carpeta | Contenido |
|---|---|
| [`uno_q_v2/`](uno_q_v2/) | **Versión final, la que compitió** (App `Laberinto v2`). Misma estructura que `uno_q/`; se guía por las paredes en lugar de los milímetros, graba cada corrida y `sim/` incluye la reconstrucción de la corrida de competencia |
| [`uno_q/`](uno_q/) | **v1.** `sketch/` (STM32 con MPU-6050), `python/` (máquina de estados, autolocalización, mapa, cámara, web; `EXPERIMENTAL = True` activa la distancia y las aberturas por cámara), `assets/` (página web) y `sim/` (simulador 2D) |
| [`atmega328p/`](atmega328p/) | Iteración A, respaldo: firmware *bare-metal* en C++ para UNO R3 / Nano con flood-fill y mapa en EEPROM |
| [`chasis/`](chasis/) | Modelo OpenSCAD, STL para imprimir, renders y planos (`chasis.pdf`) |
| [`docs/`](docs/) | Manuales, bitácora, BOM, diagramas y scripts que generan los PDF |
| [`tools/`](tools/) | `mapa.py`: genera `MAPA.md` (mapa del repo) y búsquedas cortas |
| [`LECCIONES.md`](LECCIONES.md) | Lecciones aprendidas y checklist para el siguiente proyecto |

---

## 🚀 Inicio rápido

1. Arma el robot con el [manual de armado](docs/manual_ensamble.pdf) y el [diagrama de conexiones](docs/diagrama_conexiones.pdf).
2. En **Arduino App Lab** crea una app llamada `Laberinto v2`:

   Copia `sketch/`, `python/` y `assets/` desde [`uno_q_v2/`](uno_q_v2/), la versión que compitió.

   Los detalles están en [`uno_q_v2/README.md`](uno_q_v2/README.md) y en la [guía de programación](docs/GUIA_PROGRAMACION.md). La v1 ([`uno_q/`](uno_q/README.md)) se carga igual desde su carpeta.
3. Abre `http://<IP-de-la-placa>:7000` y **calibra colores, sensores de distancia y cámara desde el celular**.
4. Pon el robot en cualquier esquina y da un toque corto al botón D2. Si cambias de esquina entre corridas, borra el mapa guardado.

Para regenerar los documentos:

```bash
sh docs/md_pdf.sh
```

```bash
python3 docs/generar_manuales.py
```

```bash
python3 chasis/generar_pdf.py
```

---

## 🤖 Para Claude y otras IAs
Lee [`CLAUDE.md`](CLAUDE.md) y [`MAPA.md`](MAPA.md) antes de explorar; usa `python3 tools/mapa.py <carpeta|archivo>` en vez de abrir archivos completos. Las lecciones para proyectos siguientes están en [`LECCIONES.md`](LECCIONES.md).

## 📄 Licencia
[MIT](LICENSE) © 2026 Happenedspice17. El driver del VL53L0X de `atmega328p/laberinto/` conserva su propia licencia ([`LICENCIA_VL53L0X.txt`](atmega328p/laberinto/LICENCIA_VL53L0X.txt)).
