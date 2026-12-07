# 03 · Tabla de tokens

Conceptos (según la materia):

- **Lexema:** secuencia concreta de caracteres del programa fuente (ej. `humedadSuelo`).
- **Patrón:** regla (expresión regular) que describe todos los lexemas posibles de una clase.
- **Token:** par ⟨nombre, atributo⟩ que el analizador léxico entrega al sintáctico.

Cada fila de esta tabla debe tener su ER en [04](04-expresiones-regulares.md) y su autómata en [05](05-automatas.md).

## Implementados

| Token | Categoría | Patrón | Ejemplo | Acción |
|---|---|---|---|---|
| `PR_*` (23) | Palabra reservada | Ver [02](02-palabras-reservadas.md) | `dome`, `if` | Se reconoce como palabra y se busca en la tabla de reservadas |
| `ID` | Identificador | *(provisional)* letra o `_`, seguida de letras, dígitos o `_` | `Tropical01`, `humedadSuelo` | Si no es reservada, se registra en la tabla de símbolos |
| `EOF` | Fin | — | — | Marca el final del archivo |
| `NO_CLASIFICADO` | Temporal | cualquier carácter no cubierto | `{`, `@`, `3` | Marcador mientras se especifica el resto. **Se eliminará** cuando todo esté definido |

## Elementos que se descartan

| Elemento | Patrón | Acción |
|---|---|---|
| Espacio en blanco | espacio, tabulador, `\r`, `\n` | Se ignora; actualiza línea y columna |
| Comentario de línea | `//[^\n]*` *(especificado, aún no programado)* | Se ignora |
| Comentario de bloque | `/\*([^*]\|\*+[^*/])*\*+/` *(especificado, aún no programado)* | Se ignora; puede ocupar varias líneas (actualiza la línea). No se anida |

## Especificados (aún no programados)

Tomados de la presentación del equipo (diapositivas 8 y 9), más lo que se decidió el 2026-12-04 ([08](08-decisiones.md)): `LIT_LUZ`, `LIT_CO2`, comentario de bloque y escapes del texto. La ER formal de cada uno está en [04](04-expresiones-regulares.md) y su autómata en [05](05-automatas.md) (secciones 5.3–5.8). Hoy el lexer todavía los marca como `NO_CLASIFICADO`.

### Literales

| Token | Patrón | Ejemplo | Acción |
|---|---|---|---|
| `LIT_ENTERO` | `[0-9]+` | `25`, `400` | return `LIT_ENTERO` |
| `LIT_REAL` | `[0-9]+\.[0-9]+` | `25.5` | return `LIT_REAL` |
| `LIT_TEMP` | `[0-9]+(\.[0-9]+)?C` | `30C`, `25.5C` | return `LIT_TEMP` |
| `LIT_HUMEDAD` | `[0-9]+(\.[0-9]+)?%` | `40%`, `80.5%` | return `LIT_HUMEDAD` |
| `LIT_TIEMPO` | `[0-9]+(ms\|s\|min\|h)` | `10min`, `500ms` | return `LIT_TIEMPO` |
| `LIT_LUZ` | `[0-9]+(\.[0-9]+)?lx` | `500lx`, `250.5lx` | return `LIT_LUZ` (sensor `light`, en lux) |
| `LIT_CO2` | `[0-9]+ppm` | `800ppm` | return `LIT_CO2` (sensor `co2`, partes por millón) |
| `LIT_UBICACION` | `@[A-Z]+[0-9]+` | `@A1`, `@AA10` | return `LIT_UBICACION` |
| `LIT_TEXTO` | `"([^"\\\n]\|\\["\\nt])*"` | `"Alerta"`, `"dijo \"hola\""` | return `LIT_TEXTO`. Escapes válidos: `\"` `\\` `\n` `\t` |

### Operadores

| Token | Patrón | Ejemplo | Acción |
|---|---|---|---|
| `OP_REL` | `<= \| >= \| == \| != \| < \| >` | `>=` | return `OP_REL` |
| `OP_ASIG` | `=` | `=` | return `OP_ASIG` |
| `OP_DIR` | `->` | `->` | return `OP_DIR` |
| `OP_ARIT` | `+ \| - \| * \| /` | `+` | return `OP_ARIT`. El `-` también es el **signo negativo**: el léxico no lo pega al número (`-5C` → `-` + `5C`); lo decide el sintáctico |

### Delimitadores

| Token | Patrón | Acción |
|---|---|---|
| `LLAVE_A` · `LLAVE_C` | `{` · `}` | return |
| `PAREN_A` · `PAREN_C` | `(` · `)` | return |
| `PUNTO_COMA` · `COMA` | `;` · `,` | return |

### Se descartan

| Elemento | Patrón | Acción |
|---|---|---|
| `COMENTARIO` | `//[^\n]*` | Se ignora |
| `COMENTARIO_BLOQUE` | `/\*([^*]\|\*+[^*/])*\*+/` | Se ignora (puede ocupar varias líneas) |
| `ESPACIO` | `[ \t\r\n]+` | Se ignora |

## Conflictos léxicos y su resolución

Cuando una entrada puede leerse de varias formas. Criterio general: **coincidencia más larga**; en empate, **la palabra reservada gana sobre ID**.

| Entrada | Posibles lecturas | Resolución |
|---|---|---|
| `sensor` | `ID` / `PR_SENSOR` | Misma longitud → gana la reservada: `PR_SENSOR` |
| `sensorAgua` | `PR_SENSOR` + `ID` / `ID` | Coincidencia más larga: `ID` |
| `30C` | `LIT_ENTERO` + `ID` / `LIT_TEMP` | Coincidencia más larga: `LIT_TEMP` |
| `//` | `OP_ARIT` `OP_ARIT` / comentario | Coincidencia más larga: comentario |
| `/*` | `OP_ARIT` `OP_ARIT` / comentario de bloque | Coincidencia más larga: comentario de bloque |
| `500lx` | `LIT_ENTERO` + `ID` / `LIT_LUZ` | Coincidencia más larga: `LIT_LUZ` |
| `800p` | `LIT_CO2` incompleto | Retrocede: `LIT_ENTERO 800` + `ID p` |
| `temp < -5C` | ¿`-5C` es un solo literal? | No: `OP_ARIT -` + `LIT_TEMP 5C`. El sintáctico lo trata como signo |
| `->` | `OP_ARIT` + `OP_REL` / `OP_DIR` | Coincidencia más larga: `OP_DIR` |
| `10m` | `LIT_TIEMPO` incompleto | Retrocede: `LIT_ENTERO 10` + `ID m` |

## Ejemplos de tokenización

Entrada: `sensor temperature temp`

| Lexema | Token | Línea | Columna |
|---|---|---|---|
| `sensor` | `PR_SENSOR` | 1 | 1 |
| `temperature` | `PR_TEMPERATURE` | 1 | 8 |
| `temp` | `ID` | 1 | 20 |
