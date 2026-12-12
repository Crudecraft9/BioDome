# 05 · Autómatas finitos

El analizador léxico se implementa como un **AFD** que lee el fuente carácter por carácter. Cada clase de token tiene su sub‑autómata; todos parten del mismo estado inicial `q0` y se combinan en el AFD principal (sección final).

> **¿Buscas un autómata por cada palabra, literal u operador?** Están en [11 · Un autómata por cada lexema](11-automatas-por-lexema.md), cada uno con su negado y explicado paso a paso. Este documento muestra cómo se **unen** en un solo AFD (numeración global `q0`…`q156`), que es lo que hace el lexer.

**Plantilla por autómata:** ER → diagrama → tabla de transiciones → estados de aceptación → ejemplos aceptados/rechazados → dónde está en el código.

---

## 5.1 AFD de palabras (identificadores y palabras reservadas) — *implementado (provisional)*

> Es lo que hace hoy `Lexer.leerPalabra()`. El equipo puede ajustar el patrón de ID cuando escriba las ER.

**Clases de caracteres:** `L` = letra `[A-Za-z]` o `_` · `D` = dígito `[0-9]`

**ER (provisional):** `L (L | D)*`

**Diagrama:**

```mermaid
stateDiagram-v2
    direction LR
    [*] --> q0
    q0 --> q1: L
    q1 --> q1: L, D
    q1 --> [*]
```

Versión texto:

```
         L            L, D
q0 ───────────► (q1) ◄──────┐
                  └─────────┘
```

**Tabla de transiciones:**

| Estado | L | D | Otro |
|---|---|---|---|
| → q0 | q1 | — | — |
| *q1* | q1 | q1 | — (acepta) |

**Estados de aceptación:** `q1`.

**Acción al aceptar:** se busca el lexema en la tabla de palabras reservadas; si está → `PR_*`, si no → `ID` (y se registra en la tabla de símbolos).

| Entrada | Resultado |
|---|---|
| `dome` | ✅ `PR_DOME` |
| `humedadSuelo` | ✅ `ID` |
| `_tmp1` | ✅ `ID` |
| `co2` | ✅ `PR_CO2` |
| `1abc` | ❌ no empieza en este autómata (empieza con dígito) |

**Código:** `backend/src/main/java/bdl/lexer/Lexer.java` → `leerPalabra()` (usa `esLetra()` y `esDigito()`), y la tabla en `PalabrasReservadas.buscar()`. Explicación línea por línea: [17](17-preguntas-donde-esta-cada-cosa.md) §4.

---

## 5.1.1 AFD de palabras reservadas (árbol de prefijos) — *propuesta para la exposición*

Es el mismo lenguaje que 5.1 + tabla, pero dibujado como **un solo AFD**: las 23 palabras salen de `q0` y comparten el camino mientras empiezan igual (`light` / `lighting` / `log`, `sensor` / `soil`, …). Sirve para explicar en clase *por qué* `sensor` es reservada y `sensorAgua` no.

> **PDF con todos los diagramas:** [automatas-palabras-reservadas.pdf](automatas-palabras-reservadas.pdf)
> Los diagramas se generan con `python docs/img/generar_afd_reservadas.py` (necesita Graphviz).

**Definición:** M = (Q, Σ, δ, q0, F)

| Elemento | Valor |
|---|---|
| Q | `q0` (inicial), `q1` (ID, el de 5.1) y `q2 … q117` (116 estados del árbol) → **118 estados** |
| Σ | `L` = letra o `_`, `D` = dígito |
| F | los **23 estados** donde termina una palabra reservada, más `q1` (ID) |
| δ | las flechas del árbol (tabla en [img/afd-reservadas-tabla.md](img/afd-reservadas-tabla.md)) + la regla "otro" |

**Regla "otro" (completa el AFD):** desde cualquier estado del árbol, una `L` o `D` que **no** tenga flecha → `q1` (ID). Desde `q1` ya no se sale con `L` o `D`.

**Al llegar un delimitador** (espacio, `{`, `;`, `(`, …): si el estado actual tiene token `PR_*` → se devuelve ese token; si no → `ID`.

**Diagrama completo:**

![AFD palabras reservadas](img/afd-reservadas-completo.svg)

**Ejemplo con la regla "otro" (rama `l`):**

![AFD rama l con ID](img/afd-reservadas-ejemplo-light.svg)

Versión texto (cada letra es una transición):

```
q0
a ┬ c t ┬ u a t o r      → PR_ACTUATOR
  │     └ i v a t e      → PR_ACTIVATE
  ├ l e r t              → PR_ALERT
  └ n d                  → PR_AND
c   o 2                  → PR_CO2
d ┬ e a c t i v a t e    → PR_DEACTIVATE
  └ o m e                → PR_DOME
e ┬ l s e                → PR_ELSE
  └ v e r y              → PR_EVERY
f   a l s e              → PR_FALSE
h   u m i d i t y        → PR_HUMIDITY
i ┬ f                    → PR_IF
  └ r r i g a t i o n    → PR_IRRIGATION
l ┬ i g h t              → PR_LIGHT   (final, pero puede seguir)
  │         └ i n g      → PR_LIGHTING
  └ o g                  → PR_LOG
n   o t                  → PR_NOT
o   r                    → PR_OR
s ┬ e n s o r            → PR_SENSOR
  └ o i l                → PR_SOIL
t ┬ e m p e r a t u r e  → PR_TEMPERATURE
  └ r u e                → PR_TRUE
v   e n t i l a t i o n  → PR_VENTILATION
```

**Ejemplos (recorridos):**

| Entrada | Recorrido | Resultado |
|---|---|---|
| `light` | q0 → q69 → q70 → q71 → q72 → **q73** | ✅ `PR_LIGHT` |
| `lighting` | … → q73 → q74 → q75 → **q76** | ✅ `PR_LIGHTING` (coincidencia más larga) |
| `log` | q0 → q69 → q77 → **q78** | ✅ `PR_LOG` |
| `sensorAgua` | q0 → q84 … **q89** (`sensor`) –`A`→ q1 | ✅ `ID` |
| `Dome` | q0 –`D`→ q1 | ✅ `ID` (distingue mayúsculas) |
| `co` | q0 → q21 → q22 (no final) | ✅ `ID` |

**Relación con el código:** el lexer **no** necesita programar los 118 estados. `leerPalabra()` usa el AFD de 5.1 (2 estados) y luego `PalabrasReservadas.buscar()`; reconoce exactamente el mismo lenguaje que este árbol.

---

## 5.1.2 Autómatas negados (complemento, De Morgan) — *propuesta para la exposición*

> **PDF con los diagramas:** [automatas-negados-palabras-reservadas.pdf](automatas-negados-palabras-reservadas.pdf)

**Cómo se niega un AFD:** (1) se **completa**: toda transición faltante va a un sumidero; (2) se intercambian finales: **F' = Q − F**.

**De Morgan con las 23 palabras:**

```
L_PR  =  {dome} ∪ {sensor} ∪ … ∪ {false}
¬L_PR = ¬{dome} ∩ ¬{sensor} ∩ … ∩ ¬{false}
```

Negar cada palabra e intersecar los 23 autómatas (construcción producto) da el mismo árbol de 5.1.1 con los finales intercambiados.

| Ejemplo: {if} y su negación | |
|---|---|
| ![{if}](img/afd-neg-if-original.svg) | ![¬{if}](img/afd-neg-if.svg) |

**¬L_PR (árbol negado):** de los 119 estados (`q0`, `q1` sumidero, `q2…q117`, `q118` error) aceptan 96 y solo **rechazan los 23** que antes devolvían `PR_*`.

![¬L_PR](img/afd-neg-reservadas-completo.svg)

![¬L_PR rama l](img/afd-neg-reservadas-light.svg)

**¬L_palabra (aquí están los errores):** el AFD mínimo de `L (L | D)*` completado con `q118` (error). Al negarlo, F' = {`q0`, `q118`}.

| L_palabra | ¬L_palabra |
|---|---|
| ![palabra](img/afd-neg-palabra-original.svg) | ![¬palabra](img/afd-neg-palabra.svg) |

**De Morgan para ID:** `L_ID = L_palabra ∩ ¬L_PR`  ⇒  `¬L_ID = ¬L_palabra ∪ L_PR` (no es ID si no es palabra **o** si es reservada).

| Entrada | ¬L_PR | ¬L_palabra | Analizador léxico |
|---|---|---|---|
| `dome` | rechaza | rechaza | `PR_DOME` |
| `Dome`, `sensorAgua`, `co` | acepta | rechaza | `ID` (no es error) |
| `sensr`, `actvate` | acepta | rechaza | `ID` — **no es error léxico**; lo detecta el sintáctico |
| `$`, `#` | acepta | acepta (`q118`) | **Error léxico: carácter no reconocido** |
| `temp#` | acepta | acepta (`q118`) | `ID temp` + error en `#` |
| `1abc` | acepta | acepta (`q118`) | no es palabra; lo procesa el autómata de números y da **LEX-008** (q157) |

**Conclusión:** ¬L_PR no detecta errores (solo dice "es ID"). El error léxico sale de ¬L_palabra al llegar a `q118` por un símbolo que no pertenece a BDL. Una reservada mal escrita es un ID válido para el léxico; el error lo encuentra el sintáctico.

---

## 5.2 AFD de espacios en blanco — *implementado*

**ER:** `[ \t\r\n]+`

![AFD espacios](img/afd-espacios.svg)

| Estado | espacio, `\t`, `\r`, `\n` | Otro | Acepta |
|---|---|---|---|
| → q0 | q148 | — | No |
| *q148* | q148 | — | Sí (se descarta) |

Se descarta; `\n` incrementa la línea y reinicia la columna.

**Código:** `Lexer.saltarEspacios()`, `Lexer.avanzar()`.

---

> **Secciones 5.3 a 5.8:** especificadas a partir de la tabla de tokens de la presentación (diapositivas 8 y 9). **Programadas** el 2026-12-07: cada autómata es un método `leerXxx()` de `Lexer.java` (ver [13](13-como-probar.md) §6.1).
> PDF con todos los diagramas: [automatas-tokens.pdf](automatas-tokens.pdf). Se generan con `python docs/img/generar_afd_tokens.py`.
>
> **Etiquetas:** `D` = dígito · `M` = mayúscula `[A-Z]` · `otro` = cualquier carácter sin flecha propia en ese estado.

## 5.3 AFD de números y unidades

Un solo autómata porque los siete tokens empiezan con dígitos y comparten el prefijo `num`.

**ER:** `LIT_ENTERO = num` · `LIT_REAL = num frac` · `LIT_TEMP = num frac? C` · `LIT_HUMEDAD = num frac? %` · `LIT_TIEMPO = num (ms | s | min | h)` · `LIT_LUZ = num frac? lx` · `LIT_CO2 = num ppm`

![AFD números y unidades](img/afd-numeros.svg)

| Estado | `D` | `.` | `C` | `%` | `s` `h` | `m` | `i` | `n` | `l` | `x` | `p` | Acepta |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| → q0 | q119 | | | | | | | | | | | No |
| *q119* | q119 | q120 | q122 | q123 | q124 | q125 | | | q149 | | q151 | `LIT_ENTERO` |
| q120 | q121 | | | | | | | | | | | No |
| *q121* | q121 | | q122 | q123 | | | | | q149 | | | `LIT_REAL` |
| *q122* | | | | | | | | | | | | `LIT_TEMP` |
| *q123* | | | | | | | | | | | | `LIT_HUMEDAD` |
| *q124* | | | | | | | | | | | | `LIT_TIEMPO` |
| q125 | | | | | `s`→q124 | | q126 | | | | | No |
| q126 | | | | | | | | q124 | | | | No |
| q149 | | | | | | | | | | q150 | | No |
| *q150* | | | | | | | | | | | | `LIT_LUZ` |
| q151 | | | | | | | | | | | q152 | No |
| q152 | | | | | | q153 | | | | | | No |
| *q153* | | | | | | | | | | | | `LIT_CO2` |

`q120`, `q125`, `q126`, `q149`, `q151` y `q152` **no aceptan**:
- En `q120` (`25.` sin decimales) la diapositiva 13 pide reportar **error: literal real incompleto** (LEX-005).
- En `q125`, `q126`, `q149`, `q151` y `q152` la unidad quedó a medias (`10m`, `500l`, `800p`) y esa letra está **pegada** al número → **q157**.

#### Estado q157: palabra mal formada (LEX-008) — agregado el 2026-12-11

Un número **no puede llevar pegada** una letra, un dígito ni `_` después de terminar (con o sin unidad). Si pasa, toda la palabra está mal formada. La idea es la de MatrixCore, que valida la palabra completa (`1temp`) y la rechaza si no es un literal válido.

| Desde | Con | Va a |
|---|---|---|
| q119, q121 (número sin unidad) | una letra o `_` que **no** empieza unidad | q157 |
| q122, q123, q124, q150, q153 (número con unidad completa) | letra, dígito o `_` | q157 |
| q125, q126, q149, q151, q152 (unidad a medias) | cualquier carácter que no complete la unidad | q157 |
| q157 | letra, dígito o `_` | q157 (se sigue comiendo la palabra) |
| q157 | otro (espacio, `;`, `)`, fin…) | ❌ **LEX-008** palabra mal formada |

**Antes del 2026-12-11** estos casos se cortaban en número + `ID` (`10m` → `10` + `ID m`, diapositiva 12) y el error lo daba el sintáctico. Se cambió porque **un nombre no puede empezar con dígito**, y eso debe detectarse en el léxico.

En el código, `leerNumero()` llama a `leerNumeroYUnidad()` (q119…q153) y después revisa si viene algo pegado (q157).

| Entrada | Recorrido | Resultado |
|---|---|---|
| `25` | q0 → q119 → **q119** | `LIT_ENTERO` |
| `25.5` | → q119 → q120 → **q121** | `LIT_REAL` |
| `25.5C` | … → q121 → **q122** | `LIT_TEMP` |
| `80.5%` | … → q121 → **q123** | `LIT_HUMEDAD` |
| `500ms` | → q119 → q125 → **q124** | `LIT_TIEMPO` |
| `10min` | → q119 → q125 → q126 → **q124** | `LIT_TIEMPO` |
| `10m` | → q119 → q125 → q157 (llega otro) | ❌ LEX-008 palabra mal formada `10m` |
| `1temp` | → q119 → q157 → q157 … (llega otro) | ❌ LEX-008 palabra mal formada `1temp` |
| `30Celsius` | → q119 → q122 → q157 … | ❌ LEX-008 palabra mal formada `30Celsius` |
| `25.` | → q119 → q120 (se atora) | ❌ literal real incompleto |
| `500lx` | → q119 → q149 → **q150** | `LIT_LUZ` |
| `250.5lx` | … → q121 → q149 → **q150** | `LIT_LUZ` |
| `800ppm` | → q119 → q151 → q152 → **q153** | `LIT_CO2` |
| `800p` | → q119 → q151 → q157 | ❌ LEX-008 palabra mal formada `800p` |

---

## 5.4 AFD de ubicación

**ER:** `LIT_UBICACION = @ M+ D+`

![AFD ubicación](img/afd-ubicacion.svg)

| Estado | `@` | `M` | `D` | Acepta |
|---|---|---|---|---|
| → q0 | q127 | | | No |
| q127 | | q128 | | No |
| q128 | | q128 | q129 | No |
| *q129* | | | q129 | `LIT_UBICACION` |

| Entrada | Resultado |
|---|---|
| `@A1`, `@AA10` | ✅ `LIT_UBICACION` |
| `@` · `@A` · `@1` · `@a1` | ❌ se atora en q127 o q128 → ubicación mal formada |

---

## 5.5 AFD de texto

**ER:** `LIT_TEXTO = " ( [^"\\\n] | \\ ["\\nt] )* "` — escapes válidos: `\"` `\\` `\n` `\t`

![AFD texto](img/afd-texto.svg)

| Estado | `"` | `\` | `n` `t` | `\n` (salto) | otro | Acepta |
|---|---|---|---|---|---|---|
| → q0 | q130 | | | | | No |
| q130 | q132 | q131 | q130 | — | q130 | No |
| q131 | q130 | q130 | q130 | — | — | No |
| *q132* | | | | | | `LIT_TEXTO` |

- `q130`: dentro del texto.
- `q131`: acaba de leer `\`. Solo acepta `"`, `\`, `n` o `t` para regresar a `q130`.

| Entrada | Resultado |
|---|---|
| `"Alerta"` | ✅ `LIT_TEXTO` |
| `"dijo \"hola\""` | ✅ `LIT_TEXTO` (el `\"` no cierra) |
| `"a\tb"` | ✅ `LIT_TEXTO` |
| `"Alerta` + fin de línea | ❌ se atora en q130 → **LEX-002** cadena sin cierre |
| `"a\x"` | ❌ se atora en q131 con `x` → **LEX-006** escape inválido |

---

## 5.6 AFD de operadores y comentarios

Un solo autómata porque varios comparten el primer carácter: `<` y `<=`, `=` y `==`, `-` y `->`, `/`, `//` y `/*`.

**ER:** `OP_REL = <= | >= | == | != | < | >` · `OP_ASIG = =` · `OP_DIR = ->` · `OP_ARIT = + | - | * | /` · `COMENTARIO = // [^\n]*` · `COMENTARIO_BLOQUE = /\* ( [^*] | \*+ [^*/] )* \*+ /`

![AFD operadores](img/afd-operadores.svg)

| Estado | `<` `>` | `=` | `!` | `-` | `>` (después de `-`) | `+` | `*` | `/` | otro | Acepta |
|---|---|---|---|---|---|---|---|---|---|---|
| → q0 | q133 | q135 | q136 | q137 | | q139 | q139 | q140 | | No |
| *q133* | | q134 | | | | | | | | `OP_REL` (`<`, `>`) |
| *q134* | | | | | | | | | | `OP_REL` (`<=`, `>=`, `==`, `!=`) |
| *q135* | | q134 | | | | | | | | `OP_ASIG` |
| q136 | | q134 | | | | | | | | No |
| *q137* | | | | | q138 | | | | | `OP_ARIT` (`-`) |
| *q138* | | | | | | | | | | `OP_DIR` |
| *q139* | | | | | | | | | | `OP_ARIT` (`+`, `*`) |
| *q140* | | | | | | | q154 | q141 | | `OP_ARIT` (`/`) |
| *q141* | q141 | q141 | q141 | q141 | | q141 | q141 | q141 | q141 (≠ `\n`) | `COMENTARIO` (se descarta) |
| q154 | q154 | q154 | q154 | q154 | | q154 | q155 | q154 | q154 (incluye `\n`) | No |
| q155 | q154 | q154 | q154 | q154 | | q154 | q155 | **q156** | q154 (incluye `\n`) | No |
| *q156* | | | | | | | | | | `COMENTARIO_BLOQUE` (se descarta) |

Notas:
- `q134` junta `<=`, `>=`, `==` y `!=`. Los cuatro dan `OP_REL` y no siguen, así que son estados equivalentes (AFD mínimo).
- `q136` (`!` solo) no acepta. Si no viene `=`, la diapositiva 13 pide **error: operador incompleto**.
- `q154`: dentro del comentario de bloque. `q155`: acaba de leer `*` (si viene `/`, cierra). Ninguno de los dos se atora con ningún carácter; el único problema es que **se acabe el archivo** → **LEX-007** comentario sin cierre.
- El `-` de `q137` también sirve como **signo negativo**: el léxico entrega `-` y el número por separado y el sintáctico decide (`temp < -5C`).

| Entrada | Resultado |
|---|---|
| `>=` | q0 → q133 → **q134** → `OP_REL` |
| `=` · `==` | **q135** → `OP_ASIG` · q135 → **q134** → `OP_REL` |
| `->` | q0 → q137 → **q138** → `OP_DIR` |
| `// nota` | q0 → q140 → **q141** … → se descarta |
| `/* a`↵`b */` | q0 → q140 → q154 … q154 → q155 → **q156** → se descarta |
| `/* nota` + fin de archivo | termina en q154 → ❌ **LEX-007** comentario sin cierre |
| `!` | q0 → q136 (se atora) → ❌ operador incompleto |

---

## 5.7 AFD de delimitadores

![AFD delimitadores](img/afd-delimitadores.svg)

| Estado | `{` | `}` | `(` | `)` | `;` | `,` | Acepta |
|---|---|---|---|---|---|---|---|
| → q0 | q142 | q143 | q144 | q145 | q146 | q147 | No |
| *q142…q147* | | | | | | | `LLAVE_A`, `LLAVE_C`, `PAREN_A`, `PAREN_C`, `PUNTO_COMA`, `COMA` |

---

## 5.8 AFD principal combinado

Todos los sub-autómatas comparten el mismo `q0`. El **primer carácter** decide a cuál se entra:

![AFD principal](img/afd-principal.svg)

| Primer carácter | Va al sub-autómata | Tokens posibles |
|---|---|---|
| `L` (letra o `_`) | 5.1 / 5.1.1 | `ID` o `PR_*` |
| `D` (dígito) | 5.3 | `LIT_ENTERO`, `LIT_REAL`, `LIT_TEMP`, `LIT_HUMEDAD`, `LIT_TIEMPO`, `LIT_LUZ`, `LIT_CO2` |
| `@` | 5.4 | `LIT_UBICACION` |
| `"` | 5.5 | `LIT_TEXTO` |
| `< > = ! - + * /` | 5.6 | `OP_REL`, `OP_ASIG`, `OP_DIR`, `OP_ARIT`, comentarios `//` y `/* */` |
| `{ } ( ) ; ,` | 5.7 | delimitadores |
| espacio, `\t`, `\r`, `\n` | 5.2 | se descarta |
| cualquier otro (`#`, `$`, `.`, `%`, `\` sueltos…) | q118 | ❌ carácter no reconocido |

No hay dos sub-autómatas que empiecen con el mismo carácter, así que la unión sigue siendo **determinista**.

**Estados:** `q0 … q157` → **158 estados** (q149…q156 se agregaron el 2026-12-04 para `LIT_LUZ`, `LIT_CO2` y el comentario de bloque; q157 el 2026-12-11 para LEX-008).

### Estados de aceptación

| Token | Estados de aceptación |
|---|---|
| `ID` | q1 y los estados del árbol que no terminan palabra |
| `PR_*` | los 23 finales de q2…q117 (ver 5.1.1) |
| `LIT_ENTERO` · `LIT_REAL` | q119 · q121 |
| `LIT_TEMP` · `LIT_HUMEDAD` · `LIT_TIEMPO` | q122 · q123 · q124 |
| `LIT_LUZ` · `LIT_CO2` | q150 · q153 |
| `LIT_UBICACION` · `LIT_TEXTO` | q129 · q132 |
| `OP_REL` · `OP_ASIG` · `OP_DIR` · `OP_ARIT` | q133, q134 · q135 · q138 · q137, q139, q140 |
| `COMENTARIO` · `COMENTARIO_BLOQUE` · `ESPACIO` (se descartan) | q141 · q156 · q148 |
| delimitadores | q142 … q147 |

### Estados que no aceptan y qué pasa si el lexer se atora ahí

| Estado | Situación | Qué hace |
|---|---|---|
| q125, q126, q149, q151, q152, q157 | `10m`, `10mi`, `500l`, `800p`, `1temp`, `30c` | Error **LEX-008**: palabra mal formada (número con letras pegadas) |
| q120 | `25.` | Error **LEX-005**: literal real incompleto |
| q127, q128 | `@`, `@A` | Error **LEX-004**: ubicación mal formada |
| q130, q131 | `"Alerta` hasta el fin de línea | Error **LEX-002**: cadena sin cierre |
| q131 | `"a\x"` (escape que no es `" \ n t`) | Error **LEX-006**: escape inválido |
| q136 | `!` | Error **LEX-003**: operador incompleto |
| q154, q155 | `/* nota` y se acaba el archivo | Error **LEX-007**: comentario sin cierre |
| q118 | carácter no reconocido | Error **LEX-001** |

Esta lista es la base del catálogo de errores ([06](06-errores-lexicos.md)) y de los autómatas negados de cada clase.

### Algoritmo de coincidencia más larga (maximal munch)

Cuando se especifiquen tokens que comparten prefijo (por ejemplo `>` y `>=`), el lexer debe seguir avanzando mientras haya transición, recordar el **último estado de aceptación** visitado y, al atascarse, retroceder hasta él:

```
funcion siguienteToken():
    estado ← q0
    ultimoAceptado ← ninguno
    posAceptado ← ninguna
    mientras haya carácter c y δ(estado, c) esté definida:
        estado ← δ(estado, c)
        avanzar
        si estado es de aceptación:
            ultimoAceptado ← estado
            posAceptado ← posición actual
    si ultimoAceptado = ninguno:
        reportar error léxico
    sino:
        retroceder a posAceptado
        lexema ← texto desde el inicio hasta posAceptado
        si ultimoAceptado es el de palabras y lexema ∈ tablaReservadas:
            devolver token de la palabra reservada
        devolver token asociado a ultimoAceptado
```

---

## 5.9 Autómatas negados de cada clase y errores

Se usa el mismo método que en 5.1.2:
1. **Completar** el autómata: todo lo que falta va al sumidero `q118`.
2. **Intercambiar** finales y no finales: `F' = Q − F`.

En los diagramas, `q118` se dibuja repetido junto a cada estado para que no se crucen las flechas, pero es **un solo estado**.

> PDF: [automatas-negados-tokens.pdf](automatas-negados-tokens.pdf) · Catálogo de errores: [06](06-errores-lexicos.md)

**Colores:** rojo = antes aceptaba y ahora rechaza · naranja = estado de **error** · círculo doble blanco = ahora acepta.

| Clase | F (original) | F' = Q − F (negado) | Estados de error | Error |
|---|---|---|---|---|
| Números y unidades | q119, q121, q122, q123, q124, q150, q153 | q0, q120, q125, q126, q149, q151, q152, q157, q118 | q120 · q125, q126, q149, q151, q152, q157 | `LEX-005` real incompleto · `LEX-008` palabra mal formada |
| Ubicación | q129 | q0, q127, q128, q118 | q127, q128 | `LEX-004` ubicación mal formada |
| Texto | q132 | q0, q130, q131, q118 | q130, q131 · q131 | `LEX-002` cadena sin cierre · `LEX-006` escape inválido |
| Operadores y comentarios | q133…q135, q137…q141, q156 | q0, q136, q154, q155, q118 | q136 · q154, q155 | `LEX-003` operador incompleto · `LEX-007` comentario sin cierre (al fin del archivo) |
| Delimitadores | q142…q147 | q0, q118 | — | — |
| Principal | todos los finales | … | q118 desde q0 | `LEX-001` carácter no reconocido |

![¬ números](img/afd-neg-numeros.svg)

![¬ ubicación](img/afd-neg-ubicacion.svg)

![¬ texto](img/afd-neg-texto.svg)

![¬ operadores](img/afd-neg-operadores.svg)

**Cadena rechazada ≠ error.** Que una cadena esté en el lenguaje negado solo dice que no es ese token. Cuando el lexer ya no puede avanzar:
- si está en un estado **final**, corta ahí;
- si está en un **no final** pero antes pasó por un final, **retrocede** (ya no pasa en números: desde el 2026-12-11 `10m`, `500l`, `800p` son LEX-008);
- solo si está en un **estado de error** (naranja) reporta el error léxico.

---

## Herramientas recomendadas para dibujar

- **JFLAP** (https://www.jflap.org) — permite simular el autómata con cadenas de prueba. Exportar como PNG a `docs/img/`.
- **draw.io** (https://app.diagrams.net) — guardar el `.drawio` y el `.png` en `docs/img/`.
- **Mermaid** — directamente en este archivo (como el ejemplo de 5.1).

Para insertar una imagen: `![AFD identificadores](img/afd-identificadores.png)`
