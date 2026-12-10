# 12 · Tabla de símbolos

> **Estado:** diseño **confirmado** el 2026-12-04 ([08](08-decisiones.md)). Programada por completo el 2026-12-07: `nombre`, `token`, `primeraLinea`, `lineas` y `apariciones`.

## 1. Qué es y para qué sirve

La **tabla de símbolos** guarda **cada identificador distinto** que escribe el usuario (nombres de domo, sensores y actuadores) **una sola vez**, junto con información sobre él (sus **atributos**).

- **El léxico** la **crea**: cada vez que acepta un `ID`, lo busca en la tabla; si no está, lo inserta, y si ya está, actualiza sus datos.
- **El sintáctico y el semántico** la **completan y la consultan** después: qué es cada nombre (sensor, actuador…), de qué tipo es y si se usó sin declararlo.

> **Diferencia con la tabla de tokens:** la tabla de tokens tiene **una fila por cada aparición** (si `temp` aparece 2 veces, son 2 filas). La tabla de símbolos tiene **una fila por cada nombre distinto** (`temp` aparece una sola vez, con `apariciones = 2`).

## 2. Qué entra y qué no

| Entra | No entra | Por qué |
|---|---|---|
| Identificadores (`ID`): `Tropical01`, `temp`, `ventilador` | Palabras reservadas (`dome`, `sensor`, `if`…) | Ya están fijas en la tabla de reservadas ([02](02-palabras-reservadas.md)) |
| | Literales (`30C`, `40%`, `@A1`, `"Alerta"`) | Su valor ya viaja en el token. Se decidió **no** hacer tabla de constantes |
| | Operadores, delimitadores, comentarios | No son nombres |

- **Distingue mayúsculas:** `temp` y `Temp` son dos símbolos distintos, igual que en las palabras reservadas.
- **Orden:** los símbolos aparecen en el orden en que se encontraron por primera vez.

## 3. Columnas

### Las llena el analizador léxico (esta etapa)

| Columna | Significado | Ejemplo | ¿Programada? |
|---|---|---|---|
| `#` | Número de símbolo, en orden de aparición | `2` | Se calcula al mostrarla |
| `nombre` | El lexema del identificador | `temp` | ✅ |
| `token` | Siempre `ID` en esta etapa | `ID` | ✅ |
| `primeraLinea` | Línea donde aparece por primera vez | `2` | ✅ |
| `lineas` | Todas las líneas donde aparece | `2, 6` | ✅ |
| `apariciones` | Cuántas veces aparece en total | `2` | ✅ |

### Las llena el sintáctico (`categoria`, `tipo`, `ubicacion`, `lineaDeclaracion`: programadas el 2026-12-09)

Salen de las **declaraciones** de BDL, que siempre tienen la misma forma:

```
dome      <nombre> { … }
sensor    <tipo de sensor>   <nombre> <ubicación> ;
actuator  <tipo de actuador> <nombre> <ubicación> ;
```

| Columna | Significado | Ejemplo |
|---|---|---|
| `categoria` | `domo`, `sensor` o `actuador` | `sensor` |
| `tipo` | Tipo de sensor o actuador | `temperature` |
| `unidad` | Unidad con la que se compara (sale del tipo) | `C` |
| `ubicacion` | Posición física declarada | `@A1` |
| `lineaDeclaracion` | Línea de la declaración | `2` |

**Unidad según el tipo** (la usará el semántico para validar comparaciones):

| Tipo de sensor | Unidad | Ejemplo de comparación válida |
|---|---|---|
| `temperature` | `C` | `temp > 30C` |
| `humidity`, `soil` | `%` | `humedad >= 80.5%` |
| `light` | `lx` (lux) → `LIT_LUZ` | `luz < 500lx` |
| `co2` | `ppm` → `LIT_CO2` | `aire > 800ppm` |

> **¿Por qué no la llena el léxico?** El léxico ve los tokens uno por uno y no "entiende" frases. Saber que en `sensor temperature temp @A1;` el nombre `temp` es un sensor de temperatura es reconocer la **estructura** de la declaración, y eso le toca al sintáctico. **Decidido:** la `categoria` la llena el sintáctico, no el léxico.

## 4. Operaciones

| Operación | Cuándo | Qué hace |
|---|---|---|
| **buscar(nombre)** | Cada vez que el léxico acepta un `ID` | Dice si el nombre ya está en la tabla |
| **insertar(nombre, línea)** | Si no estaba | Crea la fila: `primeraLinea = línea`, `lineas = [línea]`, `apariciones = 1` |
| **actualizar(nombre, línea)** | Si ya estaba | Agrega la línea a `lineas` (si no está repetida) y suma 1 a `apariciones` |

Pseudocódigo (es lo que hace `Lexer.anotarEnTablaDeSimbolos()`):

```
al aceptar un ID con lexema "nombre" en la línea L:
    si nombre es palabra reservada → devolver PR_*  (no entra a la tabla)
    si nombre NO está en la tabla:
        insertar { nombre, token = ID, primeraLinea = L, lineas = [L], apariciones = 1 }
    si nombre YA está:
        si L no está en lineas → agregar L
        apariciones ← apariciones + 1
    devolver ID
```

**Estructura de datos:** una **tabla hash** (`LinkedHashMap<String, Simbolo>` en Java). La búsqueda tarda lo mismo aunque haya muchos símbolos, y `Linked` conserva el orden de aparición para mostrarlos en el IDE.

## 5. Ejemplo completo

Programa de la diapositiva 5 (Invernadero.bdl, versión resumida):

```
 1  dome Tropical01 {
 2      sensor temperature temp @A1;
 3      sensor humidity humedad @A2;
 4      actuator ventilation ventilador @B2;
 5      every 10min {
 6          if (temp > 30C and humedad >= 80.5%) {
 7              activate ventilador -> 5min;
 8          } else {
 9              deactivate ventilador;
10          }
11      }
12  }
```

### Paso a paso (lo que hace el léxico)

| Línea | ID encontrado | ¿Estaba? | Operación | Resultado |
|---|---|---|---|---|
| 1 | `Tropical01` | No | insertar | #1, apariciones 1 |
| 2 | `temp` | No | insertar | #2, apariciones 1 |
| 3 | `humedad` | No | insertar | #3, apariciones 1 |
| 4 | `ventilador` | No | insertar | #4, apariciones 1 |
| 6 | `temp` | Sí | actualizar | líneas 2, 6 · apariciones 2 |
| 6 | `humedad` | Sí | actualizar | líneas 3, 6 · apariciones 2 |
| 7 | `ventilador` | Sí | actualizar | líneas 4, 7 · apariciones 2 |
| 9 | `ventilador` | Sí | actualizar | líneas 4, 7, 9 · apariciones 3 |

### Tabla al terminar el análisis léxico

| # | nombre | token | primeraLinea | lineas | apariciones |
|---|---|---|---|---|---|
| 1 | `Tropical01` | `ID` | 1 | 1 | 1 |
| 2 | `temp` | `ID` | 2 | 2, 6 | 2 |
| 3 | `humedad` | `ID` | 3 | 3, 6 | 2 |
| 4 | `ventilador` | `ID` | 4 | 4, 7, 9 | 3 |

En este programa, la tabla de tokens tiene **8 filas** `ID` y la de símbolos, **4**.

### La misma tabla después del sintáctico

> Programado: el parser devuelve una `Declaracion` por cada nombre declarado ([14](14-analizador-sintactico.md) §4) y el IDE la junta con esta tabla. La columna `unidad` sería del semántico, que queda fuera del alcance.

| # | nombre | categoria | tipo | unidad | ubicacion | lineaDeclaracion |
|---|---|---|---|---|---|---|
| 1 | `Tropical01` | domo | — | — | — | 1 |
| 2 | `temp` | sensor | `temperature` | `C` | `@A1` | 2 |
| 3 | `humedad` | sensor | `humidity` | `%` | `@A2` | 3 |
| 4 | `ventilador` | actuador | `ventilation` | — | `@B2` | 4 |

## 6. Errores relacionados (no son léxicos)

La tabla de símbolos permite detectar después estos errores. **Ninguno es léxico**: el léxico solo la llena.

| Error (etapa futura) | Ejemplo | Cómo se detecta con la tabla |
|---|---|---|
| Uso sin declarar | `activate riego;` sin `actuator … riego …;` | `riego` no tiene `categoria` |
| Declaración duplicada | dos `sensor … temp …;` | `temp` ya tenía `lineaDeclaracion` |
| Categoría incorrecta | `activate temp;` (temp es sensor) | `activate` espera `categoria = actuador` |
| Unidad incompatible | `temp > 40%` | `temp` tiene `unidad = C` y se compara con `%` |

## 7. Dónde está en el código

| Pieza | Archivo | Estado |
|---|---|---|
| Fila de la tabla | `backend/src/main/java/bdl/lexer/Simbolo.java` — record `(nombre, token, primeraLinea, lineas, apariciones)` | ✅ |
| Insertar/actualizar | `Lexer.anotarEnTablaDeSimbolos()` | ✅ |
| Se envía al IDE | `ResultadoLexico.simbolos()` → JSON → `frontend/src/tablas.ts` → `mostrarSimbolos()` | ✅ |
| Prueba | `LexerTest.tablaDeSimbolosCuentaApariciones()` | ✅ |
