# 12 · Tabla de símbolos

> **Estado:** programada. **Cambio del 2026-12-11** ([08](08-decisiones.md)): siguiendo a MatrixCore, la tabla ahora guarda **todo lo que lee el léxico**, cada token en su propia fila y también los lexemas con error. Antes guardaba solo identificadores, sin repetir.

## 1. Qué es y para qué sirve

La **tabla de símbolos** es el registro de **todo lo que leyó el analizador léxico**, en el orden en que aparece en el programa:

- cada token es **una fila** (si `temp` aparece 3 veces, son 3 filas);
- los lexemas que dieron **error léxico** también entran, con `existe = No`.

Quién llena qué:

- **El léxico** la **crea**: por cada lexema que lee agrega una fila con su token, categoría, línea, columna y si existe en BDL.
- **El sintáctico** la **completa** para los identificadores: qué es cada nombre (domo, sensor, actuador), de qué tipo es y su ubicación.

> **Diferencia con la tabla de tokens:** la tabla de tokens tiene solo los tokens **válidos** y es lo que recibe el parser. La tabla de símbolos tiene **también los errores** (columna *Existe símbolo*) y lo que el sintáctico sabe de cada identificador. Es la misma idea que MatrixCore, donde la tabla de símbolos muestra lexema, línea, tipo, estado final y "existe símbolo".

## 2. Qué entra y qué no

| Entra | Ejemplos | Existe |
|---|---|---|
| Palabras reservadas | `dome`, `sensor`, `if` | Sí |
| Identificadores (`ID`) | `Tropical01`, `temp`, `ventilador` | Sí |
| Literales | `30C`, `40%`, `@A1`, `"Alerta"`, `10min` | Sí |
| Operadores | `>`, `>=`, `=`, `->`, `+` | Sí |
| Delimitadores | `{`, `}`, `(`, `)`, `;`, `,` | Sí |
| Lexemas con error léxico | `#` (LEX-001), `!` (LEX-003), `@` (LEX-004), `25.` (LEX-005), `"sin cierre` (LEX-002) | **No** (token `ERROR`) |
| Texto con escape inválido (LEX-006) | `"hola\q"` | **No** (pero conserva su token `LIT_TEXTO`) |

| No entra | Por qué |
|---|---|
| Comentarios y espacios | El léxico los descarta, no son lexemas |
| `EOF` | Es un token artificial, no está escrito en el programa |
| Comentario sin cierre (LEX-007) | Es un comentario, no un lexema (el error sí sale en la pestaña Errores) |

## 3. Columnas

### Las llena el analizador léxico

| Columna | Significado | Ejemplo |
|---|---|---|
| `#` | Número de fila, en orden de aparición | `2` |
| `lexema` | El texto tal cual | `temp` |
| `token` | El tipo de token, o `ERROR` | `ID`, `PR_SENSOR`, `LIT_TEMP`, `ERROR` |
| `categoria` | Grupo del token, o `ERROR` | `IDENTIFICADOR`, `LITERAL`, `ERROR` |
| `linea` | Línea donde está | `2` |
| `columna` | Columna donde empieza | `25` |
| `existe` | `Sí` si es un símbolo válido de BDL; `No` si dio error léxico | `Sí` |

### Las llena el sintáctico, solo para identificadores (programadas el 2026-12-09)

Salen de las **declaraciones** de BDL, que siempre tienen la misma forma:

```
dome      <nombre> { … }
sensor    <tipo de sensor>   <nombre> <ubicación> ;
actuator  <tipo de actuador> <nombre> <ubicación> ;
```

| Columna en el IDE | Significado | Ejemplo |
|---|---|---|
| **Declarado como** | `domo`, `sensor` o `actuador` | `sensor` |
| **Tipo** | Tipo de sensor o actuador | `temperature` |
| **Ubicación** | Posición física declarada | `@A1` |

Cada fila de un `ID` se junta con su declaración por el nombre: si `temp` aparece 3 veces, las 3 filas dicen "sensor · temperature · @A1".

**Unidad según el tipo** (la usaría el semántico para validar comparaciones; queda fuera del alcance):

| Tipo de sensor | Unidad | Ejemplo de comparación válida |
|---|---|---|
| `temperature` | `C` | `temp > 30C` |
| `humidity`, `soil` | `%` | `humedad >= 80.5%` |
| `light` | `lx` (lux) → `LIT_LUZ` | `luz < 500lx` |
| `co2` | `ppm` → `LIT_CO2` | `aire > 800ppm` |

> **¿Por qué no lo llena el léxico?** El léxico ve los tokens uno por uno y no "entiende" frases. Saber que en `sensor temperature temp @A1;` el nombre `temp` es un sensor de temperatura es reconocer la **estructura** de la declaración, y eso le toca al sintáctico.

## 4. Cómo se llena

En `Lexer.analizar()`, en cada vuelta del ciclo:

```
guardar dónde empieza el lexema (posición, línea, columna)
guardar cuántos errores había
token ← siguienteToken()
existe ← (no se agregó ningún error mientras se leía)

si token no es null:
    agregar fila { token.lexema, token.tipo, token.categoria, línea, columna, existe }
si token es null (error léxico):
    agregar fila { texto que se leyó mal, "ERROR", "ERROR", línea, columna, existe = No }
```

**Estructura de datos:** una **lista** (`ArrayList<Simbolo>` en Java), porque se guarda todo en orden, con repeticiones.

## 5. Ejemplo completo

```
 1  dome D {
 2      sensor temperature temp @A1;
 3      if (temp > 30C) { activate # riego; }
 4  }
```

| # | Lexema | Token | Categoría | Lín | Col | Existe | Declarado como | Tipo | Ubicación |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `dome` | `PR_DOME` | PALABRA_RESERVADA | 1 | 1 | Sí | | | |
| 2 | `D` | `ID` | IDENTIFICADOR | 1 | 6 | Sí | domo | | |
| 3 | `{` | `LLAVE_A` | DELIMITADOR | 1 | 8 | Sí | | | |
| 4 | `sensor` | `PR_SENSOR` | PALABRA_RESERVADA | 2 | 5 | Sí | | | |
| 5 | `temperature` | `PR_TEMPERATURE` | PALABRA_RESERVADA | 2 | 12 | Sí | | | |
| 6 | `temp` | `ID` | IDENTIFICADOR | 2 | 24 | Sí | sensor | temperature | @A1 |
| 7 | `@A1` | `LIT_UBICACION` | LITERAL | 2 | 29 | Sí | | | |
| 8 | `;` | `PUNTO_COMA` | DELIMITADOR | 2 | 32 | Sí | | | |
| 9 | `if` | `PR_IF` | PALABRA_RESERVADA | 3 | 5 | Sí | | | |
| 10 | `(` | `PAREN_A` | DELIMITADOR | 3 | 8 | Sí | | | |
| 11 | `temp` | `ID` | IDENTIFICADOR | 3 | 9 | Sí | sensor | temperature | @A1 |
| 12 | `>` | `OP_REL` | OPERADOR | 3 | 14 | Sí | | | |
| 13 | `30C` | `LIT_TEMP` | LITERAL | 3 | 16 | Sí | | | |
| 14 | `)` | `PAREN_C` | DELIMITADOR | 3 | 19 | Sí | | | |
| 15 | `{` | `LLAVE_A` | DELIMITADOR | 3 | 21 | Sí | | | |
| 16 | `activate` | `PR_ACTIVATE` | PALABRA_RESERVADA | 3 | 23 | Sí | | | |
| 17 | `#` | `ERROR` | ERROR | 3 | 32 | **No** | | | |
| 18 | `riego` | `ID` | IDENTIFICADOR | 3 | 34 | Sí | | | |
| 19 | `;` | `PUNTO_COMA` | DELIMITADOR | 3 | 39 | Sí | | | |
| 20 | `}` | `LLAVE_C` | DELIMITADOR | 3 | 41 | Sí | | | |
| 21 | `}` | `LLAVE_C` | DELIMITADOR | 4 | 1 | Sí | | | |

- `temp` sale **2 veces** (filas 6 y 11) y las dos tienen sus datos de declaración.
- `#` no existe en BDL: sale con `Existe = No`, y en la pestaña Errores aparece el `LEX-001`.
- `riego` no está declarado, por eso *Declarado como* queda vacío (detectarlo como error sería del semántico).

## 6. Errores relacionados (no son léxicos)

La tabla permite detectar después estos errores. **Ninguno es léxico** y quedan fuera del alcance (el proyecto termina en el sintáctico).

| Error (etapa futura) | Ejemplo | Cómo se detecta con la tabla |
|---|---|---|
| Uso sin declarar | `activate riego;` sin `actuator … riego …;` | La fila de `riego` no tiene *Declarado como* |
| Declaración duplicada | dos `sensor … temp …;` | `temp` tiene dos declaraciones |
| Categoría incorrecta | `activate temp;` (temp es sensor) | `activate` espera *Declarado como* = actuador |
| Unidad incompatible | `temp > 40%` | `temp` es `temperature` (unidad `C`) y se compara con `%` |

## 7. Dónde está en el código

| Pieza | Archivo | Estado |
|---|---|---|
| Fila de la tabla | `backend/src/main/java/bdl/lexer/Simbolo.java`: record `(lexema, token, categoria, linea, columna, existe)` | ✅ |
| Se llena | `Lexer.analizar()` → `anotarEnTablaDeSimbolos(...)` por cada lexema leído, válido o con error | ✅ |
| Datos del sintáctico | `bdl/parser/Declaracion.java` | ✅ |
| Se envía al IDE | `ResultadoLexico.simbolos()` → JSON → `frontend/src/tablas.ts` → `mostrarSimbolos()` | ✅ |
| Pruebas | `LexerTest.tablaDeSimbolos()`, `todosLosTokensEntranALaTablaDeSimbolos()`, `losErroresTambienEntranALaTablaDeSimbolos()` | ✅ |
