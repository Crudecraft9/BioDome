# 08 · Decisiones y pendientes

Registro de lo que el equipo decide sobre el lenguaje. Agregar una línea **con fecha** cada vez que algo cambie.

## Decidido

| Fecha | Decisión |
|---|---|
| 2026-11-16 | Tema del lenguaje: DSL para ecosistemas artificiales (BioDome, `.bdl`). |
| 2026-11-16 | 23 palabras reservadas (ver [02](02-palabras-reservadas.md)). |
| 2026-11-16 | Stack: backend Java 21 + Maven + Javalin; frontend Vite + TypeScript. Por qué Maven y no Gradle: ver [07](07-arquitectura.md#herramienta-de-construcción-por-qué-maven). |
| 2026-11-16 | Palabras reservadas sensibles a mayúsculas *(provisional; confirmado el 2026-12-04)*. |
| 2026-12-04 | Tabla de tokens completa según la presentación (literales con unidad, ubicación, texto, operadores, delimitadores, comentario `//`). Pasada a [03](03-tabla-de-tokens.md). |
| 2026-12-04 | Alfabeto Σ y ER formales *(propuesta)* en [04](04-expresiones-regulares.md); autómatas de todos los tokens en [05](05-automatas.md) con numeración global q0–q148. |
| 2026-12-04 | Autómatas negados de cada clase y catálogo de errores *(propuesta)*: LEX-001 carácter no reconocido, LEX-002 cadena sin cierre, LEX-003 operador incompleto, LEX-004 ubicación mal formada, LEX-005 real incompleto. Ver [06](06-errores-lexicos.md). |
| 2026-12-04 | Un autómata **por cada lexema** (51) con su negado, verificados contra su ER: [11](11-automatas-por-lexema.md). Cada uno con estados propios `q0…` y sumidero `qE`; la numeración global `q0…q148` de [05](05-automatas.md) es solo para el AFD unido. |
| 2026-12-04 | Tabla de símbolos documentada *(propuesta)* en [12](12-tabla-de-simbolos.md): solo identificadores; el léxico llena `nombre`, `token`, `primeraLinea`, `lineas`, `apariciones`; `categoria`, `tipo`, `unidad`, `ubicacion` quedan para el sintáctico/semántico. |
| 2026-12-04 | **Comentarios:** `//` (hasta fin de línea) y `/* */` (varias líneas, **no se anidan**). `/*` sin cerrar → **LEX-007 comentario sin cierre**. |
| 2026-12-04 | **Signo negativo:** lo resuelve el **sintáctico**. El léxico entrega `-` (`OP_ARIT`) y el número por separado, porque `temp < -5C` y `temp-5C` dan los mismos tokens y solo la gramática distingue signo de resta. |
| 2026-12-04 | **Escapes del texto:** solo `\"`, `\\`, `\n`, `\t`. Cualquier otro → **LEX-006 escape inválido** (se ignora el escape y se sigue dentro del texto). |
| 2026-12-04 | **Casos límite** (`10sensor`, `30Celsius`, `30c`, `1.5h`) se quedan como salen de las ER; el sintáctico los detecta. *(Reemplazada el 2026-12-11 por LEX-008.)* |
| 2026-12-04 | **Unidades nuevas:** `LIT_LUZ` = `num frac? lx` (sensor `light`) y `LIT_CO2` = `num ppm` (sensor `co2`, solo enteros). |
| 2026-12-04 | **Catálogo de errores confirmado:** LEX-001 … LEX-007 ([06](06-errores-lexicos.md)). *(LEX-008 se agregó el 2026-12-11.)* |
| 2026-12-04 | **Tabla de símbolos confirmada:** columnas `token` y `lineas` sí; solo identificadores (sin tabla de constantes); la `categoria` la llena el sintáctico. |
| 2026-12-11 | **Cambio en la tabla de símbolos:** ahora entran **todos los lexemas** (reservadas, IDs, literales, operadores, delimitadores), igual que en MatrixCore: **una fila por cada token leído** (con repeticiones) y también los lexemas con error léxico (`existe = No`). Columnas del léxico: `lexema`, `token`, `categoria`, `linea`, `columna`, `existe`. Se quitaron `primeraLinea`, `lineas` y `apariciones`. Lo del sintáctico (declarado como, tipo, ubicación) sigue siendo solo para IDs. |
| 2026-12-11 | **Nuevo error LEX-008 palabra mal formada:** un número no puede llevar pegada una letra, un dígito ni `_` (`1temp`, `10m`, `30c`, `30Celsius`, `1.5h`, `25C3`). Antes se cortaban en número + `ID` y los detectaba el sintáctico; ahora es error **léxico** porque un nombre no puede empezar con dígito. Idea tomada de MatrixCore (valida la palabra completa, error 101 "palabra desconocida o mal formada"). En el AFD: estado nuevo `q157`; `q125`, `q126`, `q149`, `q151`, `q152` ya no retroceden. **Hay que actualizar la diapositiva 12** (`10m` ya no es `10` + `ID m`). |
| 2026-12-04 | **Palabras reservadas sensibles a mayúsculas** (ya no es provisional): `Dome` es `ID`. |
| 2026-12-04 | **Alfabeto Σ confirmado** como está en [04](04-expresiones-regulares.md). |
| 2026-12-04 | Con lo anterior: **54 autómatas por lexema** en [11](11-automatas-por-lexema.md) (se agregan `LIT_LUZ`, `LIT_CO2`, `COMENTARIO_BLOQUE`) y AFD unido con numeración q0–q156 en [05](05-automatas.md). |
| 2026-12-09 | **El proyecto llega hasta el analizador sintáctico.** El semántico y el simulador quedan fuera del alcance. |
| 2026-12-09 | **Gramática del sintáctico** *(propuesta y programada)* en [14](14-analizador-sintactico.md): LL(1), descenso recursivo; precedencia `not` > `and` > `or`; el `-` se junta con el número en `valor`; `LIT_TIEMPO` no se compara; sin `else if`; ubicación obligatoria; declaraciones antes de `every`. Errores SIN-001 … SIN-006 con recuperación en modo pánico. |

## Pendiente de decidir

Nada pendiente para el analizador léxico. Siguiente paso: programarlo en Java (ver [01 §10](01-descripcion-del-lenguaje.md)).

Ya resuelto (2026-12-04): alfabeto Σ, casos límite, signo negativo, escapes, comentarios de bloque, catálogo LEX-001…LEX-007, mayúsculas en reservadas, columnas de la tabla de símbolos, unidades de `light` y `co2`.
