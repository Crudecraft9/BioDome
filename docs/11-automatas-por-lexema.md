# 11 · Un autómata por cada lexema

> Generado con `python docs/img/generar_afd_por_lexema.py` (no editar a mano). PDF: [automatas-por-lexema.pdf](automatas-por-lexema.pdf).

Aquí cada palabra reservada, cada literal, cada operador y cada delimitador tiene **su propio autómata** con **su negado** (complemento). Cada uno usa sus propios estados `q0, q1, …` y un **sumidero** `qE`.

## Cómo leer cada ficha

- **Diagrama original:** círculo azul = inicio (`q0`), círculo doble verde = acepta. Las transiciones que faltan van a `qE` (no se dibuja).
- **Diagrama negado:** el mismo autómata **completado** con `qE` y con los finales **intercambiados** (`F' = Q − F`). Rojo = antes aceptaba y ahora rechaza. Naranja = estado de **error léxico**. Círculo doble = ahora acepta.
- **Tabla:** `resto` = cualquier carácter sin columna propia (va a `qE`). La columna *Negado* dice si ese estado acepta en el complemento.
- **Ejemplos:** el recorrido se calculó simulando el autómata. `␣` = espacio.
- **Etiquetas:** `D` = dígito · `M` = mayúscula · `L` = letra o `_` · `otro` = cualquier carácter sin flecha propia, menos salto de línea.

**Verificación:** el script compara cada autómata contra su ER con miles de cadenas al azar; todos coinciden.

### Índice

- **Palabras reservadas:** [`dome`](#pr-dome) · [`sensor`](#pr-sensor) · [`actuator`](#pr-actuator) · [`temperature`](#pr-temperature) · [`humidity`](#pr-humidity) · [`soil`](#pr-soil) · [`light`](#pr-light) · [`co2`](#pr-co2) · [`irrigation`](#pr-irrigation) · [`ventilation`](#pr-ventilation) · [`lighting`](#pr-lighting) · [`activate`](#pr-activate) · [`deactivate`](#pr-deactivate) · [`alert`](#pr-alert) · [`log`](#pr-log) · [`every`](#pr-every) · [`if`](#pr-if) · [`else`](#pr-else) · [`and`](#pr-and) · [`or`](#pr-or) · [`not`](#pr-not) · [`true`](#pr-true) · [`false`](#pr-false)
- **Identificador:** [`ID`](#id)
- **Literales:** [`LIT_ENTERO`](#lit-entero) · [`LIT_REAL`](#lit-real) · [`LIT_TEMP`](#lit-temp) · [`LIT_HUMEDAD`](#lit-humedad) · [`LIT_TIEMPO`](#lit-tiempo) · [`LIT_LUZ`](#lit-luz) · [`LIT_CO2`](#lit-co2) · [`LIT_UBICACION`](#lit-ubicacion) · [`LIT_TEXTO`](#lit-texto)
- **Operadores:** [`<`](#op-3c) · [`>`](#op-3e) · [`<=`](#op-3c3d) · [`>=`](#op-3e3d) · [`==`](#op-3d3d) · [`!=`](#op-213d) · [`=`](#op-3d) · [`->`](#op-2d3e) · [`+`](#op-2b) · [`-`](#op-2d) · [`*`](#op-2a) · [`/`](#op-2f)
- **Delimitadores:** [`{`](#del-7b) · [`}`](#del-7d) · [`(`](#del-28) · [`)`](#del-29) · [`;`](#del-3b) · [`,`](#del-2c)
- **Se descartan:** [`COMENTARIO`](#comentario) · [`COMENTARIO_BLOQUE`](#comentario-bloque) · [`ESPACIO`](#espacio)

### De dónde salen los errores léxicos

| Error | Autómata | Estado del negado |
|---|---|---|
| `LEX-005` | `LIT_REAL` | `q2` |
| `LEX-005` | `LIT_TEMP` | `q2` |
| `LEX-005` | `LIT_HUMEDAD` | `q2` |
| `LEX-005` | `LIT_LUZ` | `q2` |
| `LEX-004` | `LIT_UBICACION` | `q1` |
| `LEX-004` | `LIT_UBICACION` | `q2` |
| `LEX-002 (\n o fin)` | `LIT_TEXTO` | `q1` |
| `LEX-006 · LEX-002 (\n o fin)` | `LIT_TEXTO` | `q2` |
| `LEX-003` | `!=` | `q1` |
| `LEX-007 (fin de archivo)` | `COMENTARIO_BLOQUE` | `q2` |
| `LEX-007 (fin de archivo)` | `COMENTARIO_BLOQUE` | `q3` |
| `LEX-001` | ninguno | el primer carácter no lo acepta el `q0` de **ningún** autómata (`#`, `$`) |


---

## Palabras reservadas

<a id="pr-dome"></a>

### `dome` → `PR_DOME`

Declara un ecosistema artificial.

**ER:** `dome` · **Estados:** q0, q1, q2, q3, q4 + `qE` · **F** = {q4} · **F'** (negado) = {q0, q1, q2, q3, qE}

| Original | Negado |
|---|---|
| ![dome](img/lexema/pr-dome.svg) | ![¬dome](img/lexema/pr-dome-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `d`.
- `q2`: ya leyó `do`.
- `q3`: ya leyó `dom`.
- `q4`: leyó `dome` completa → **acepta** y devuelve `PR_DOME`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `dome` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `dome`**: la cadena vacía (`q0`), las palabras a medias (`d`, `do`, `dom`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `dome`.

**No produce error léxico:** lo que no es `dome` puede ser otra palabra reservada o un `ID`.

| Estado | `d` | `o` | `m` | `e` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  | qE | No | Sí |
| q2 |  |  | q3 |  | qE | No | Sí |
| q3 |  |  |  | q4 | qE | No | Sí |
| q4 |  |  |  |  | qE | **Sí** (`PR_DOME`) | No |
| qE |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `dome` | q0 –d→ q1 –o→ q2 –m→ q3 –e→ q4 | ✅ acepta | rechaza |
| `dom` | q0 –d→ q1 –o→ q2 –m→ q3 | ❌ rechaza | acepta |
| `Dome` | q0 –D→ qE –o→ qE –m→ qE –e→ qE | ❌ rechaza | acepta |
| `domeX` | q0 –d→ q1 –o→ q2 –m→ q3 –e→ q4 –X→ qE | ❌ rechaza | acepta |
| `dx` | q0 –d→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-sensor"></a>

### `sensor` → `PR_SENSOR`

Declara un sensor.

**ER:** `sensor` · **Estados:** q0, q1, q2, q3, q4, q5, q6 + `qE` · **F** = {q6} · **F'** (negado) = {q0, q1, q2, q3, q4, q5, qE}

| Original | Negado |
|---|---|
| ![sensor](img/lexema/pr-sensor.svg) | ![¬sensor](img/lexema/pr-sensor-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**: `q0` = nada leído · `q1` = `s` · `q2` = `se` · `q3` = `sen` · `q4` = `sens` · `q5` = `senso` · `q6` = `sensor` completa → **acepta** y devuelve `PR_SENSOR`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `sensor` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `sensor`**: la cadena vacía (`q0`), las palabras a medias (`s`, `se`, `sen`, `sens`, `senso`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `sensor`.

**No produce error léxico:** lo que no es `sensor` puede ser otra palabra reservada o un `ID`.

| Estado | `s` | `e` | `n` | `o` | `r` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  |  | qE | No | Sí |
| q2 |  |  | q3 |  |  | qE | No | Sí |
| q3 | q4 |  |  |  |  | qE | No | Sí |
| q4 |  |  |  | q5 |  | qE | No | Sí |
| q5 |  |  |  |  | q6 | qE | No | Sí |
| q6 |  |  |  |  |  | qE | **Sí** (`PR_SENSOR`) | No |
| qE |  |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `sensor` | q0 –s→ q1 –e→ q2 –n→ q3 –s→ q4 –o→ q5 –r→ q6 | ✅ acepta | rechaza |
| `senso` | q0 –s→ q1 –e→ q2 –n→ q3 –s→ q4 –o→ q5 | ❌ rechaza | acepta |
| `Sensor` | q0 –S→ qE –e→ qE –n→ qE –s→ qE –o→ qE –r→ qE | ❌ rechaza | acepta |
| `sensorX` | q0 –s→ q1 –e→ q2 –n→ q3 –s→ q4 –o→ q5 –r→ q6 –X→ qE | ❌ rechaza | acepta |
| `sx` | q0 –s→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-actuator"></a>

### `actuator` → `PR_ACTUATOR`

Declara un actuador.

**ER:** `actuator` · **Estados:** q0, q1, q2, q3, q4, q5, q6, q7, q8 + `qE` · **F** = {q8} · **F'** (negado) = {q0, q1, q2, q3, q4, q5, q6, q7, qE}

| Original | Negado |
|---|---|
| ![actuator](img/lexema/pr-actuator.svg) | ![¬actuator](img/lexema/pr-actuator-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**: `q0` = nada leído · `q1` = `a` · `q2` = `ac` · `q3` = `act` · `q4` = `actu` · `q5` = `actua` · `q6` = `actuat` · `q7` = `actuato` · `q8` = `actuator` completa → **acepta** y devuelve `PR_ACTUATOR`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `actuator` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `actuator`**: la cadena vacía (`q0`), las palabras a medias (`a`, `ac`, `act`, `actu`, `actua`, `actuat`, `actuato`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `actuator`.

**No produce error léxico:** lo que no es `actuator` puede ser otra palabra reservada o un `ID`.

| Estado | `a` | `c` | `t` | `u` | `o` | `r` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  |  |  | qE | No | Sí |
| q2 |  |  | q3 |  |  |  | qE | No | Sí |
| q3 |  |  |  | q4 |  |  | qE | No | Sí |
| q4 | q5 |  |  |  |  |  | qE | No | Sí |
| q5 |  |  | q6 |  |  |  | qE | No | Sí |
| q6 |  |  |  |  | q7 |  | qE | No | Sí |
| q7 |  |  |  |  |  | q8 | qE | No | Sí |
| q8 |  |  |  |  |  |  | qE | **Sí** (`PR_ACTUATOR`) | No |
| qE |  |  |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `actuator` | q0 –a→ q1 –c→ q2 –t→ q3 –u→ q4 –a→ q5 –t→ q6 –o→ q7 –r→ q8 | ✅ acepta | rechaza |
| `actuato` | q0 –a→ q1 –c→ q2 –t→ q3 –u→ q4 –a→ q5 –t→ q6 –o→ q7 | ❌ rechaza | acepta |
| `Actuator` | q0 –A→ qE –c→ qE –t→ qE –u→ qE –a→ qE –t→ qE –o→ qE –r→ qE | ❌ rechaza | acepta |
| `actuatorX` | q0 –a→ q1 –c→ q2 –t→ q3 … –o→ q7 –r→ q8 –X→ qE | ❌ rechaza | acepta |
| `ax` | q0 –a→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-temperature"></a>

### `temperature` → `PR_TEMPERATURE`

Tipo de sensor de temperatura.

**ER:** `temperature` · **Estados:** q0, q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11 + `qE` · **F** = {q11} · **F'** (negado) = {q0, q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, qE}

| Original | Negado |
|---|---|
| ![temperature](img/lexema/pr-temperature.svg) | ![¬temperature](img/lexema/pr-temperature-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**: `q0` = nada leído · `q1` = `t` · `q2` = `te` · `q3` = `tem` · `q4` = `temp` · `q5` = `tempe` · `q6` = `temper` · `q7` = `tempera` · `q8` = `temperat` · `q9` = `temperatu` · `q10` = `temperatur` · `q11` = `temperature` completa → **acepta** y devuelve `PR_TEMPERATURE`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `temperature` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `temperature`**: la cadena vacía (`q0`), las palabras a medias (`t`, `te`, `tem`, `temp`, `tempe`, `temper`, `tempera`, `temperat`, `temperatu`, `temperatur`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `temperature`.

**No produce error léxico:** lo que no es `temperature` puede ser otra palabra reservada o un `ID`.

| Estado | `t` | `e` | `m` | `p` | `r` | `a` | `u` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  |  |  |  | qE | No | Sí |
| q2 |  |  | q3 |  |  |  |  | qE | No | Sí |
| q3 |  |  |  | q4 |  |  |  | qE | No | Sí |
| q4 |  | q5 |  |  |  |  |  | qE | No | Sí |
| q5 |  |  |  |  | q6 |  |  | qE | No | Sí |
| q6 |  |  |  |  |  | q7 |  | qE | No | Sí |
| q7 | q8 |  |  |  |  |  |  | qE | No | Sí |
| q8 |  |  |  |  |  |  | q9 | qE | No | Sí |
| q9 |  |  |  |  | q10 |  |  | qE | No | Sí |
| q10 |  | q11 |  |  |  |  |  | qE | No | Sí |
| q11 |  |  |  |  |  |  |  | qE | **Sí** (`PR_TEMPERATURE`) | No |
| qE |  |  |  |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `temperature` | q0 –t→ q1 –e→ q2 –m→ q3 … –u→ q9 –r→ q10 –e→ q11 | ✅ acepta | rechaza |
| `temperatur` | q0 –t→ q1 –e→ q2 –m→ q3 … –t→ q8 –u→ q9 –r→ q10 | ❌ rechaza | acepta |
| `Temperature` | q0 –T→ qE –e→ qE –m→ qE … –u→ qE –r→ qE –e→ qE | ❌ rechaza | acepta |
| `temperatureX` | q0 –t→ q1 –e→ q2 –m→ q3 … –r→ q10 –e→ q11 –X→ qE | ❌ rechaza | acepta |
| `tx` | q0 –t→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-humidity"></a>

### `humidity` → `PR_HUMIDITY`

Tipo de sensor de humedad ambiental.

**ER:** `humidity` · **Estados:** q0, q1, q2, q3, q4, q5, q6, q7, q8 + `qE` · **F** = {q8} · **F'** (negado) = {q0, q1, q2, q3, q4, q5, q6, q7, qE}

| Original | Negado |
|---|---|
| ![humidity](img/lexema/pr-humidity.svg) | ![¬humidity](img/lexema/pr-humidity-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**: `q0` = nada leído · `q1` = `h` · `q2` = `hu` · `q3` = `hum` · `q4` = `humi` · `q5` = `humid` · `q6` = `humidi` · `q7` = `humidit` · `q8` = `humidity` completa → **acepta** y devuelve `PR_HUMIDITY`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `humidity` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `humidity`**: la cadena vacía (`q0`), las palabras a medias (`h`, `hu`, `hum`, `humi`, `humid`, `humidi`, `humidit`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `humidity`.

**No produce error léxico:** lo que no es `humidity` puede ser otra palabra reservada o un `ID`.

| Estado | `h` | `u` | `m` | `i` | `d` | `t` | `y` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  |  |  |  | qE | No | Sí |
| q2 |  |  | q3 |  |  |  |  | qE | No | Sí |
| q3 |  |  |  | q4 |  |  |  | qE | No | Sí |
| q4 |  |  |  |  | q5 |  |  | qE | No | Sí |
| q5 |  |  |  | q6 |  |  |  | qE | No | Sí |
| q6 |  |  |  |  |  | q7 |  | qE | No | Sí |
| q7 |  |  |  |  |  |  | q8 | qE | No | Sí |
| q8 |  |  |  |  |  |  |  | qE | **Sí** (`PR_HUMIDITY`) | No |
| qE |  |  |  |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `humidity` | q0 –h→ q1 –u→ q2 –m→ q3 –i→ q4 –d→ q5 –i→ q6 –t→ q7 –y→ q8 | ✅ acepta | rechaza |
| `humidit` | q0 –h→ q1 –u→ q2 –m→ q3 –i→ q4 –d→ q5 –i→ q6 –t→ q7 | ❌ rechaza | acepta |
| `Humidity` | q0 –H→ qE –u→ qE –m→ qE –i→ qE –d→ qE –i→ qE –t→ qE –y→ qE | ❌ rechaza | acepta |
| `humidityX` | q0 –h→ q1 –u→ q2 –m→ q3 … –t→ q7 –y→ q8 –X→ qE | ❌ rechaza | acepta |
| `hx` | q0 –h→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-soil"></a>

### `soil` → `PR_SOIL`

Tipo de sensor de humedad del suelo.

**ER:** `soil` · **Estados:** q0, q1, q2, q3, q4 + `qE` · **F** = {q4} · **F'** (negado) = {q0, q1, q2, q3, qE}

| Original | Negado |
|---|---|
| ![soil](img/lexema/pr-soil.svg) | ![¬soil](img/lexema/pr-soil-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `s`.
- `q2`: ya leyó `so`.
- `q3`: ya leyó `soi`.
- `q4`: leyó `soil` completa → **acepta** y devuelve `PR_SOIL`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `soil` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `soil`**: la cadena vacía (`q0`), las palabras a medias (`s`, `so`, `soi`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `soil`.

**No produce error léxico:** lo que no es `soil` puede ser otra palabra reservada o un `ID`.

| Estado | `s` | `o` | `i` | `l` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  | qE | No | Sí |
| q2 |  |  | q3 |  | qE | No | Sí |
| q3 |  |  |  | q4 | qE | No | Sí |
| q4 |  |  |  |  | qE | **Sí** (`PR_SOIL`) | No |
| qE |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `soil` | q0 –s→ q1 –o→ q2 –i→ q3 –l→ q4 | ✅ acepta | rechaza |
| `soi` | q0 –s→ q1 –o→ q2 –i→ q3 | ❌ rechaza | acepta |
| `Soil` | q0 –S→ qE –o→ qE –i→ qE –l→ qE | ❌ rechaza | acepta |
| `soilX` | q0 –s→ q1 –o→ q2 –i→ q3 –l→ q4 –X→ qE | ❌ rechaza | acepta |
| `sx` | q0 –s→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-light"></a>

### `light` → `PR_LIGHT`

Tipo de sensor de iluminación.

**ER:** `light` · **Estados:** q0, q1, q2, q3, q4, q5 + `qE` · **F** = {q5} · **F'** (negado) = {q0, q1, q2, q3, q4, qE}

| Original | Negado |
|---|---|
| ![light](img/lexema/pr-light.svg) | ![¬light](img/lexema/pr-light-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `l`.
- `q2`: ya leyó `li`.
- `q3`: ya leyó `lig`.
- `q4`: ya leyó `ligh`.
- `q5`: leyó `light` completa → **acepta** y devuelve `PR_LIGHT`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `light` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `light`**: la cadena vacía (`q0`), las palabras a medias (`l`, `li`, `lig`, `ligh`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `light`.

**No produce error léxico:** lo que no es `light` puede ser otra palabra reservada o un `ID`.

| Estado | `l` | `i` | `g` | `h` | `t` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  |  | qE | No | Sí |
| q2 |  |  | q3 |  |  | qE | No | Sí |
| q3 |  |  |  | q4 |  | qE | No | Sí |
| q4 |  |  |  |  | q5 | qE | No | Sí |
| q5 |  |  |  |  |  | qE | **Sí** (`PR_LIGHT`) | No |
| qE |  |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `light` | q0 –l→ q1 –i→ q2 –g→ q3 –h→ q4 –t→ q5 | ✅ acepta | rechaza |
| `ligh` | q0 –l→ q1 –i→ q2 –g→ q3 –h→ q4 | ❌ rechaza | acepta |
| `Light` | q0 –L→ qE –i→ qE –g→ qE –h→ qE –t→ qE | ❌ rechaza | acepta |
| `lightX` | q0 –l→ q1 –i→ q2 –g→ q3 –h→ q4 –t→ q5 –X→ qE | ❌ rechaza | acepta |
| `lx` | q0 –l→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-co2"></a>

### `co2` → `PR_CO2`

Tipo de sensor de CO2.

**ER:** `co2` · **Estados:** q0, q1, q2, q3 + `qE` · **F** = {q3} · **F'** (negado) = {q0, q1, q2, qE}

| Original | Negado |
|---|---|
| ![co2](img/lexema/pr-co2.svg) | ![¬co2](img/lexema/pr-co2-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `c`.
- `q2`: ya leyó `co`.
- `q3`: leyó `co2` completa → **acepta** y devuelve `PR_CO2`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `co2` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `co2`**: la cadena vacía (`q0`), las palabras a medias (`c`, `co`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `co2`.

**No produce error léxico:** lo que no es `co2` puede ser otra palabra reservada o un `ID`.

| Estado | `c` | `o` | `2` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|
| → q0 | q1 |  |  | qE | No | Sí |
| q1 |  | q2 |  | qE | No | Sí |
| q2 |  |  | q3 | qE | No | Sí |
| q3 |  |  |  | qE | **Sí** (`PR_CO2`) | No |
| qE |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `co2` | q0 –c→ q1 –o→ q2 –2→ q3 | ✅ acepta | rechaza |
| `co` | q0 –c→ q1 –o→ q2 | ❌ rechaza | acepta |
| `Co2` | q0 –C→ qE –o→ qE –2→ qE | ❌ rechaza | acepta |
| `co2X` | q0 –c→ q1 –o→ q2 –2→ q3 –X→ qE | ❌ rechaza | acepta |
| `cx` | q0 –c→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-irrigation"></a>

### `irrigation` → `PR_IRRIGATION`

Tipo de actuador de riego.

**ER:** `irrigation` · **Estados:** q0, q1, q2, q3, q4, q5, q6, q7, q8, q9, q10 + `qE` · **F** = {q10} · **F'** (negado) = {q0, q1, q2, q3, q4, q5, q6, q7, q8, q9, qE}

| Original | Negado |
|---|---|
| ![irrigation](img/lexema/pr-irrigation.svg) | ![¬irrigation](img/lexema/pr-irrigation-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**: `q0` = nada leído · `q1` = `i` · `q2` = `ir` · `q3` = `irr` · `q4` = `irri` · `q5` = `irrig` · `q6` = `irriga` · `q7` = `irrigat` · `q8` = `irrigati` · `q9` = `irrigatio` · `q10` = `irrigation` completa → **acepta** y devuelve `PR_IRRIGATION`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `irrigation` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `irrigation`**: la cadena vacía (`q0`), las palabras a medias (`i`, `ir`, `irr`, `irri`, `irrig`, `irriga`, `irrigat`, `irrigati`, `irrigatio`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `irrigation`.

**No produce error léxico:** lo que no es `irrigation` puede ser otra palabra reservada o un `ID`.

| Estado | `i` | `r` | `g` | `a` | `t` | `o` | `n` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  |  |  |  | qE | No | Sí |
| q2 |  | q3 |  |  |  |  |  | qE | No | Sí |
| q3 | q4 |  |  |  |  |  |  | qE | No | Sí |
| q4 |  |  | q5 |  |  |  |  | qE | No | Sí |
| q5 |  |  |  | q6 |  |  |  | qE | No | Sí |
| q6 |  |  |  |  | q7 |  |  | qE | No | Sí |
| q7 | q8 |  |  |  |  |  |  | qE | No | Sí |
| q8 |  |  |  |  |  | q9 |  | qE | No | Sí |
| q9 |  |  |  |  |  |  | q10 | qE | No | Sí |
| q10 |  |  |  |  |  |  |  | qE | **Sí** (`PR_IRRIGATION`) | No |
| qE |  |  |  |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `irrigation` | q0 –i→ q1 –r→ q2 –r→ q3 … –i→ q8 –o→ q9 –n→ q10 | ✅ acepta | rechaza |
| `irrigatio` | q0 –i→ q1 –r→ q2 –r→ q3 … –t→ q7 –i→ q8 –o→ q9 | ❌ rechaza | acepta |
| `Irrigation` | q0 –I→ qE –r→ qE –r→ qE … –i→ qE –o→ qE –n→ qE | ❌ rechaza | acepta |
| `irrigationX` | q0 –i→ q1 –r→ q2 –r→ q3 … –o→ q9 –n→ q10 –X→ qE | ❌ rechaza | acepta |
| `ix` | q0 –i→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-ventilation"></a>

### `ventilation` → `PR_VENTILATION`

Tipo de actuador de ventilación.

**ER:** `ventilation` · **Estados:** q0, q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11 + `qE` · **F** = {q11} · **F'** (negado) = {q0, q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, qE}

| Original | Negado |
|---|---|
| ![ventilation](img/lexema/pr-ventilation.svg) | ![¬ventilation](img/lexema/pr-ventilation-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**: `q0` = nada leído · `q1` = `v` · `q2` = `ve` · `q3` = `ven` · `q4` = `vent` · `q5` = `venti` · `q6` = `ventil` · `q7` = `ventila` · `q8` = `ventilat` · `q9` = `ventilati` · `q10` = `ventilatio` · `q11` = `ventilation` completa → **acepta** y devuelve `PR_VENTILATION`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `ventilation` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `ventilation`**: la cadena vacía (`q0`), las palabras a medias (`v`, `ve`, `ven`, `vent`, `venti`, `ventil`, `ventila`, `ventilat`, `ventilati`, `ventilatio`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `ventilation`.

**No produce error léxico:** lo que no es `ventilation` puede ser otra palabra reservada o un `ID`.

| Estado | `v` | `e` | `n` | `t` | `i` | `l` | `a` | `o` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  |  |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  |  |  |  |  | qE | No | Sí |
| q2 |  |  | q3 |  |  |  |  |  | qE | No | Sí |
| q3 |  |  |  | q4 |  |  |  |  | qE | No | Sí |
| q4 |  |  |  |  | q5 |  |  |  | qE | No | Sí |
| q5 |  |  |  |  |  | q6 |  |  | qE | No | Sí |
| q6 |  |  |  |  |  |  | q7 |  | qE | No | Sí |
| q7 |  |  |  | q8 |  |  |  |  | qE | No | Sí |
| q8 |  |  |  |  | q9 |  |  |  | qE | No | Sí |
| q9 |  |  |  |  |  |  |  | q10 | qE | No | Sí |
| q10 |  |  | q11 |  |  |  |  |  | qE | No | Sí |
| q11 |  |  |  |  |  |  |  |  | qE | **Sí** (`PR_VENTILATION`) | No |
| qE |  |  |  |  |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `ventilation` | q0 –v→ q1 –e→ q2 –n→ q3 … –i→ q9 –o→ q10 –n→ q11 | ✅ acepta | rechaza |
| `ventilatio` | q0 –v→ q1 –e→ q2 –n→ q3 … –t→ q8 –i→ q9 –o→ q10 | ❌ rechaza | acepta |
| `Ventilation` | q0 –V→ qE –e→ qE –n→ qE … –i→ qE –o→ qE –n→ qE | ❌ rechaza | acepta |
| `ventilationX` | q0 –v→ q1 –e→ q2 –n→ q3 … –o→ q10 –n→ q11 –X→ qE | ❌ rechaza | acepta |
| `vx` | q0 –v→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-lighting"></a>

### `lighting` → `PR_LIGHTING`

Tipo de actuador de iluminación.

**ER:** `lighting` · **Estados:** q0, q1, q2, q3, q4, q5, q6, q7, q8 + `qE` · **F** = {q8} · **F'** (negado) = {q0, q1, q2, q3, q4, q5, q6, q7, qE}

| Original | Negado |
|---|---|
| ![lighting](img/lexema/pr-lighting.svg) | ![¬lighting](img/lexema/pr-lighting-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**: `q0` = nada leído · `q1` = `l` · `q2` = `li` · `q3` = `lig` · `q4` = `ligh` · `q5` = `light` · `q6` = `lighti` · `q7` = `lightin` · `q8` = `lighting` completa → **acepta** y devuelve `PR_LIGHTING`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `lighting` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `lighting`**: la cadena vacía (`q0`), las palabras a medias (`l`, `li`, `lig`, `ligh`, `light`, `lighti`, `lightin`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `lighting`.

**No produce error léxico:** lo que no es `lighting` puede ser otra palabra reservada o un `ID`.

| Estado | `l` | `i` | `g` | `h` | `t` | `n` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  |  |  | qE | No | Sí |
| q2 |  |  | q3 |  |  |  | qE | No | Sí |
| q3 |  |  |  | q4 |  |  | qE | No | Sí |
| q4 |  |  |  |  | q5 |  | qE | No | Sí |
| q5 |  | q6 |  |  |  |  | qE | No | Sí |
| q6 |  |  |  |  |  | q7 | qE | No | Sí |
| q7 |  |  | q8 |  |  |  | qE | No | Sí |
| q8 |  |  |  |  |  |  | qE | **Sí** (`PR_LIGHTING`) | No |
| qE |  |  |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `lighting` | q0 –l→ q1 –i→ q2 –g→ q3 –h→ q4 –t→ q5 –i→ q6 –n→ q7 –g→ q8 | ✅ acepta | rechaza |
| `lightin` | q0 –l→ q1 –i→ q2 –g→ q3 –h→ q4 –t→ q5 –i→ q6 –n→ q7 | ❌ rechaza | acepta |
| `Lighting` | q0 –L→ qE –i→ qE –g→ qE –h→ qE –t→ qE –i→ qE –n→ qE –g→ qE | ❌ rechaza | acepta |
| `lightingX` | q0 –l→ q1 –i→ q2 –g→ q3 … –n→ q7 –g→ q8 –X→ qE | ❌ rechaza | acepta |
| `lx` | q0 –l→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-activate"></a>

### `activate` → `PR_ACTIVATE`

Enciende un actuador.

**ER:** `activate` · **Estados:** q0, q1, q2, q3, q4, q5, q6, q7, q8 + `qE` · **F** = {q8} · **F'** (negado) = {q0, q1, q2, q3, q4, q5, q6, q7, qE}

| Original | Negado |
|---|---|
| ![activate](img/lexema/pr-activate.svg) | ![¬activate](img/lexema/pr-activate-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**: `q0` = nada leído · `q1` = `a` · `q2` = `ac` · `q3` = `act` · `q4` = `acti` · `q5` = `activ` · `q6` = `activa` · `q7` = `activat` · `q8` = `activate` completa → **acepta** y devuelve `PR_ACTIVATE`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `activate` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `activate`**: la cadena vacía (`q0`), las palabras a medias (`a`, `ac`, `act`, `acti`, `activ`, `activa`, `activat`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `activate`.

**No produce error léxico:** lo que no es `activate` puede ser otra palabra reservada o un `ID`.

| Estado | `a` | `c` | `t` | `i` | `v` | `e` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  |  |  | qE | No | Sí |
| q2 |  |  | q3 |  |  |  | qE | No | Sí |
| q3 |  |  |  | q4 |  |  | qE | No | Sí |
| q4 |  |  |  |  | q5 |  | qE | No | Sí |
| q5 | q6 |  |  |  |  |  | qE | No | Sí |
| q6 |  |  | q7 |  |  |  | qE | No | Sí |
| q7 |  |  |  |  |  | q8 | qE | No | Sí |
| q8 |  |  |  |  |  |  | qE | **Sí** (`PR_ACTIVATE`) | No |
| qE |  |  |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `activate` | q0 –a→ q1 –c→ q2 –t→ q3 –i→ q4 –v→ q5 –a→ q6 –t→ q7 –e→ q8 | ✅ acepta | rechaza |
| `activat` | q0 –a→ q1 –c→ q2 –t→ q3 –i→ q4 –v→ q5 –a→ q6 –t→ q7 | ❌ rechaza | acepta |
| `Activate` | q0 –A→ qE –c→ qE –t→ qE –i→ qE –v→ qE –a→ qE –t→ qE –e→ qE | ❌ rechaza | acepta |
| `activateX` | q0 –a→ q1 –c→ q2 –t→ q3 … –t→ q7 –e→ q8 –X→ qE | ❌ rechaza | acepta |
| `ax` | q0 –a→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-deactivate"></a>

### `deactivate` → `PR_DEACTIVATE`

Apaga un actuador.

**ER:** `deactivate` · **Estados:** q0, q1, q2, q3, q4, q5, q6, q7, q8, q9, q10 + `qE` · **F** = {q10} · **F'** (negado) = {q0, q1, q2, q3, q4, q5, q6, q7, q8, q9, qE}

| Original | Negado |
|---|---|
| ![deactivate](img/lexema/pr-deactivate.svg) | ![¬deactivate](img/lexema/pr-deactivate-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**: `q0` = nada leído · `q1` = `d` · `q2` = `de` · `q3` = `dea` · `q4` = `deac` · `q5` = `deact` · `q6` = `deacti` · `q7` = `deactiv` · `q8` = `deactiva` · `q9` = `deactivat` · `q10` = `deactivate` completa → **acepta** y devuelve `PR_DEACTIVATE`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `deactivate` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `deactivate`**: la cadena vacía (`q0`), las palabras a medias (`d`, `de`, `dea`, `deac`, `deact`, `deacti`, `deactiv`, `deactiva`, `deactivat`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `deactivate`.

**No produce error léxico:** lo que no es `deactivate` puede ser otra palabra reservada o un `ID`.

| Estado | `d` | `e` | `a` | `c` | `t` | `i` | `v` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  |  |  |  | qE | No | Sí |
| q2 |  |  | q3 |  |  |  |  | qE | No | Sí |
| q3 |  |  |  | q4 |  |  |  | qE | No | Sí |
| q4 |  |  |  |  | q5 |  |  | qE | No | Sí |
| q5 |  |  |  |  |  | q6 |  | qE | No | Sí |
| q6 |  |  |  |  |  |  | q7 | qE | No | Sí |
| q7 |  |  | q8 |  |  |  |  | qE | No | Sí |
| q8 |  |  |  |  | q9 |  |  | qE | No | Sí |
| q9 |  | q10 |  |  |  |  |  | qE | No | Sí |
| q10 |  |  |  |  |  |  |  | qE | **Sí** (`PR_DEACTIVATE`) | No |
| qE |  |  |  |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `deactivate` | q0 –d→ q1 –e→ q2 –a→ q3 … –a→ q8 –t→ q9 –e→ q10 | ✅ acepta | rechaza |
| `deactivat` | q0 –d→ q1 –e→ q2 –a→ q3 … –v→ q7 –a→ q8 –t→ q9 | ❌ rechaza | acepta |
| `Deactivate` | q0 –D→ qE –e→ qE –a→ qE … –a→ qE –t→ qE –e→ qE | ❌ rechaza | acepta |
| `deactivateX` | q0 –d→ q1 –e→ q2 –a→ q3 … –t→ q9 –e→ q10 –X→ qE | ❌ rechaza | acepta |
| `dx` | q0 –d→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-alert"></a>

### `alert` → `PR_ALERT`

Genera una alerta.

**ER:** `alert` · **Estados:** q0, q1, q2, q3, q4, q5 + `qE` · **F** = {q5} · **F'** (negado) = {q0, q1, q2, q3, q4, qE}

| Original | Negado |
|---|---|
| ![alert](img/lexema/pr-alert.svg) | ![¬alert](img/lexema/pr-alert-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `a`.
- `q2`: ya leyó `al`.
- `q3`: ya leyó `ale`.
- `q4`: ya leyó `aler`.
- `q5`: leyó `alert` completa → **acepta** y devuelve `PR_ALERT`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `alert` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `alert`**: la cadena vacía (`q0`), las palabras a medias (`a`, `al`, `ale`, `aler`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `alert`.

**No produce error léxico:** lo que no es `alert` puede ser otra palabra reservada o un `ID`.

| Estado | `a` | `l` | `e` | `r` | `t` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  |  | qE | No | Sí |
| q2 |  |  | q3 |  |  | qE | No | Sí |
| q3 |  |  |  | q4 |  | qE | No | Sí |
| q4 |  |  |  |  | q5 | qE | No | Sí |
| q5 |  |  |  |  |  | qE | **Sí** (`PR_ALERT`) | No |
| qE |  |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `alert` | q0 –a→ q1 –l→ q2 –e→ q3 –r→ q4 –t→ q5 | ✅ acepta | rechaza |
| `aler` | q0 –a→ q1 –l→ q2 –e→ q3 –r→ q4 | ❌ rechaza | acepta |
| `Alert` | q0 –A→ qE –l→ qE –e→ qE –r→ qE –t→ qE | ❌ rechaza | acepta |
| `alertX` | q0 –a→ q1 –l→ q2 –e→ q3 –r→ q4 –t→ q5 –X→ qE | ❌ rechaza | acepta |
| `ax` | q0 –a→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-log"></a>

### `log` → `PR_LOG`

Registra un evento.

**ER:** `log` · **Estados:** q0, q1, q2, q3 + `qE` · **F** = {q3} · **F'** (negado) = {q0, q1, q2, qE}

| Original | Negado |
|---|---|
| ![log](img/lexema/pr-log.svg) | ![¬log](img/lexema/pr-log-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `l`.
- `q2`: ya leyó `lo`.
- `q3`: leyó `log` completa → **acepta** y devuelve `PR_LOG`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `log` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `log`**: la cadena vacía (`q0`), las palabras a medias (`l`, `lo`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `log`.

**No produce error léxico:** lo que no es `log` puede ser otra palabra reservada o un `ID`.

| Estado | `l` | `o` | `g` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|
| → q0 | q1 |  |  | qE | No | Sí |
| q1 |  | q2 |  | qE | No | Sí |
| q2 |  |  | q3 | qE | No | Sí |
| q3 |  |  |  | qE | **Sí** (`PR_LOG`) | No |
| qE |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `log` | q0 –l→ q1 –o→ q2 –g→ q3 | ✅ acepta | rechaza |
| `lo` | q0 –l→ q1 –o→ q2 | ❌ rechaza | acepta |
| `Log` | q0 –L→ qE –o→ qE –g→ qE | ❌ rechaza | acepta |
| `logX` | q0 –l→ q1 –o→ q2 –g→ q3 –X→ qE | ❌ rechaza | acepta |
| `lx` | q0 –l→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-every"></a>

### `every` → `PR_EVERY`

Define un intervalo de monitoreo.

**ER:** `every` · **Estados:** q0, q1, q2, q3, q4, q5 + `qE` · **F** = {q5} · **F'** (negado) = {q0, q1, q2, q3, q4, qE}

| Original | Negado |
|---|---|
| ![every](img/lexema/pr-every.svg) | ![¬every](img/lexema/pr-every-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `e`.
- `q2`: ya leyó `ev`.
- `q3`: ya leyó `eve`.
- `q4`: ya leyó `ever`.
- `q5`: leyó `every` completa → **acepta** y devuelve `PR_EVERY`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `every` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `every`**: la cadena vacía (`q0`), las palabras a medias (`e`, `ev`, `eve`, `ever`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `every`.

**No produce error léxico:** lo que no es `every` puede ser otra palabra reservada o un `ID`.

| Estado | `e` | `v` | `r` | `y` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  | qE | No | Sí |
| q2 | q3 |  |  |  | qE | No | Sí |
| q3 |  |  | q4 |  | qE | No | Sí |
| q4 |  |  |  | q5 | qE | No | Sí |
| q5 |  |  |  |  | qE | **Sí** (`PR_EVERY`) | No |
| qE |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `every` | q0 –e→ q1 –v→ q2 –e→ q3 –r→ q4 –y→ q5 | ✅ acepta | rechaza |
| `ever` | q0 –e→ q1 –v→ q2 –e→ q3 –r→ q4 | ❌ rechaza | acepta |
| `Every` | q0 –E→ qE –v→ qE –e→ qE –r→ qE –y→ qE | ❌ rechaza | acepta |
| `everyX` | q0 –e→ q1 –v→ q2 –e→ q3 –r→ q4 –y→ q5 –X→ qE | ❌ rechaza | acepta |
| `ex` | q0 –e→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-if"></a>

### `if` → `PR_IF`

Inicia una condición.

**ER:** `if` · **Estados:** q0, q1, q2 + `qE` · **F** = {q2} · **F'** (negado) = {q0, q1, qE}

| Original | Negado |
|---|---|
| ![if](img/lexema/pr-if.svg) | ![¬if](img/lexema/pr-if-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `i`.
- `q2`: leyó `if` completa → **acepta** y devuelve `PR_IF`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `if` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `if`**: la cadena vacía (`q0`), las palabras a medias (`i`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `if`.

**No produce error léxico:** lo que no es `if` puede ser otra palabra reservada o un `ID`.

| Estado | `i` | `f` | resto | Acepta | Negado |
|---|---|---|---|---|---|
| → q0 | q1 |  | qE | No | Sí |
| q1 |  | q2 | qE | No | Sí |
| q2 |  |  | qE | **Sí** (`PR_IF`) | No |
| qE |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `if` | q0 –i→ q1 –f→ q2 | ✅ acepta | rechaza |
| `i` | q0 –i→ q1 | ❌ rechaza | acepta |
| `If` | q0 –I→ qE –f→ qE | ❌ rechaza | acepta |
| `ifX` | q0 –i→ q1 –f→ q2 –X→ qE | ❌ rechaza | acepta |
| `ix` | q0 –i→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-else"></a>

### `else` → `PR_ELSE`

Rama alternativa.

**ER:** `else` · **Estados:** q0, q1, q2, q3, q4 + `qE` · **F** = {q4} · **F'** (negado) = {q0, q1, q2, q3, qE}

| Original | Negado |
|---|---|
| ![else](img/lexema/pr-else.svg) | ![¬else](img/lexema/pr-else-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `e`.
- `q2`: ya leyó `el`.
- `q3`: ya leyó `els`.
- `q4`: leyó `else` completa → **acepta** y devuelve `PR_ELSE`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `else` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `else`**: la cadena vacía (`q0`), las palabras a medias (`e`, `el`, `els`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `else`.

**No produce error léxico:** lo que no es `else` puede ser otra palabra reservada o un `ID`.

| Estado | `e` | `l` | `s` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|
| → q0 | q1 |  |  | qE | No | Sí |
| q1 |  | q2 |  | qE | No | Sí |
| q2 |  |  | q3 | qE | No | Sí |
| q3 | q4 |  |  | qE | No | Sí |
| q4 |  |  |  | qE | **Sí** (`PR_ELSE`) | No |
| qE |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `else` | q0 –e→ q1 –l→ q2 –s→ q3 –e→ q4 | ✅ acepta | rechaza |
| `els` | q0 –e→ q1 –l→ q2 –s→ q3 | ❌ rechaza | acepta |
| `Else` | q0 –E→ qE –l→ qE –s→ qE –e→ qE | ❌ rechaza | acepta |
| `elseX` | q0 –e→ q1 –l→ q2 –s→ q3 –e→ q4 –X→ qE | ❌ rechaza | acepta |
| `ex` | q0 –e→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-and"></a>

### `and` → `PR_AND`

Conjunción lógica.

**ER:** `and` · **Estados:** q0, q1, q2, q3 + `qE` · **F** = {q3} · **F'** (negado) = {q0, q1, q2, qE}

| Original | Negado |
|---|---|
| ![and](img/lexema/pr-and.svg) | ![¬and](img/lexema/pr-and-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `a`.
- `q2`: ya leyó `an`.
- `q3`: leyó `and` completa → **acepta** y devuelve `PR_AND`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `and` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `and`**: la cadena vacía (`q0`), las palabras a medias (`a`, `an`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `and`.

**No produce error léxico:** lo que no es `and` puede ser otra palabra reservada o un `ID`.

| Estado | `a` | `n` | `d` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|
| → q0 | q1 |  |  | qE | No | Sí |
| q1 |  | q2 |  | qE | No | Sí |
| q2 |  |  | q3 | qE | No | Sí |
| q3 |  |  |  | qE | **Sí** (`PR_AND`) | No |
| qE |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `and` | q0 –a→ q1 –n→ q2 –d→ q3 | ✅ acepta | rechaza |
| `an` | q0 –a→ q1 –n→ q2 | ❌ rechaza | acepta |
| `And` | q0 –A→ qE –n→ qE –d→ qE | ❌ rechaza | acepta |
| `andX` | q0 –a→ q1 –n→ q2 –d→ q3 –X→ qE | ❌ rechaza | acepta |
| `ax` | q0 –a→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-or"></a>

### `or` → `PR_OR`

Disyunción lógica.

**ER:** `or` · **Estados:** q0, q1, q2 + `qE` · **F** = {q2} · **F'** (negado) = {q0, q1, qE}

| Original | Negado |
|---|---|
| ![or](img/lexema/pr-or.svg) | ![¬or](img/lexema/pr-or-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `o`.
- `q2`: leyó `or` completa → **acepta** y devuelve `PR_OR`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `or` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `or`**: la cadena vacía (`q0`), las palabras a medias (`o`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `or`.

**No produce error léxico:** lo que no es `or` puede ser otra palabra reservada o un `ID`.

| Estado | `o` | `r` | resto | Acepta | Negado |
|---|---|---|---|---|---|
| → q0 | q1 |  | qE | No | Sí |
| q1 |  | q2 | qE | No | Sí |
| q2 |  |  | qE | **Sí** (`PR_OR`) | No |
| qE |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `or` | q0 –o→ q1 –r→ q2 | ✅ acepta | rechaza |
| `o` | q0 –o→ q1 | ❌ rechaza | acepta |
| `Or` | q0 –O→ qE –r→ qE | ❌ rechaza | acepta |
| `orX` | q0 –o→ q1 –r→ q2 –X→ qE | ❌ rechaza | acepta |
| `ox` | q0 –o→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-not"></a>

### `not` → `PR_NOT`

Negación lógica.

**ER:** `not` · **Estados:** q0, q1, q2, q3 + `qE` · **F** = {q3} · **F'** (negado) = {q0, q1, q2, qE}

| Original | Negado |
|---|---|
| ![not](img/lexema/pr-not.svg) | ![¬not](img/lexema/pr-not-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `n`.
- `q2`: ya leyó `no`.
- `q3`: leyó `not` completa → **acepta** y devuelve `PR_NOT`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `not` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `not`**: la cadena vacía (`q0`), las palabras a medias (`n`, `no`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `not`.

**No produce error léxico:** lo que no es `not` puede ser otra palabra reservada o un `ID`.

| Estado | `n` | `o` | `t` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|
| → q0 | q1 |  |  | qE | No | Sí |
| q1 |  | q2 |  | qE | No | Sí |
| q2 |  |  | q3 | qE | No | Sí |
| q3 |  |  |  | qE | **Sí** (`PR_NOT`) | No |
| qE |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `not` | q0 –n→ q1 –o→ q2 –t→ q3 | ✅ acepta | rechaza |
| `no` | q0 –n→ q1 –o→ q2 | ❌ rechaza | acepta |
| `Not` | q0 –N→ qE –o→ qE –t→ qE | ❌ rechaza | acepta |
| `notX` | q0 –n→ q1 –o→ q2 –t→ q3 –X→ qE | ❌ rechaza | acepta |
| `nx` | q0 –n→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-true"></a>

### `true` → `PR_TRUE`

Literal booleano verdadero.

**ER:** `true` · **Estados:** q0, q1, q2, q3, q4 + `qE` · **F** = {q4} · **F'** (negado) = {q0, q1, q2, q3, qE}

| Original | Negado |
|---|---|
| ![true](img/lexema/pr-true.svg) | ![¬true](img/lexema/pr-true-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `t`.
- `q2`: ya leyó `tr`.
- `q3`: ya leyó `tru`.
- `q4`: leyó `true` completa → **acepta** y devuelve `PR_TRUE`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `true` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `true`**: la cadena vacía (`q0`), las palabras a medias (`t`, `tr`, `tru`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `true`.

**No produce error léxico:** lo que no es `true` puede ser otra palabra reservada o un `ID`.

| Estado | `t` | `r` | `u` | `e` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  | qE | No | Sí |
| q2 |  |  | q3 |  | qE | No | Sí |
| q3 |  |  |  | q4 | qE | No | Sí |
| q4 |  |  |  |  | qE | **Sí** (`PR_TRUE`) | No |
| qE |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `true` | q0 –t→ q1 –r→ q2 –u→ q3 –e→ q4 | ✅ acepta | rechaza |
| `tru` | q0 –t→ q1 –r→ q2 –u→ q3 | ❌ rechaza | acepta |
| `True` | q0 –T→ qE –r→ qE –u→ qE –e→ qE | ❌ rechaza | acepta |
| `trueX` | q0 –t→ q1 –r→ q2 –u→ q3 –e→ q4 –X→ qE | ❌ rechaza | acepta |
| `tx` | q0 –t→ q1 –x→ qE | ❌ rechaza | acepta |

<a id="pr-false"></a>

### `false` → `PR_FALSE`

Literal booleano falso.

**ER:** `false` · **Estados:** q0, q1, q2, q3, q4, q5 + `qE` · **F** = {q5} · **F'** (negado) = {q0, q1, q2, q3, q4, qE}

| Original | Negado |
|---|---|
| ![false](img/lexema/pr-false.svg) | ![¬false](img/lexema/pr-false-neg.svg) |

**Cómo funciona:**

Lee la palabra **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `f`.
- `q2`: ya leyó `fa`.
- `q3`: ya leyó `fal`.
- `q4`: ya leyó `fals`.
- `q5`: leyó `false` completa → **acepta** y devuelve `PR_FALSE`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `false` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta **todo lo que no es `false`**: la cadena vacía (`q0`), las palabras a medias (`f`, `fa`, `fal`, `fals`…) y cualquier cadena que se desvía (`qE`). Solo **rechaza** `false`.

**No produce error léxico:** lo que no es `false` puede ser otra palabra reservada o un `ID`.

| Estado | `f` | `a` | `l` | `s` | `e` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  |  | qE | No | Sí |
| q2 |  |  | q3 |  |  | qE | No | Sí |
| q3 |  |  |  | q4 |  | qE | No | Sí |
| q4 |  |  |  |  | q5 | qE | No | Sí |
| q5 |  |  |  |  |  | qE | **Sí** (`PR_FALSE`) | No |
| qE |  |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `false` | q0 –f→ q1 –a→ q2 –l→ q3 –s→ q4 –e→ q5 | ✅ acepta | rechaza |
| `fals` | q0 –f→ q1 –a→ q2 –l→ q3 –s→ q4 | ❌ rechaza | acepta |
| `False` | q0 –F→ qE –a→ qE –l→ qE –s→ qE –e→ qE | ❌ rechaza | acepta |
| `falseX` | q0 –f→ q1 –a→ q2 –l→ q3 –s→ q4 –e→ q5 –X→ qE | ❌ rechaza | acepta |
| `fx` | q0 –f→ q1 –x→ qE | ❌ rechaza | acepta |


---

## Identificador

<a id="id"></a>

### `ID` → `ID`

Nombre definido por el usuario (domo, sensor, actuador).

**ER:** `L (L | D)*` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![ID](img/lexema/id.svg) | ![¬ID](img/lexema/id-neg.svg) |

**Cómo funciona:**

- `q0`: espera el **primer** carácter; tiene que ser letra o `_` (`L`).
- `q1`: ya hay un nombre válido → **acepta**. Se queda en `q1` con más letras, dígitos o `_`.

Un dígito al inicio manda a `qE`: por eso `1abc` no es `ID`.

**En el lexer:** si el lexema aceptado está en la tabla de reservadas, se devuelve `PR_*` en vez de `ID`.

**Negado:** Acepta la cadena vacía (`q0`) y todo lo que cae en `qE`: lo que empieza con dígito o símbolo, o lo que tiene un símbolo en medio (`temp-1`). Rechaza todo nombre válido.

**No produce error por sí solo:** `1abc` lo toma el autómata de números, que lo reporta como **LEX-008** palabra mal formada (desde el 2026-12-11), y `-` lo toma el de `OP_ARIT`.

| Estado | `L` | `L, D` | resto | Acepta | Negado |
|---|---|---|---|---|---|
| → q0 | q1 |  | qE | No | Sí |
| q1 |  | q1 | qE | **Sí** (`ID`) | No |
| qE |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `Tropical01` | q0 –T→ q1 –r→ q1 –o→ q1 … –l→ q1 –0→ q1 –1→ q1 | ✅ acepta | rechaza |
| `_tmp` | q0 –_→ q1 –t→ q1 –m→ q1 –p→ q1 | ✅ acepta | rechaza |
| `x` | q0 –x→ q1 | ✅ acepta | rechaza |
| `1abc` | q0 –1→ qE –a→ qE –b→ qE –c→ qE | ❌ rechaza | acepta |
| `temp-1` | q0 –t→ q1 –e→ q1 –m→ q1 –p→ q1 –-→ qE –1→ qE | ❌ rechaza | acepta |
| `ε (vacía)` | q0 | ❌ rechaza | acepta |


---

## Literales

<a id="lit-entero"></a>

### `LIT_ENTERO` → `LIT_ENTERO`

Número entero sin signo.

**ER:** `D+` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![LIT_ENTERO](img/lexema/lit-entero.svg) | ![¬LIT_ENTERO](img/lexema/lit-entero-neg.svg) |

**Cómo funciona:**

- `q0`: espera un dígito.
- `q1`: ya leyó al menos un dígito → **acepta**. Sigue en `q1` con más dígitos.

No hay signo: `-5` son dos tokens (`OP_ARIT -` y `LIT_ENTERO 5`).

**Negado:** Acepta la cadena vacía y todo lo que tiene algo que no es dígito. No produce error: `25.`, `30C`, `10min` los resuelven los autómatas de real y de unidades.

| Estado | `D` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 | q1 | qE | **Sí** (`LIT_ENTERO`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `25` | q0 –2→ q1 –5→ q1 | ✅ acepta | rechaza |
| `400` | q0 –4→ q1 –0→ q1 –0→ q1 | ✅ acepta | rechaza |
| `0` | q0 –0→ q1 | ✅ acepta | rechaza |
| `2a` | q0 –2→ q1 –a→ qE | ❌ rechaza | acepta |
| `-5` | q0 –-→ qE –5→ qE | ❌ rechaza | acepta |
| `ε (vacía)` | q0 | ❌ rechaza | acepta |

<a id="lit-real"></a>

### `LIT_REAL` → `LIT_REAL`

Número con parte decimal.

**ER:** `D+ \. D+` · **Estados:** q0, q1, q2, q3 + `qE` · **F** = {q3} · **F'** (negado) = {q0, q1, q2, qE}

| Original | Negado |
|---|---|
| ![LIT_REAL](img/lexema/lit-real.svg) | ![¬LIT_REAL](img/lexema/lit-real-neg.svg) |

**Cómo funciona:**

- `q0`: espera un dígito.
- `q1`: parte entera (`25`). **No acepta** aquí: falta el punto.
- `q2`: ya leyó el punto (`25.`). **No acepta**: falta al menos un decimal.
- `q3`: hay al menos un decimal (`25.5`) → **acepta**. Sigue con más dígitos.

**Negado:** Acepta `q0`, `q1`, `q2` y `qE`.

- **`q2` es error `LEX-005` (literal real incompleto):** un punto sin decimales, como `25.`.
- `q1` no es error: `25` ya lo acepta el autómata de `LIT_ENTERO`.

| Estado | `D` | `.` | resto | Acepta | Negado |
|---|---|---|---|---|---|
| → q0 | q1 |  | qE | No | Sí |
| q1 | q1 | q2 | qE | No | Sí |
| q2 | q3 |  | qE | No | Sí → **LEX-005** |
| q3 | q3 |  | qE | **Sí** (`LIT_REAL`) | No |
| qE |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `25.5` | q0 –2→ q1 –5→ q1 –.→ q2 –5→ q3 | ✅ acepta | rechaza |
| `0.75` | q0 –0→ q1 –.→ q2 –7→ q3 –5→ q3 | ✅ acepta | rechaza |
| `25` | q0 –2→ q1 –5→ q1 | ❌ rechaza | acepta |
| `25.` | q0 –2→ q1 –5→ q1 –.→ q2 | ❌ rechaza | acepta → **LEX-005** |
| `.5` | q0 –.→ qE –5→ qE | ❌ rechaza | acepta |
| `1.2.3` | q0 –1→ q1 –.→ q2 –2→ q3 –.→ qE –3→ qE | ❌ rechaza | acepta |

<a id="lit-temp"></a>

### `LIT_TEMP` → `LIT_TEMP`

Temperatura en grados Celsius.

**ER:** `D+ (\. D+)? C` · **Estados:** q0, q1, q2, q3, q4 + `qE` · **F** = {q4} · **F'** (negado) = {q0, q1, q2, q3, qE}

| Original | Negado |
|---|---|
| ![LIT_TEMP](img/lexema/lit-temp.svg) | ![¬LIT_TEMP](img/lexema/lit-temp-neg.svg) |

**Cómo funciona:**

- `q0`: espera un dígito.
- `q1`: parte entera (`30`). Puede venir `C` o un punto.
- `q2`: leyó el punto (`25.`). Necesita un decimal.
- `q3`: parte decimal (`25.5`). Puede venir `C`.
- `q4`: leyó la unidad `C` → **acepta** (`30C`, `25.5C`).

Hay **dos caminos** a `q4`: sin decimales (`q1 → q4`) y con decimales (`q3 → q4`). Eso es el `?` de la ER.

**Negado:** Acepta `q0`, `q1`, `q2`, `q3` y `qE`.

- **`q2` es error `LEX-005`:** `25.C` (punto sin decimales).
- `q1` (`30`) y `q3` (`25.5`) no son error: los aceptan `LIT_ENTERO` y `LIT_REAL`.
- `30c` va a `qE`. En el AFD unido es **LEX-008** palabra mal formada: la `c` queda pegada al número (desde el 2026-12-11; antes salía `30` + `ID c`).

| Estado | `D` | `.` | `C` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|
| → q0 | q1 |  |  | qE | No | Sí |
| q1 | q1 | q2 | q4 | qE | No | Sí |
| q2 | q3 |  |  | qE | No | Sí → **LEX-005** |
| q3 | q3 |  | q4 | qE | No | Sí |
| q4 |  |  |  | qE | **Sí** (`LIT_TEMP`) | No |
| qE |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `30C` | q0 –3→ q1 –0→ q1 –C→ q4 | ✅ acepta | rechaza |
| `25.5C` | q0 –2→ q1 –5→ q1 –.→ q2 –5→ q3 –C→ q4 | ✅ acepta | rechaza |
| `30` | q0 –3→ q1 –0→ q1 | ❌ rechaza | acepta |
| `30c` | q0 –3→ q1 –0→ q1 –c→ qE | ❌ rechaza | acepta |
| `25.C` | q0 –2→ q1 –5→ q1 –.→ q2 –C→ qE | ❌ rechaza | acepta → **LEX-005** |
| `C30` | q0 –C→ qE –3→ qE –0→ qE | ❌ rechaza | acepta |

<a id="lit-humedad"></a>

### `LIT_HUMEDAD` → `LIT_HUMEDAD`

Porcentaje de humedad.

**ER:** `D+ (\. D+)? %` · **Estados:** q0, q1, q2, q3, q4 + `qE` · **F** = {q4} · **F'** (negado) = {q0, q1, q2, q3, qE}

| Original | Negado |
|---|---|
| ![LIT_HUMEDAD](img/lexema/lit-humedad.svg) | ![¬LIT_HUMEDAD](img/lexema/lit-humedad-neg.svg) |

**Cómo funciona:**

Igual que `LIT_TEMP`, pero la unidad es `%`:

- `q1`: parte entera (`40`).
- `q2`: punto (`80.`).
- `q3`: decimales (`80.5`).
- `q4`: leyó `%` → **acepta** (`40%`, `80.5%`).

**Negado:** Acepta `q0`, `q1`, `q2`, `q3` y `qE`.

- **`q2` es error `LEX-005`:** `80.%`.
- `40 %` con espacio: el autómata se detiene en `q1` (`40` es `LIT_ENTERO`) y el `%` suelto es `LEX-001`.

| Estado | `D` | `.` | `%` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|
| → q0 | q1 |  |  | qE | No | Sí |
| q1 | q1 | q2 | q4 | qE | No | Sí |
| q2 | q3 |  |  | qE | No | Sí → **LEX-005** |
| q3 | q3 |  | q4 | qE | No | Sí |
| q4 |  |  |  | qE | **Sí** (`LIT_HUMEDAD`) | No |
| qE |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `40%` | q0 –4→ q1 –0→ q1 –%→ q4 | ✅ acepta | rechaza |
| `80.5%` | q0 –8→ q1 –0→ q1 –.→ q2 –5→ q3 –%→ q4 | ✅ acepta | rechaza |
| `40` | q0 –4→ q1 –0→ q1 | ❌ rechaza | acepta |
| `80.%` | q0 –8→ q1 –0→ q1 –.→ q2 –%→ qE | ❌ rechaza | acepta → **LEX-005** |
| `%40` | q0 –%→ qE –4→ qE –0→ qE | ❌ rechaza | acepta |

<a id="lit-tiempo"></a>

### `LIT_TIEMPO` → `LIT_TIEMPO`

Duración: milisegundos, segundos, minutos u horas.

**ER:** `D+ (ms | s | min | h)` · **Estados:** q0, q1, q2, q3, q4 + `qE` · **F** = {q2} · **F'** (negado) = {q0, q1, q3, q4, qE}

| Original | Negado |
|---|---|
| ![LIT_TIEMPO](img/lexema/lit-tiempo.svg) | ![¬LIT_TIEMPO](img/lexema/lit-tiempo-neg.svg) |

**Cómo funciona:**

- `q0`: espera un dígito.
- `q1`: número (`10`). Ahora necesita la unidad.
- `q3`: leyó `m`. Puede ser `ms` o `min`: todavía no se sabe.
- `q4`: leyó `mi`. Solo falta la `n`.
- `q2`: unidad completa → **acepta** (`5s`, `2h`, `500ms`, `10min`).

`ms` y `min` **comparten la `m`**; por eso hay un solo estado `q3` para los dos.

**Negado:** Acepta `q0`, `q1`, `q3`, `q4` y `qE`.

**Error en el AFD unido:** en `q3` (`10m`) y `q4` (`10mi`) la unidad quedó a medias y la letra está pegada al número → **LEX-008** palabra mal formada. Lo mismo con `1.5h`. (Antes del 2026-12-11 retrocedía: `10m` → `10` + `ID m`, diapositiva 12.)

| Estado | `D` | `s` `h` | `m` | `s` | `i` | `n` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  |  |  | qE | No | Sí |
| q1 | q1 | q2 | q3 |  |  |  | qE | No | Sí |
| q2 |  |  |  |  |  |  | qE | **Sí** (`LIT_TIEMPO`) | No |
| q3 |  |  |  | q2 | q4 |  | qE | No | Sí |
| q4 |  |  |  |  |  | q2 | qE | No | Sí |
| qE |  |  |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `10min` | q0 –1→ q1 –0→ q1 –m→ q3 –i→ q4 –n→ q2 | ✅ acepta | rechaza |
| `500ms` | q0 –5→ q1 –0→ q1 –0→ q1 –m→ q3 –s→ q2 | ✅ acepta | rechaza |
| `5s` | q0 –5→ q1 –s→ q2 | ✅ acepta | rechaza |
| `2h` | q0 –2→ q1 –h→ q2 | ✅ acepta | rechaza |
| `10m` | q0 –1→ q1 –0→ q1 –m→ q3 | ❌ rechaza | acepta |
| `10mi` | q0 –1→ q1 –0→ q1 –m→ q3 –i→ q4 | ❌ rechaza | acepta |
| `1.5h` | q0 –1→ q1 –.→ qE –5→ qE –h→ qE | ❌ rechaza | acepta |

<a id="lit-luz"></a>

### `LIT_LUZ` → `LIT_LUZ`

Intensidad luminosa en lux (sensor light).

**ER:** `D+ (\. D+)? lx` · **Estados:** q0, q1, q2, q3, q4, q5 + `qE` · **F** = {q5} · **F'** (negado) = {q0, q1, q2, q3, q4, qE}

| Original | Negado |
|---|---|
| ![LIT_LUZ](img/lexema/lit-luz.svg) | ![¬LIT_LUZ](img/lexema/lit-luz-neg.svg) |

**Cómo funciona:**

Igual que `LIT_TEMP`, pero la unidad tiene **dos letras**:

- `q1`: parte entera (`500`).
- `q2`: punto (`500.`).
- `q3`: decimales (`500.5`).
- `q4`: leyó la `l`. Falta la `x`.
- `q5`: leyó `lx` → **acepta** (`500lx`, `250.5lx`).

**Negado:** Acepta `q0`, `q1`, `q2`, `q3`, `q4` y `qE`.

- **`q2` es error `LEX-005`:** `500.lx`.
- `q4` (`500l`): en el AFD unido es **LEX-008** palabra mal formada (antes del 2026-12-11 retrocedía a `500` + `ID l`).

| Estado | `D` | `.` | `l` | `x` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  | qE | No | Sí |
| q1 | q1 | q2 | q4 |  | qE | No | Sí |
| q2 | q3 |  |  |  | qE | No | Sí → **LEX-005** |
| q3 | q3 |  | q4 |  | qE | No | Sí |
| q4 |  |  |  | q5 | qE | No | Sí |
| q5 |  |  |  |  | qE | **Sí** (`LIT_LUZ`) | No |
| qE |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `500lx` | q0 –5→ q1 –0→ q1 –0→ q1 –l→ q4 –x→ q5 | ✅ acepta | rechaza |
| `250.5lx` | q0 –2→ q1 –5→ q1 –0→ q1 –.→ q2 –5→ q3 –l→ q4 –x→ q5 | ✅ acepta | rechaza |
| `500` | q0 –5→ q1 –0→ q1 –0→ q1 | ❌ rechaza | acepta |
| `500l` | q0 –5→ q1 –0→ q1 –0→ q1 –l→ q4 | ❌ rechaza | acepta |
| `500.lx` | q0 –5→ q1 –0→ q1 –0→ q1 –.→ q2 –l→ qE –x→ qE | ❌ rechaza | acepta → **LEX-005** |
| `500LX` | q0 –5→ q1 –0→ q1 –0→ q1 –L→ qE –X→ qE | ❌ rechaza | acepta |

<a id="lit-co2"></a>

### `LIT_CO2` → `LIT_CO2`

Concentración de CO2 en partes por millón (sensor co2). Solo enteros.

**ER:** `D+ ppm` · **Estados:** q0, q1, q2, q3, q4 + `qE` · **F** = {q4} · **F'** (negado) = {q0, q1, q2, q3, qE}

| Original | Negado |
|---|---|
| ![LIT_CO2](img/lexema/lit-co2.svg) | ![¬LIT_CO2](img/lexema/lit-co2-neg.svg) |

**Cómo funciona:**

- `q0`: espera un dígito.
- `q1`: número (`800`).
- `q2`: leyó `p`.
- `q3`: leyó `pp`.
- `q4`: leyó `ppm` → **acepta** (`800ppm`).

Solo enteros: las concentraciones de CO₂ no se expresan con decimales.

**Negado:** Acepta `q0`, `q1`, `q2`, `q3` y `qE`.

**Error en el AFD unido:** en `q2` (`800p`) y `q3` (`800pp`), y en `800.5ppm`, las letras quedan pegadas al número → **LEX-008** palabra mal formada (antes del 2026-12-11 retrocedía a `800` + `ID`).

| Estado | `D` | `p` | `m` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|
| → q0 | q1 |  |  | qE | No | Sí |
| q1 | q1 | q2 |  | qE | No | Sí |
| q2 |  | q3 |  | qE | No | Sí |
| q3 |  |  | q4 | qE | No | Sí |
| q4 |  |  |  | qE | **Sí** (`LIT_CO2`) | No |
| qE |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `800ppm` | q0 –8→ q1 –0→ q1 –0→ q1 –p→ q2 –p→ q3 –m→ q4 | ✅ acepta | rechaza |
| `400ppm` | q0 –4→ q1 –0→ q1 –0→ q1 –p→ q2 –p→ q3 –m→ q4 | ✅ acepta | rechaza |
| `800p` | q0 –8→ q1 –0→ q1 –0→ q1 –p→ q2 | ❌ rechaza | acepta |
| `800pp` | q0 –8→ q1 –0→ q1 –0→ q1 –p→ q2 –p→ q3 | ❌ rechaza | acepta |
| `800.5ppm` | q0 –8→ q1 –0→ q1 –0→ q1 –.→ qE –5→ qE –p→ qE –p→ qE –m→ qE | ❌ rechaza | acepta |
| `800PPM` | q0 –8→ q1 –0→ q1 –0→ q1 –P→ qE –P→ qE –M→ qE | ❌ rechaza | acepta |

<a id="lit-ubicacion"></a>

### `LIT_UBICACION` → `LIT_UBICACION`

Posición física del dispositivo (columna en letras + fila en número).

**ER:** `@ M+ D+` · **Estados:** q0, q1, q2, q3 + `qE` · **F** = {q3} · **F'** (negado) = {q0, q1, q2, qE}

| Original | Negado |
|---|---|
| ![LIT_UBICACION](img/lexema/lit-ubicacion.svg) | ![¬LIT_UBICACION](img/lexema/lit-ubicacion-neg.svg) |

**Cómo funciona:**

- `q0`: espera `@`.
- `q1`: leyó `@`. Necesita al menos una **mayúscula**.
- `q2`: leyó letras (`@A`, `@AA`). Necesita al menos un **dígito**.
- `q3`: leyó dígitos → **acepta** (`@A1`, `@AA10`). Sigue con más dígitos.

**Negado:** Acepta `q0`, `q1`, `q2` y `qE`.

- **`q1` y `q2` son error `LEX-004` (ubicación mal formada):** `@`, `@A`, `@1`, `@a1`.
- A diferencia de los números, aquí **no hay otro token** que acepte `@` o `@A`, así que el lexer no puede retroceder.

| Estado | `@` | `M` | `D` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|
| → q0 | q1 |  |  | qE | No | Sí |
| q1 |  | q2 |  | qE | No | Sí → **LEX-004** |
| q2 |  | q2 | q3 | qE | No | Sí → **LEX-004** |
| q3 |  |  | q3 | qE | **Sí** (`LIT_UBICACION`) | No |
| qE |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `@A1` | q0 –@→ q1 –A→ q2 –1→ q3 | ✅ acepta | rechaza |
| `@AA10` | q0 –@→ q1 –A→ q2 –A→ q2 –1→ q3 –0→ q3 | ✅ acepta | rechaza |
| `@` | q0 –@→ q1 | ❌ rechaza | acepta → **LEX-004** |
| `@A` | q0 –@→ q1 –A→ q2 | ❌ rechaza | acepta → **LEX-004** |
| `@1` | q0 –@→ q1 –1→ qE | ❌ rechaza | acepta → **LEX-004** |
| `@a1` | q0 –@→ q1 –a→ qE –1→ qE | ❌ rechaza | acepta → **LEX-004** |

<a id="lit-texto"></a>

### `LIT_TEXTO` → `LIT_TEXTO`

Cadena de texto entre comillas (para alert y log). Escapes válidos: \" \\ \n \t.

**ER:** `" ( [^"\\\n] | \\ ["\\nt] )* "` · **Estados:** q0, q1, q2, q3 + `qE` · **F** = {q3} · **F'** (negado) = {q0, q1, q2, qE}

| Original | Negado |
|---|---|
| ![LIT_TEXTO](img/lexema/lit-texto.svg) | ![¬LIT_TEXTO](img/lexema/lit-texto-neg.svg) |

**Cómo funciona:**

- `q0`: espera la comilla de apertura `"`.
- `q1`: **dentro** del texto. Se queda en `q1` con cualquier carácter menos `"`, `\` y salto de línea.
- `q2`: leyó `\` (inicio de una **secuencia de escape**). Solo valen `\"` (comilla), `\\` (diagonal), `\n` (salto de línea) y `\t` (tabulador); con cualquiera de ellos regresa a `q1`. Así `\"` **no cierra** el texto.
- `q3`: leyó la comilla de cierre → **acepta**.

**Negado:** Acepta `q0`, `q1`, `q2` y `qE`.

- **`q1` es error `LEX-002` (cadena sin cierre)** si llega el salto de línea o el fin del archivo: `"Alerta`.
- **`q2` es error `LEX-006` (escape inválido)** si después de `\` viene otro carácter: `"a\x"`. Si lo que llega es el fin de línea, es `LEX-002`.

| Estado | `"` | otro | `\` | `"` `\` `n` `t` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  | qE | No | Sí |
| q1 | q3 | q1 | q2 |  | qE | No | Sí → **LEX-002 (\n o fin)** |
| q2 |  |  |  | q1 | qE | No | Sí → **LEX-006 · LEX-002 (\n o fin)** |
| q3 |  |  |  |  | qE | **Sí** (`LIT_TEXTO`) | No |
| qE |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `"Alerta"` | q0 –"→ q1 –A→ q1 –l→ q1 –e→ q1 –r→ q1 –t→ q1 –a→ q1 –"→ q3 | ✅ acepta | rechaza |
| `"dijo␣\"hola\""` | q0 –"→ q1 –d→ q1 –i→ q1 … –\→ q2 –"→ q1 –"→ q3 | ✅ acepta | rechaza |
| `"linea\n"` | q0 –"→ q1 –l→ q1 –i→ q1 … –\→ q2 –n→ q1 –"→ q3 | ✅ acepta | rechaza |
| `"Alerta` | q0 –"→ q1 –A→ q1 –l→ q1 –e→ q1 –r→ q1 –t→ q1 –a→ q1 | ❌ rechaza | acepta → **LEX-002** |
| `"a\x"` | q0 –"→ q1 –a→ q1 –\→ q2 –x→ qE –"→ qE | ❌ rechaza | acepta → **LEX-006** |


---

## Operadores

<a id="op-3c"></a>

### `<` → `OP_REL`

Menor que.

**ER:** `<` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![<](img/lexema/op-3c.svg) | ![¬<](img/lexema/op-3c-neg.svg) |

**Cómo funciona:**

Lee la secuencia **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: leyó `<` completa → **acepta** y devuelve `OP_REL`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `<` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**En el lexer:** Si después viene `=`, el lexer prefiere `<=` (coincidencia más larga).

**Negado:** Acepta todo lo que **no** es `<`. Solo rechaza `<`. **No produce error.**

| Estado | `<` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 |  | qE | **Sí** (`OP_REL`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `<` | q0 –<→ q1 | ✅ acepta | rechaza |
| `<<` | q0 –<→ q1 –<→ qE | ❌ rechaza | acepta |
| `␣<` | q0 –␣→ qE –<→ qE | ❌ rechaza | acepta |

<a id="op-3e"></a>

### `>` → `OP_REL`

Mayor que.

**ER:** `>` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![>](img/lexema/op-3e.svg) | ![¬>](img/lexema/op-3e-neg.svg) |

**Cómo funciona:**

Lee la secuencia **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: leyó `>` completa → **acepta** y devuelve `OP_REL`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `>` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**En el lexer:** Si después viene `=`, el lexer prefiere `>=`.

**Negado:** Acepta todo lo que **no** es `>`. Solo rechaza `>`. **No produce error.**

| Estado | `>` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 |  | qE | **Sí** (`OP_REL`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `>` | q0 –>→ q1 | ✅ acepta | rechaza |
| `>>` | q0 –>→ q1 –>→ qE | ❌ rechaza | acepta |
| `␣>` | q0 –␣→ qE –>→ qE | ❌ rechaza | acepta |

<a id="op-3c3d"></a>

### `<=` → `OP_REL`

Menor o igual.

**ER:** `<=` · **Estados:** q0, q1, q2 + `qE` · **F** = {q2} · **F'** (negado) = {q0, q1, qE}

| Original | Negado |
|---|---|
| ![<=](img/lexema/op-3c3d.svg) | ![¬<=](img/lexema/op-3c3d-neg.svg) |

**Cómo funciona:**

Lee la secuencia **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `<`.
- `q2`: leyó `<=` completa → **acepta** y devuelve `OP_REL`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `<=` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta `q0`, `q1` y `qE`. `q1` (`<` solo) **no es error**: lo acepta el autómata de `<`.

| Estado | `<` | `=` | resto | Acepta | Negado |
|---|---|---|---|---|---|
| → q0 | q1 |  | qE | No | Sí |
| q1 |  | q2 | qE | No | Sí |
| q2 |  |  | qE | **Sí** (`OP_REL`) | No |
| qE |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `<=` | q0 –<→ q1 –=→ q2 | ✅ acepta | rechaza |
| `<==` | q0 –<→ q1 –=→ q2 –=→ qE | ❌ rechaza | acepta |
| `␣<=` | q0 –␣→ qE –<→ qE –=→ qE | ❌ rechaza | acepta |
| `<` | q0 –<→ q1 | ❌ rechaza | acepta |

<a id="op-3e3d"></a>

### `>=` → `OP_REL`

Mayor o igual.

**ER:** `>=` · **Estados:** q0, q1, q2 + `qE` · **F** = {q2} · **F'** (negado) = {q0, q1, qE}

| Original | Negado |
|---|---|
| ![>=](img/lexema/op-3e3d.svg) | ![¬>=](img/lexema/op-3e3d-neg.svg) |

**Cómo funciona:**

Lee la secuencia **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `>`.
- `q2`: leyó `>=` completa → **acepta** y devuelve `OP_REL`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `>=` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta `q0`, `q1` y `qE`. `q1` (`>` solo) **no es error**: lo acepta el autómata de `>`.

| Estado | `>` | `=` | resto | Acepta | Negado |
|---|---|---|---|---|---|
| → q0 | q1 |  | qE | No | Sí |
| q1 |  | q2 | qE | No | Sí |
| q2 |  |  | qE | **Sí** (`OP_REL`) | No |
| qE |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `>=` | q0 –>→ q1 –=→ q2 | ✅ acepta | rechaza |
| `>==` | q0 –>→ q1 –=→ q2 –=→ qE | ❌ rechaza | acepta |
| `␣>=` | q0 –␣→ qE –>→ qE –=→ qE | ❌ rechaza | acepta |
| `>` | q0 –>→ q1 | ❌ rechaza | acepta |

<a id="op-3d3d"></a>

### `==` → `OP_REL`

Igual a.

**ER:** `==` · **Estados:** q0, q1, q2 + `qE` · **F** = {q2} · **F'** (negado) = {q0, q1, qE}

| Original | Negado |
|---|---|
| ![==](img/lexema/op-3d3d.svg) | ![¬==](img/lexema/op-3d3d-neg.svg) |

**Cómo funciona:**

Lee la secuencia **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `=`.
- `q2`: leyó `==` completa → **acepta** y devuelve `OP_REL`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `==` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta `q0`, `q1` y `qE`. `q1` (`=` solo) **no es error**: lo acepta el autómata de `=`.

| Estado | `=` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 | q2 | qE | No | Sí |
| q2 |  | qE | **Sí** (`OP_REL`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `==` | q0 –=→ q1 –=→ q2 | ✅ acepta | rechaza |
| `===` | q0 –=→ q1 –=→ q2 –=→ qE | ❌ rechaza | acepta |
| `␣==` | q0 –␣→ qE –=→ qE –=→ qE | ❌ rechaza | acepta |
| `=` | q0 –=→ q1 | ❌ rechaza | acepta |

<a id="op-213d"></a>

### `!=` → `OP_REL`

Distinto de.

**ER:** `!=` · **Estados:** q0, q1, q2 + `qE` · **F** = {q2} · **F'** (negado) = {q0, q1, qE}

| Original | Negado |
|---|---|
| ![!=](img/lexema/op-213d.svg) | ![¬!=](img/lexema/op-213d-neg.svg) |

**Cómo funciona:**

Lee la secuencia **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `!`.
- `q2`: leyó `!=` completa → **acepta** y devuelve `OP_REL`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `!=` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta `q0`, `q1` y `qE`. **`q1` es error `LEX-003` (operador incompleto):** `!` sin `=`. En BDL ningún token es solo `!`, así que no se puede retroceder.

| Estado | `!` | `=` | resto | Acepta | Negado |
|---|---|---|---|---|---|
| → q0 | q1 |  | qE | No | Sí |
| q1 |  | q2 | qE | No | Sí → **LEX-003** |
| q2 |  |  | qE | **Sí** (`OP_REL`) | No |
| qE |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `!=` | q0 –!→ q1 –=→ q2 | ✅ acepta | rechaza |
| `!==` | q0 –!→ q1 –=→ q2 –=→ qE | ❌ rechaza | acepta |
| `␣!=` | q0 –␣→ qE –!→ qE –=→ qE | ❌ rechaza | acepta |
| `!` | q0 –!→ q1 | ❌ rechaza | acepta → **LEX-003** |

<a id="op-3d"></a>

### `=` → `OP_ASIG`

Asignación.

**ER:** `=` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![=](img/lexema/op-3d.svg) | ![¬=](img/lexema/op-3d-neg.svg) |

**Cómo funciona:**

Lee la secuencia **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: leyó `=` completa → **acepta** y devuelve `OP_ASIG`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `=` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**En el lexer:** Si después viene otro `=`, el lexer prefiere `==`.

**Negado:** Acepta todo lo que **no** es `=`. Solo rechaza `=`. **No produce error.**

| Estado | `=` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 |  | qE | **Sí** (`OP_ASIG`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `=` | q0 –=→ q1 | ✅ acepta | rechaza |
| `==` | q0 –=→ q1 –=→ qE | ❌ rechaza | acepta |
| `␣=` | q0 –␣→ qE –=→ qE | ❌ rechaza | acepta |

<a id="op-2d3e"></a>

### `->` → `OP_DIR`

Asocia una duración: `activate x -> 5min`.

**ER:** `->` · **Estados:** q0, q1, q2 + `qE` · **F** = {q2} · **F'** (negado) = {q0, q1, qE}

| Original | Negado |
|---|---|
| ![->](img/lexema/op-2d3e.svg) | ![¬->](img/lexema/op-2d3e-neg.svg) |

**Cómo funciona:**

Lee la secuencia **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: ya leyó `-`.
- `q2`: leyó `->` completa → **acepta** y devuelve `OP_DIR`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `->` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta `q0`, `q1` y `qE`. `q1` (`-` solo) **no es error**: lo acepta el autómata de `-`.

| Estado | `-` | `>` | resto | Acepta | Negado |
|---|---|---|---|---|---|
| → q0 | q1 |  | qE | No | Sí |
| q1 |  | q2 | qE | No | Sí |
| q2 |  |  | qE | **Sí** (`OP_DIR`) | No |
| qE |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `->` | q0 –-→ q1 –>→ q2 | ✅ acepta | rechaza |
| `->>` | q0 –-→ q1 –>→ q2 –>→ qE | ❌ rechaza | acepta |
| `␣->` | q0 –␣→ qE –-→ qE –>→ qE | ❌ rechaza | acepta |
| `-` | q0 –-→ q1 | ❌ rechaza | acepta |

<a id="op-2b"></a>

### `+` → `OP_ARIT`

Suma.

**ER:** `\+` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![+](img/lexema/op-2b.svg) | ![¬+](img/lexema/op-2b-neg.svg) |

**Cómo funciona:**

Lee la secuencia **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: leyó `+` completa → **acepta** y devuelve `OP_ARIT`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `+` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta todo lo que **no** es `+`. Solo rechaza `+`. **No produce error.**

| Estado | `+` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 |  | qE | **Sí** (`OP_ARIT`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `+` | q0 –+→ q1 | ✅ acepta | rechaza |
| `++` | q0 –+→ q1 –+→ qE | ❌ rechaza | acepta |
| `␣+` | q0 –␣→ qE –+→ qE | ❌ rechaza | acepta |

<a id="op-2d"></a>

### `-` → `OP_ARIT`

Resta (y signo negativo).

**ER:** `-` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![-](img/lexema/op-2d.svg) | ![¬-](img/lexema/op-2d-neg.svg) |

**Cómo funciona:**

Lee la secuencia **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: leyó `-` completa → **acepta** y devuelve `OP_ARIT`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `-` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**En el lexer:** Si después viene `>`, el lexer prefiere `->`. En `-5C` el léxico entrega `-` y `5C` por separado; el **sintáctico** decide si es signo (`temp < -5C`) o resta (`temp - 5C`).

**Negado:** Acepta todo lo que **no** es `-`. Solo rechaza `-`. **No produce error.**

| Estado | `-` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 |  | qE | **Sí** (`OP_ARIT`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `-` | q0 –-→ q1 | ✅ acepta | rechaza |
| `--` | q0 –-→ q1 –-→ qE | ❌ rechaza | acepta |
| `␣-` | q0 –␣→ qE –-→ qE | ❌ rechaza | acepta |

<a id="op-2a"></a>

### `*` → `OP_ARIT`

Multiplicación.

**ER:** `\*` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![*](img/lexema/op-2a.svg) | ![¬*](img/lexema/op-2a-neg.svg) |

**Cómo funciona:**

Lee la secuencia **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: leyó `*` completa → **acepta** y devuelve `OP_ARIT`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `*` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**Negado:** Acepta todo lo que **no** es `*`. Solo rechaza `*`. **No produce error.**

| Estado | `*` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 |  | qE | **Sí** (`OP_ARIT`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `*` | q0 –*→ q1 | ✅ acepta | rechaza |
| `**` | q0 –*→ q1 –*→ qE | ❌ rechaza | acepta |
| `␣*` | q0 –␣→ qE –*→ qE | ❌ rechaza | acepta |

<a id="op-2f"></a>

### `/` → `OP_ARIT`

División.

**ER:** `/` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![/](img/lexema/op-2f.svg) | ![¬/](img/lexema/op-2f-neg.svg) |

**Cómo funciona:**

Lee la secuencia **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:

- `q0`: todavía no lee nada.
- `q1`: leyó `/` completa → **acepta** y devuelve `OP_ARIT`.

Si en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `/` y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí).

**En el lexer:** Si después viene otra `/` es comentario de línea; si viene `*`, comentario de bloque.

**Negado:** Acepta todo lo que **no** es `/`. Solo rechaza `/`. **No produce error.**

| Estado | `/` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 |  | qE | **Sí** (`OP_ARIT`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `/` | q0 –/→ q1 | ✅ acepta | rechaza |
| `//` | q0 –/→ q1 –/→ qE | ❌ rechaza | acepta |
| `␣/` | q0 –␣→ qE –/→ qE | ❌ rechaza | acepta |


---

## Delimitadores

<a id="del-7b"></a>

### `{` → `LLAVE_A`

Abre un bloque.

**ER:** `\{` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![{](img/lexema/del-7b.svg) | ![¬{](img/lexema/del-7b-neg.svg) |

**Cómo funciona:**

- `q0`: espera `{`.
- `q1`: lo leyó → **acepta** y devuelve `LLAVE_A`.

Un solo carácter: nunca se queda a medias.

**Negado:** Acepta la cadena vacía y todo lo que no es exactamente `{`. **No produce error.**

| Estado | `{` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 |  | qE | **Sí** (`LLAVE_A`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `{` | q0 –{→ q1 | ✅ acepta | rechaza |
| `{{` | q0 –{→ q1 –{→ qE | ❌ rechaza | acepta |
| `x` | q0 –x→ qE | ❌ rechaza | acepta |

<a id="del-7d"></a>

### `}` → `LLAVE_C`

Cierra un bloque.

**ER:** `\}` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![}](img/lexema/del-7d.svg) | ![¬}](img/lexema/del-7d-neg.svg) |

**Cómo funciona:**

- `q0`: espera `}`.
- `q1`: lo leyó → **acepta** y devuelve `LLAVE_C`.

Un solo carácter: nunca se queda a medias.

**Negado:** Acepta la cadena vacía y todo lo que no es exactamente `}`. **No produce error.**

| Estado | `}` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 |  | qE | **Sí** (`LLAVE_C`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `}` | q0 –}→ q1 | ✅ acepta | rechaza |
| `}}` | q0 –}→ q1 –}→ qE | ❌ rechaza | acepta |
| `x` | q0 –x→ qE | ❌ rechaza | acepta |

<a id="del-28"></a>

### `(` → `PAREN_A`

Abre una condición.

**ER:** `\(` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![(](img/lexema/del-28.svg) | ![¬(](img/lexema/del-28-neg.svg) |

**Cómo funciona:**

- `q0`: espera `(`.
- `q1`: lo leyó → **acepta** y devuelve `PAREN_A`.

Un solo carácter: nunca se queda a medias.

**Negado:** Acepta la cadena vacía y todo lo que no es exactamente `(`. **No produce error.**

| Estado | `(` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 |  | qE | **Sí** (`PAREN_A`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `(` | q0 –(→ q1 | ✅ acepta | rechaza |
| `((` | q0 –(→ q1 –(→ qE | ❌ rechaza | acepta |
| `x` | q0 –x→ qE | ❌ rechaza | acepta |

<a id="del-29"></a>

### `)` → `PAREN_C`

Cierra una condición.

**ER:** `\)` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![)](img/lexema/del-29.svg) | ![¬)](img/lexema/del-29-neg.svg) |

**Cómo funciona:**

- `q0`: espera `)`.
- `q1`: lo leyó → **acepta** y devuelve `PAREN_C`.

Un solo carácter: nunca se queda a medias.

**Negado:** Acepta la cadena vacía y todo lo que no es exactamente `)`. **No produce error.**

| Estado | `)` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 |  | qE | **Sí** (`PAREN_C`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `)` | q0 –)→ q1 | ✅ acepta | rechaza |
| `))` | q0 –)→ q1 –)→ qE | ❌ rechaza | acepta |
| `x` | q0 –x→ qE | ❌ rechaza | acepta |

<a id="del-3b"></a>

### `;` → `PUNTO_COMA`

Termina una instrucción.

**ER:** `;` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![;](img/lexema/del-3b.svg) | ![¬;](img/lexema/del-3b-neg.svg) |

**Cómo funciona:**

- `q0`: espera `;`.
- `q1`: lo leyó → **acepta** y devuelve `PUNTO_COMA`.

Un solo carácter: nunca se queda a medias.

**Negado:** Acepta la cadena vacía y todo lo que no es exactamente `;`. **No produce error.**

| Estado | `;` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 |  | qE | **Sí** (`PUNTO_COMA`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `;` | q0 –;→ q1 | ✅ acepta | rechaza |
| `;;` | q0 –;→ q1 –;→ qE | ❌ rechaza | acepta |
| `x` | q0 –x→ qE | ❌ rechaza | acepta |

<a id="del-2c"></a>

### `,` → `COMA`

Separa elementos.

**ER:** `,` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![,](img/lexema/del-2c.svg) | ![¬,](img/lexema/del-2c-neg.svg) |

**Cómo funciona:**

- `q0`: espera `,`.
- `q1`: lo leyó → **acepta** y devuelve `COMA`.

Un solo carácter: nunca se queda a medias.

**Negado:** Acepta la cadena vacía y todo lo que no es exactamente `,`. **No produce error.**

| Estado | `,` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 |  | qE | **Sí** (`COMA`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `,` | q0 –,→ q1 | ✅ acepta | rechaza |
| `,,` | q0 –,→ q1 –,→ qE | ❌ rechaza | acepta |
| `x` | q0 –x→ qE | ❌ rechaza | acepta |


---

## Se descartan

<a id="comentario"></a>

### `COMENTARIO` → `(se descarta)`

Comentario de una línea: el lexer lo lee y lo ignora.

**ER:** `// [^\n]*` · **Estados:** q0, q1, q2 + `qE` · **F** = {q2} · **F'** (negado) = {q0, q1, qE}

| Original | Negado |
|---|---|
| ![COMENTARIO](img/lexema/comentario.svg) | ![¬COMENTARIO](img/lexema/comentario-neg.svg) |

**Cómo funciona:**

- `q0`: espera `/`.
- `q1`: leyó una `/`. Necesita la segunda.
- `q2`: leyó `//` → **acepta**. Se queda en `q2` con todo hasta el salto de línea (que **no** forma parte del comentario).

**Negado:** Acepta `q0`, `q1` y `qE`. `q1` (`/` sola) **no es error**: es `OP_ARIT /`. `#` no es comentario en BDL: en el autómata principal es `LEX-001`.

| Estado | `/` | otro | resto | Acepta | Negado |
|---|---|---|---|---|---|
| → q0 | q1 |  | qE | No | Sí |
| q1 | q2 |  | qE | No | Sí |
| q2 |  | q2 | qE | **Sí** (`(se descarta)`) | No |
| qE |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `//␣nota` | q0 –/→ q1 –/→ q2 –␣→ q2 –n→ q2 –o→ q2 –t→ q2 –a→ q2 | ✅ acepta | rechaza |
| `//` | q0 –/→ q1 –/→ q2 | ✅ acepta | rechaza |
| `/␣nota` | q0 –/→ q1 –␣→ qE –n→ qE –o→ qE –t→ qE –a→ qE | ❌ rechaza | acepta |
| `#␣nota` | q0 –#→ qE –␣→ qE –n→ qE –o→ qE –t→ qE –a→ qE | ❌ rechaza | acepta |
| `//␣a\nb` | q0 –/→ q1 –/→ q2 –␣→ q2 –a→ q2 –\n→ qE –b→ qE | ❌ rechaza | acepta |

<a id="comentario-bloque"></a>

### `COMENTARIO_BLOQUE` → `(se descarta)`

Comentario de bloque: puede ocupar varias líneas. No se anida.

**ER:** `/\* ( [^*] | \*+ [^*/] )* \*+ /` · **Estados:** q0, q1, q2, q3, q4 + `qE` · **F** = {q4} · **F'** (negado) = {q0, q1, q2, q3, qE}

| Original | Negado |
|---|---|
| ![COMENTARIO_BLOQUE](img/lexema/comentario-bloque.svg) | ![¬COMENTARIO_BLOQUE](img/lexema/comentario-bloque-neg.svg) |

**Cómo funciona:**

- `q0`: espera `/`.
- `q1`: leyó `/`. Necesita `*`.
- `q2`: **dentro** del comentario. Se queda aquí con cualquier carácter que no sea `*`, **incluido el salto de línea** (por eso puede ocupar varias líneas).
- `q3`: leyó `*`. Si viene `/` termina; si viene otro `*` sigue en `q3` (`**/`); con cualquier otro carácter regresa a `q2`.
- `q4`: leyó `*/` → **acepta** y el lexer lo descarta.

**No se anida:** en `/* a /* b */ c */` el comentario termina en el primer `*/`.

**Negado:** Acepta `q0`, `q1`, `q2`, `q3` y `qE`.

- **`q2` y `q3` son error `LEX-007` (comentario sin cierre)** si se acaba el archivo antes del `*/`.
- `q1` (`/` sola) no es error: es `OP_ARIT /`.

| Estado | `/` | `*` | `≠ *` | `≠ * /` | resto | Acepta | Negado |
|---|---|---|---|---|---|---|---|
| → q0 | q1 |  |  |  | qE | No | Sí |
| q1 |  | q2 |  |  | qE | No | Sí |
| q2 |  | q3 | q2 |  | — | No | Sí → **LEX-007 (fin de archivo)** |
| q3 | q4 | q3 |  | q2 | — | No | Sí → **LEX-007 (fin de archivo)** |
| q4 |  |  |  |  | qE | **Sí** (`(se descarta)`) | No |
| qE |  |  |  |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `/*␣nota␣*/` | q0 –/→ q1 –*→ q2 –␣→ q2 … –␣→ q2 –*→ q3 –/→ q4 | ✅ acepta | rechaza |
| `/*␣a\nb␣*/` | q0 –/→ q1 –*→ q2 –␣→ q2 … –␣→ q2 –*→ q3 –/→ q4 | ✅ acepta | rechaza |
| `/*␣a␣**␣b␣*/` | q0 –/→ q1 –*→ q2 –␣→ q2 … –␣→ q2 –*→ q3 –/→ q4 | ✅ acepta | rechaza |
| `/*␣sin␣cierre` | q0 –/→ q1 –*→ q2 –␣→ q2 … –r→ q2 –r→ q2 –e→ q2 | ❌ rechaza | acepta → **LEX-007** |
| `/*␣casi␣*` | q0 –/→ q1 –*→ q2 –␣→ q2 … –i→ q2 –␣→ q2 –*→ q3 | ❌ rechaza | acepta → **LEX-007** |

<a id="espacio"></a>

### `ESPACIO` → `(se descarta)`

Espacios, tabuladores y saltos de línea entre tokens.

**ER:** `[ \t\r\n]+` · **Estados:** q0, q1 + `qE` · **F** = {q1} · **F'** (negado) = {q0, qE}

| Original | Negado |
|---|---|
| ![ESPACIO](img/lexema/espacio.svg) | ![¬ESPACIO](img/lexema/espacio-neg.svg) |

**Cómo funciona:**

- `q0`: espera un espacio, tabulador o salto de línea.
- `q1`: **acepta** y se queda con más espacios. El lexer los descarta; cada `\n` suma una línea.

**Negado:** Acepta la cadena vacía y todo lo que tenga algo que no sea espacio. **No produce error.**

| Estado | espacio `\t` `\r` `\n` | resto | Acepta | Negado |
|---|---|---|---|---|
| → q0 | q1 | qE | No | Sí |
| q1 | q1 | qE | **Sí** (`(se descarta)`) | No |
| qE |  | qE | No | Sí |

| Entrada | Recorrido | Original | Negado |
|---|---|---|---|
| `␣␣␣` | q0 –␣→ q1 –␣→ q1 –␣→ q1 | ✅ acepta | rechaza |
| `\t\n` | q0 –\t→ q1 –\n→ q1 | ✅ acepta | rechaza |
| `a` | q0 –a→ qE | ❌ rechaza | acepta |
| `␣a` | q0 –␣→ q1 –a→ qE | ❌ rechaza | acepta |
