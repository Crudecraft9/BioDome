# 06 · Errores léxicos

> Catálogo basado en la diapositiva 13 de la presentación y justificado con los **autómatas negados** de cada clase ([05 §5.9](05-automatas.md#59-autómatas-negados-de-cada-clase-y-errores)).
> PDF: [automatas-negados-tokens.pdf](automatas-negados-tokens.pdf).
> **Estado:** especificado y **programado** (2026-12-07). Cada error tiene su prueba en `LexerTest.java` y su fila en [13](13-como-probar.md) §6.2.

## De dónde sale cada error

Negar el autómata de una clase (completar con el sumidero `q118` + `F' = Q − F`) da todas las cadenas que **no** forman ese token. Pero no toda cadena rechazada es un error. Cuando el lexer ya no puede avanzar, pasa una de tres cosas:

| Dónde se detiene el lexer | Qué hace | Ejemplo |
|---|---|---|
| En un estado **final** | Corta ahí y el resto es otro token | `30C;` → `LIT_TEMP 30C` + `PUNTO_COMA` |
| En un número, pero con una letra o dígito **pegado** | **Error léxico** LEX-008 (toda la palabra) | `10m`, `1temp`, `25C3` |
| En un estado **no final marcado como error** | **Error léxico** | `25.` → LEX-005 |

Los estados de error son los que aparecen en naranja en los diagramas negados: `q118`, `q120`, `q127`, `q128`, `q130`, `q131`, `q136`, `q154` y `q155`. Desde el 2026-12-11 también `q125`, `q126`, `q149`, `q151`, `q152` y el nuevo `q157` (LEX-008).

Hay **dos momentos** en que se detecta un error:

- **Se atora con un carácter:** el estado no tiene flecha para lo que llegó (`25.` + `C`, `"a\` + `x`).
- **Se acaba la entrada:** llega el fin de línea o el fin del archivo estando a la mitad de un token (`"Alerta`↵, `/* nota`<kbd>EOF</kbd>).

## Catálogo

| Código | Error | Estado donde se detecta | Ejemplos | Mensaje | Recuperación |
|---|---|---|---|---|---|
| `LEX-001` | Carácter no reconocido | `q0` → `q118`: el carácter no está en Σ, o es `.`, `%` o `\` suelto | `#`, `$`, `?`, `ñ`, `.5`, `40 %` | `Error léxico: carácter no reconocido '#'` | Se descarta ese carácter y se sigue con el siguiente |
| `LEX-002` | Cadena sin cierre | `q130` o `q131` reciben salto de línea o fin de archivo | `"Alerta`, `"fin\` | `Error léxico: cadena sin cierre` | Se descarta desde la `"` hasta el fin de la línea |
| `LEX-003` | Operador incompleto | `q136` (`!`) recibe algo que no es `=` | `!`, `! =`, `!x` | `Error léxico: operador incompleto '!'` | Se descarta el `!` |
| `LEX-004` | Ubicación mal formada | `q127` (`@`) sin mayúscula, o `q128` (`@A…`) sin dígito | `@`, `@A`, `@1`, `@a1` | `Error léxico: ubicación mal formada '@A'` | Se descarta lo leído (`@`, `@A`) y se sigue |
| `LEX-005` | Literal real incompleto | `q120` (`25.`) recibe algo que no es dígito | `25.`, `25.C`, `3.x` | `Error léxico: literal real incompleto '25.'` | Se descarta lo leído (`25.`) y se sigue |
| `LEX-006` | Escape inválido | `q131` (acaba de leer `\` dentro de un texto) recibe algo que no es `"`, `\`, `n` ni `t` | `"a\x"`, `"100\%"`, `"C:\datos"` | `Error léxico: escape inválido '\x'` | Se ignora el escape (`\x`) y se **sigue dentro del texto**; si el texto cierra bien, se entrega el `LIT_TEXTO` |
| `LEX-007` | Comentario sin cierre | `q154` o `q155` (dentro de `/* … `) cuando se acaba el archivo | `/* nota`, `/* casi *` | `Error léxico: comentario sin cierre` | Se reporta en la posición del `/*` y se descarta hasta el fin del archivo |
| `LEX-008` | Palabra mal formada (un nombre no puede empezar con dígito) | `q157`: después de un número (con o sin unidad) viene pegada una letra, un dígito o `_` | `1temp`, `1hola`, `10m`, `30c`, `30Celsius`, `1.5h`, `25C3` | `Error léxico: palabra mal formada '1temp' (un nombre no puede empezar con dígito)` | Se descarta **toda la palabra** (hasta el siguiente carácter que no sea letra, dígito ni `_`) y se sigue |

**Formato del mensaje** (el que ya muestra la pestaña *Errores* del IDE):

```
LEX-005  línea 4, columna 13  Error léxico: literal real incompleto '25.'
```

La línea y la columna son las del **primer carácter** del lexema con error. El lexer **no se detiene**: reporta el error, aplica la recuperación y sigue, para encontrar todos los errores en una sola pasada.

## Lo que NO es error léxico

| Entrada | Por qué no es error léxico |
|---|---|
| `sensr`, `actvate` | Es un `ID` válido. Al estar mal escrita la reservada, el error lo detecta el **sintáctico** (se esperaba `sensor`). |
| `Dome` | `ID` (las reservadas distinguen mayúsculas). |
| `10 m` | Con espacio son dos tokens: `LIT_ENTERO 10` + `ID m` (pegado, `10m`, **sí** es LEX-008). |
| `-5C` | `OP_ARIT -` + `LIT_TEMP 5C`. El signo lo resuelve el sintáctico. |
| `/* a /* b */ c */` | El comentario termina en el primer `*/`; `c */` son tokens normales (`ID`, `OP_ARIT`, `OP_ARIT`). Si sobra algo, lo detecta el sintáctico. |
| `temp > "30"` | Comparar temperatura con texto es error **semántico**, no léxico. |

## Ejemplo completo

Programa con errores:

```
sensor temperature temp @A;
if (temp > 25. and humedad ! 40%) {
    alert "Calor;
}
x = 5 # comentario
log "a\x b";
y = 1temp;
/* falta cerrar
```

| Línea:col | Lexema | Resultado |
|---|---|---|
| 1:1 | `sensor` | `PR_SENSOR` |
| 1:8 | `temperature` | `PR_TEMPERATURE` |
| 1:20 | `temp` | `ID` |
| 1:25 | `@A` | ❌ `LEX-004` ubicación mal formada |
| 1:27 | `;` | `PUNTO_COMA` |
| 2:1 | `if` | `PR_IF` |
| 2:4 | `(` | `PAREN_A` |
| 2:5 | `temp` | `ID` |
| 2:10 | `>` | `OP_REL` |
| 2:12 | `25.` | ❌ `LEX-005` literal real incompleto |
| 2:16 | `and` | `PR_AND` |
| 2:20 | `humedad` | `ID` |
| 2:28 | `!` | ❌ `LEX-003` operador incompleto |
| 2:30 | `40%` | `LIT_HUMEDAD` |
| 2:33 | `)` | `PAREN_C` |
| 2:35 | `{` | `LLAVE_A` |
| 3:5 | `alert` | `PR_ALERT` |
| 3:11 | `"Calor;` | ❌ `LEX-002` cadena sin cierre (se descarta hasta el fin de la línea) |
| 4:1 | `}` | `LLAVE_C` |
| 5:1 | `x` | `ID` |
| 5:3 | `=` | `OP_ASIG` |
| 5:5 | `5` | `LIT_ENTERO` |
| 5:7 | `#` | ❌ `LEX-001` carácter no reconocido |
| 5:9 | `comentario` | `ID` (`#` no es comentario en BDL; los comentarios son `//` y `/* */`) |
| 6:1 | `log` | `PR_LOG` |
| 6:7 | `\x` | ❌ `LEX-006` escape inválido (se ignora y se sigue dentro del texto) |
| 6:5 | `"a\x b"` | `LIT_TEXTO` (el texto sí cierra) |
| 6:12 | `;` | `PUNTO_COMA` |
| 7:1 | `y` | `ID` |
| 7:3 | `=` | `OP_ASIG` |
| 7:5 | `1temp` | ❌ `LEX-008` palabra mal formada (se descarta toda la palabra) |
| 7:10 | `;` | `PUNTO_COMA` |
| 8:1 | `/* falta cerrar` | ❌ `LEX-007` comentario sin cierre (se descarta hasta el fin del archivo) |

Resultado: **8 errores léxicos**, uno de cada tipo, y el análisis llega hasta el final.

## Dónde irá en el código

- `backend/src/main/java/bdl/lexer/ErrorLexico.java` — record `(codigo, mensaje, linea, columna)`.
- `Lexer` tiene la lista `errores`; para reportar uno:
  ```java
  errores.add(new ErrorLexico("LEX-001", "Error léxico: carácter no reconocido '#'", lin, col));
  ```
- El frontend ya los muestra en la pestaña **Errores** y permite hacer clic para ir a la línea.
