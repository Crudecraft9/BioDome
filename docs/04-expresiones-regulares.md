# 04 · Alfabeto y expresiones regulares

> Fuente: tabla de tokens de la presentación del equipo (diapositivas 6–9) más las decisiones del 2026-12-04 ([08](08-decisiones.md)). Aquí se escribe en forma **formal**.

## Alfabeto Σ ✅ confirmado

Caracteres con los que puede empezar o continuar algún token de BDL:

```
Σ = letras ∪ dígitos ∪ espacios ∪ símbolos

letras   = { A … Z, a … z, _ }
dígitos  = { 0 … 9 }
espacios = { ' ', \t, \r, \n }
símbolos = { { } ( ) ; , = < > ! + - * / @ " . % \ }
```

- Dentro de un **texto** `"…"` o de un **comentario** `// …` se permite **cualquier** carácter (acentos, `ñ`, `:`, `#`…), excepto el salto de línea.
- Dentro de un **comentario de bloque** `/* … */` se permite **cualquier** carácter, **incluido** el salto de línea.
- Las letras de las unidades (`C`, `ms`, `s`, `min`, `h`, `lx`, `ppm`) ya están en Σ porque son letras.
- Un carácter **fuera de Σ** (fuera de texto o comentario), por ejemplo `#`, `$`, `?`, `ñ`, es **error léxico: carácter no reconocido**.
- Hay caracteres que están en Σ pero no pueden empezar un token por sí solos: `.` y `%` solo aparecen después de un número, y `\` solo dentro de un texto. Si aparecen sueltos también son error. Ver [06](06-errores-lexicos.md).

## Definiciones regulares auxiliares

```
L        → [A-Za-z_]           letra o guion bajo
D        → [0-9]               dígito
M        → [A-Z]               letra mayúscula
num      → D+                  uno o más dígitos
frac     → \. num              parte decimal
unidadT  → ms | s | min | h    unidades de tiempo
escape   → \\ ( " | \\ | n | t )   secuencia de escape dentro de un texto
```

**Secuencia de escape:** dentro de un texto, la diagonal invertida `\` indica que el carácter siguiente **no** se toma literal. Sirve para escribir lo que de otra forma no se podría poner dentro de las comillas:

| Escape | Significa |
|---|---|
| `\"` | una comilla (sin cerrar el texto) |
| `\\` | una diagonal invertida |
| `\n` | un salto de línea |
| `\t` | un tabulador |

Cualquier otro (`\x`, `\a`…) es **error léxico LEX-006: escape inválido**.

## Expresión regular por token

| Token | Expresión regular | Lexemas válidos | Lexemas que **no** forman el token |
|---|---|---|---|
| `PR_*` (23) | `dome \| sensor \| … \| false` | `dome`, `if`, `co2` | `Dome`, `sensorAgua` (son `ID`) |
| `ID` | `L (L \| D)*` | `Tropical01`, `humedadSuelo`, `_tmp` | `1abc`, `temp-1` |
| `LIT_ENTERO` | `num` | `0`, `25`, `400` | `-5`, `2a` |
| `LIT_REAL` | `num frac` | `25.5`, `0.75` | `25.`, `.5` |
| `LIT_TEMP` | `num frac? C` | `30C`, `25.5C` | `30c`, `30 C`, `C30` |
| `LIT_HUMEDAD` | `num frac? %` | `40%`, `80.5%` | `40 %`, `%40` |
| `LIT_TIEMPO` | `num unidadT` | `10min`, `500ms`, `5s`, `2h` | `1.5h`, `10m` |
| `LIT_LUZ` | `num frac? lx` | `500lx`, `250.5lx` | `500LX`, `500 lx`, `500.lx` |
| `LIT_CO2` | `num ppm` | `800ppm`, `400ppm` | `800.5ppm`, `800PPM`, `800p` |
| `LIT_UBICACION` | `@ M+ D+` | `@A1`, `@AA10` | `@`, `@A`, `@1`, `@a1` |
| `LIT_TEXTO` | `" ( [^"\\\n] \| escape )* "` | `"Alerta"`, `"dijo \"hola\""`, `"a\tb"` | `"Alerta` (sin cierre), `"a\x"` (escape inválido) |
| `OP_REL` | `<= \| >= \| == \| != \| < \| >` | `>=`, `==`, `<` | `!`, `=>` |
| `OP_ASIG` | `=` | `=` | — |
| `OP_DIR` | `->` | `->` | `- >` |
| `OP_ARIT` | `\+ \| - \| \* \| /` | `+`, `-`, `*`, `/` | — |
| `LLAVE_A` · `LLAVE_C` | `\{` · `\}` | `{` · `}` | — |
| `PAREN_A` · `PAREN_C` | `\(` · `\)` | `(` · `)` | — |
| `PUNTO_COMA` · `COMA` | `;` · `,` | `;` · `,` | — |
| `COMENTARIO` *(se descarta)* | `// [^\n]*` | `// nota` | `/ nota` |
| `COMENTARIO_BLOQUE` *(se descarta)* | `/\* ( [^*] \| \*+ [^*/] )* \*+ /` | `/* nota */`, `/* a`↵`b */`, `/** x **/` | `/* sin cierre`, `/ * x */` |
| `ESPACIO` *(se descarta)* | `[ \t\r\n]+` | espacios, saltos | — |

## Lenguaje léxico completo

```
L(BDL) = ( L(PR) ∪ L(ID) ∪ L(LIT_*) ∪ L(OP_*) ∪ L(delimitadores) ∪ L(COMENTARIO) ∪ L(COMENTARIO_BLOQUE) ∪ L(ESPACIO) )*
```

**Cómo leer la ER del comentario de bloque** `/\* ( [^*] | \*+ [^*/] )* \*+ /`:

- `/\*` → abre con `/*`.
- `( [^*] | \*+ [^*/] )*` → adentro, cualquier carácter que no sea `*`, o uno o más `*` seguidos de algo que **no** sea `/` (así un `*` suelto no cierra).
- `\*+ /` → cierra con uno o más `*` y luego `/`.
- No se anida: en `/* a /* b */ c */` el comentario termina en el primer `*/` y `c */` se analiza como código.

Reglas para decidir cuando una entrada encaja en más de un patrón:

1. **Coincidencia más larga:** el lector sigue avanzando mientras pueda formar algo válido.
2. **Empate:** gana la palabra reservada sobre `ID` (`sensor` → `PR_SENSOR`).
3. **Retroceso:** si se pasa y ya no encuentra nada válido, regresa al último punto aceptado (`10m` → `10` + `ID m`).

### Casos límite que salen de aplicar estas reglas ✅ confirmados

Son consecuencias directas de las ER. Se decidió (2026-12-04) **dejarlos así**: el léxico no los marca como error y el **sintáctico** los detecta (por ejemplo, `LIT_TIEMPO 10s` seguido de `ID ensor` no forma ninguna instrucción válida).

| Entrada | Resultado con las ER actuales | Comentario |
|---|---|---|
| `10m` | `LIT_ENTERO 10` + `ID m` | Así lo dice la diapositiva 12 |
| `10sensor` | `LIT_TIEMPO 10s` + `ID ensor` | `10s` es más largo que `10` |
| `30Celsius` | `LIT_TEMP 30C` + `ID elsius` | Igual |
| `30c` | `LIT_ENTERO 30` + `ID c` | La unidad solo es `C` mayúscula |
| `1.5h` | `LIT_REAL 1.5` + `ID h` | `LIT_TIEMPO` solo admite enteros |
| `40 %` | `LIT_ENTERO 40` + error en `%` | `%` suelto no forma ningún token |
| `-5` | `OP_ARIT -` + `LIT_ENTERO 5` | No hay literales negativos; el signo lo resuelve el sintáctico |
| `temp < -5C` | `ID temp` + `OP_REL <` + `OP_ARIT -` + `LIT_TEMP 5C` | El sintáctico ve `-` después de `<` → es **signo** |
| `temp-5C` | `ID temp` + `OP_ARIT -` + `LIT_TEMP 5C` | Los mismos tokens; aquí el sintáctico ve `-` después de un `ID` → es **resta**. Por eso el léxico no puede decidirlo |
| `500l` | `LIT_ENTERO 500` + `ID l` | Retrocede: falta la `x` de `lx` |
| `800.5ppm` | `LIT_REAL 800.5` + `ID ppm` | `LIT_CO2` solo admite enteros |
| `/* a /* b */ c */` | comentario + `ID c` + `OP_ARIT *` + `OP_ARIT /` | Los comentarios de bloque no se anidan |
| `a-b` | `ID a` + `OP_ARIT -` + `ID b` | — |
| `x->5min` | `ID x` + `OP_DIR ->` + `LIT_TIEMPO 5min` | `->` gana sobre `-` |

## Cómo probar una ER

- https://regex101.com (seleccionar *Java 8* como flavor).
- En Java: `"30C".matches("[0-9]+(\\.[0-9]+)?C")`.
- Agregar los lexemas válidos e inválidos de la tabla como casos en `LexerTest.java`.
