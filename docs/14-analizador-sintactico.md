# 14 · Analizador sintáctico

> **Estado:** gramática propuesta el 2026-12-09 y **programada** en `backend/src/main/java/bdl/parser/Parser.java`. 30 pruebas en `ParserTest.java`, todas pasan. El árbol de derivación se agregó el 2026-12-10 (§4).
> **Alcance:** el proyecto llega **hasta esta fase**. El análisis semántico y el simulador no se hacen (ver §8).

## 1. Qué hace

El léxico revisa que cada **palabra** esté bien escrita. El sintáctico revisa que las palabras vengan **en el orden correcto**, igual que la gramática de un idioma: "el perro come" está bien, "come el perro el" no.

```
sensor temperature temp @A1;      ✔  sensor + tipo + nombre + ubicación + ;
sensor temp temperature @A1;      ✘  SIN-002: después de sensor va el tipo, y llegó 'temp'
```

| | Entra | Sale |
|---|---|---|
| **Léxico** (doc 03–06) | el texto del programa | lista de tokens |
| **Sintáctico** (este doc) | la lista de tokens | **árbol sintáctico (AST)** + **árbol de derivación** + errores sintácticos + datos de cada declaración |

## 2. La gramática

Se escribe en **BNF extendida**. Cómo leerla:

| Símbolo | Significa | Ejemplo |
|---|---|---|
| `→` | "se forma con" | `every → every LIT_TIEMPO bloque` |
| `\|` | "o" (otra forma posible) | `tipoActuador → irrigation \| ventilation \| lighting` |
| `X*` | X se repite 0 o más veces | `instruccion*`: ninguna, una o muchas |
| `{ X }` | lo mismo que `X*` (se usa en condiciones) | `{ or termino }` |
| `[ X ]` | X es opcional | `[ else bloque ]` |
| `minúsculas` | otra regla (no terminal) | `condicion` |
| `MAYÚSCULAS` o palabra BDL | un token (terminal) | `ID`, `LIT_TIEMPO`, `sensor`, `;` |

```
programa      → dome ID { declaracion* every* } EOF

declaracion   → sensor   tipoSensor   ID LIT_UBICACION ;
              | actuator tipoActuador ID LIT_UBICACION ;
tipoSensor    → temperature | humidity | soil | light | co2
tipoActuador  → irrigation | ventilation | lighting

every         → every LIT_TIEMPO bloque
bloque        → { instruccion* }

instruccion   → if ( condicion ) bloque [ else bloque ]
              | activate ID [ -> LIT_TIEMPO ] ;
              | deactivate ID ;
              | alert LIT_TEXTO ;
              | log   LIT_TEXTO ;

condicion     → termino  { or  termino }
termino       → factor   { and factor }
factor        → not factor | ( condicion ) | true | false | comparacion
comparacion   → valor OP_REL valor
valor         → ID | [ - ] numero
numero        → LIT_ENTERO | LIT_REAL | LIT_TEMP | LIT_HUMEDAD | LIT_LUZ | LIT_CO2
```

### Qué dice cada regla, en palabras

| Regla | En palabras | Ejemplo válido |
|---|---|---|
| `programa` | Todo programa es **un** dome con nombre y llaves. Dentro van primero las declaraciones y después los bloques `every`. Después de la `}` final no va nada. | `dome Tropical01 { … }` |
| `declaracion` | Un sensor o actuador lleva su tipo, su nombre, su ubicación y `;`. | `actuator irrigation riego @B1;` |
| `tipoSensor` / `tipoActuador` | Los tipos válidos de cada uno. Un sensor no puede ser `irrigation`. | `soil`, `lighting` |
| `every` | Un bloque que se repite cada cierto tiempo. | `every 10min { … }` |
| `bloque` | Llaves con cero o más instrucciones. | `{ log "ok"; }` |
| `instruccion` | Las 5 instrucciones de BDL. El `else` y la duración `-> 5min` son opcionales. | `activate riego -> 2min;` |
| `condicion` | Una o varias condiciones unidas con `or`. | `a > 1 or b > 2` |
| `termino` | Una o varias condiciones unidas con `and`. | `a > 1 and b > 2` |
| `factor` | Lo más pequeño: un `not`, algo entre paréntesis, `true`, `false` o una comparación. | `not (luz >= 500lx)` |
| `comparacion` | Dos valores con un operador relacional en medio. | `temp > 30C` |
| `valor` | Un nombre o un número (que puede llevar `-` delante). | `temp`, `-5C` |

### Decisiones de esta gramática

1. **Precedencia `not` > `and` > `or`.** Sale sola del orden de las reglas: `condicion` llama a `termino`, que llama a `factor`. Lo que está más abajo se agrupa primero.
   `a > 1 or b > 2 and c > 3` se lee `a > 1 or (b > 2 and c > 3)`.
2. **El signo negativo se resuelve aquí** (decisión del 2026-12-04, doc 08). El léxico entrega `-` y `5C` por separado, y la regla `valor → [ - ] numero` los junta en `-5C`.
3. **`LIT_TIEMPO` no se compara.** El tiempo solo va en `every 10min` y en `-> 5min`. `temp > 5min` es SIN-004.
4. **`=`, `+`, `*`, `/` y `,` no aparecen en ninguna regla.** BDL no tiene variables ni cuentas. Si aparecen en el programa, son error sintáctico (SIN-003 o SIN-001).
5. **No hay `else if`.** Para eso se pone un `if` dentro del bloque del `else`.
6. **La ubicación es obligatoria** en sensores y actuadores.

### Por qué es LL(1)

Para decidir qué regla usar, al parser le basta mirar **un solo token**: el actual. Cada alternativa empieza con un token distinto (su conjunto **PRIMERO**):

| Regla | Alternativa | PRIMERO (token con el que empieza) |
|---|---|---|
| `declaracion` | sensor… / actuator… | `sensor` / `actuator` |
| `instruccion` | if / activate / deactivate / alert / log | cada una su palabra reservada |
| `factor` | not / ( / true / false / comparacion | `not` / `(` / `true` / `false` / `ID`, `-` o un número |
| `valor` | ID / [-] numero | `ID` / `-` o un número |

Ningún token se repite entre alternativas de la misma regla. Por eso nunca hay que "adivinar" ni regresar.

## 3. Cómo está programado: descenso recursivo

**Cada regla de la gramática es un método de Java con el mismo nombre.** Cuando una regla usa otra regla, el método llama al otro método.

| Regla | Método en `Parser.java` | Qué hace |
|---|---|---|
| `programa` | `analizar()` | Llama a `dome()` y revisa que después no haya nada (SIN-005) |
| `programa` (el dome) | `dome()` | Lee `dome ID {`, luego un ciclo de declaraciones y `every`, luego `}` |
| `declaracion` | `declaracion()` | Lee `sensor/actuator tipo ID @ubicación ;` y anota la declaración |
| `every` | `every()` | Lee `every LIT_TIEMPO` y llama a `bloque()` |
| `bloque` | `bloque(padre)` | Lee `{`, un ciclo de `instruccion()`, y `}` |
| `instruccion` | `instruccion()` | Mira el token actual y llama a `si()`, `activar()`, `desactivar()` o `mensaje()` |
| `if …` | `si()` | `if` es palabra reservada de Java, por eso se llama `si` |
| `activate …` | `activar()` | La flecha `->` y el tiempo solo se leen si viene la flecha |
| `deactivate …` | `desactivar()` | |
| `alert/log …` | `mensaje()` | Las dos tienen la misma forma |
| `condicion` | `condicion()` | `termino()` y, mientras venga `or`, otro `termino()` |
| `termino` | `termino()` | `factor()` y, mientras venga `and`, otro `factor()` |
| `factor` | `factor()` | Decide por el token actual: `not`, `(`, `true/false` o comparación |
| `comparacion` | `comparacion()` | `valor()`, el operador, `valor()` |
| `valor` | `valor()` | Un `ID`, o un número con `-` opcional |

**Ayudantes** (la "caja de herramientas" del parser):

| Método | Para qué |
|---|---|
| `actual()` | Devuelve el token que toca revisar |
| `es(TIPO)` | ¿El token actual es de ese tipo? |
| `avanzar()` | Pasa al siguiente token y devuelve el que estaba |
| `esperar(TIPO, "qué se esperaba")` | Si el token es el esperado, avanza. Si no, reporta **SIN-001** y abandona la regla |

### Recorrido paso a paso: `sensor temperature temp @A1;`

| Paso | Método | Token actual | Qué pasa |
|---|---|---|---|
| 1 | `dome()` (ciclo del cuerpo) | `sensor` | Es `sensor` → llama a `declaracion()` |
| 2 | `declaracion()` | `sensor` | `avanzar()`: se guarda que es sensor |
| 3 | `declaracion()` | `temperature` | ¿Es tipo de sensor? Sí → `avanzar()` |
| 4 | `declaracion()` | `temp` | `esperar(ID)` ✔ |
| 5 | `declaracion()` | `@A1` | `esperar(LIT_UBICACION)` ✔ → se anota la declaración |
| 6 | `declaracion()` | `;` | `esperar(PUNTO_COMA)` ✔ |
| 7 | `declaracion()` | — | Arma el nodo `sensor temp` con hijos `tipo` y `ubicación`, y lo regresa a `dome()` |

## 4. El árbol sintáctico

El parser no devuelve una lista: devuelve un **árbol**, porque un programa tiene partes dentro de otras partes. Este es el árbol del programa de ejemplo del IDE (pestaña **Árbol**):

```
programa
└─ dome Tropical01
   ├─ sensor temp
   │  ├─ tipo temperature
   │  └─ ubicación @A1
   ├─ sensor humedad
   │  ├─ tipo humidity
   │  └─ ubicación @A2
   ├─ actuator ventilador
   │  ├─ tipo ventilation
   │  └─ ubicación @B2
   └─ every 10min
      └─ if
         ├─ condición
         │  └─ and
         │     ├─ comparación >
         │     │  ├─ ID temp
         │     │  └─ LIT_TEMP 30C
         │     └─ comparación >=
         │        ├─ ID humedad
         │        └─ LIT_HUMEDAD 80.5%
         ├─ entonces
         │  ├─ activate ventilador
         │  │  └─ duración 5min
         │  └─ alert "Temperatura elevada"
         └─ sino
            └─ deactivate ventilador
```

- Cada nodo tiene un **tipo** (azul en el IDE) y un **valor** (verde): `sensor temp`, `comparación >`.
- Los paréntesis, las llaves y los `;` **no** aparecen: ya hicieron su trabajo (decir dónde empieza y termina cada cosa), y la forma del árbol ya lo muestra.
- El `and` queda **arriba** de las dos comparaciones porque se evalúa al final, con sus resultados.
- Al dar clic en un nodo del IDE, el cursor va a su línea.

En Java cada nodo es un `Nodo(tipo, valor, linea, columna, hijos)` (`Nodo.java`).

Este árbol es un **AST** (árbol sintáctico *abstracto*): guarda solo lo que importa para entender el programa.

### El árbol de derivación (pestaña **Derivación**)

El parser construye un **segundo árbol** al mismo tiempo. Muestra **qué regla de la gramática se usó** para reconocer cada parte del programa:

- los nodos de adentro son **reglas** (no terminales): `declaracion`, `tipoSensor`, `bloque`, `factor`…
- las hojas son **todos los tokens**, en orden, incluidos `;`, `{`, `}`, `(`, `)` y el `EOF` final.

Árbol de derivación de `dome D { sensor temperature temp @A1; }`:

```
programa
├─ PR_DOME dome
├─ ID D
├─ LLAVE_A {
├─ declaracion
│  ├─ PR_SENSOR sensor
│  ├─ tipoSensor
│  │  └─ PR_TEMPERATURE temperature
│  ├─ ID temp
│  ├─ LIT_UBICACION @A1
│  └─ PUNTO_COMA ;
├─ LLAVE_C }
└─ EOF
```

Para comparar, el AST del mismo programa es solo `programa → dome D → sensor temp → tipo temperature, ubicación @A1`.

| | AST (pestaña Árbol) | Árbol de derivación (pestaña Derivación) |
|---|---|---|
| Nodos de adentro | Lo que significa: `sensor temp`, `if`, `comparación >` | Las reglas de la gramática: `declaracion`, `instruccion`, `comparacion` |
| Hojas | Solo los datos: nombres, números, textos | **Todos** los tokens, en orden |
| `;` `{` `}` `(` `)` | No aparecen | Sí aparecen |
| Para qué sirve | Para las fases siguientes (un semántico trabajaría sobre él) | Para **demostrar** que el programa se puede generar con la gramática |
| Con errores sintácticos | Se muestra lo que se pudo leer | **No se muestra**: el programa no se pudo derivar |

**Para qué sirve el árbol de derivación:**

1. **Demuestra que el programa pertenece al lenguaje.** Si las hojas, leídas de izquierda a derecha, son exactamente los tokens del programa, la gramática lo genera. La prueba `lasHojasDelArbolDeDerivacionSonTodosLosTokens` revisa esto con `ejemplos/Invernadero.bdl`.
2. **Muestra la precedencia.** En `temp > 30C and humedad >= 80.5%` se ve la cadena `condicion → termino → factor and factor`: el `and` vive en `termino`, un nivel más abajo que el `or`.
3. **Muestra qué método del parser trabajó.** Cada regla del árbol es una llamada a su método en `Parser.java`.

**Cómo se arma en el código.** Con una **pila de reglas abiertas** y tres ayudantes:

| Ayudante | Cuándo se usa | Qué hace |
|---|---|---|
| `abrir("regla")` | Al empezar un método (`declaracion()`, `factor()`…) | Crea el nodo de la regla, lo cuelga de la regla de arriba de la pila y lo pone arriba |
| `avanzar()` | Cada vez que se acepta un token | Cuelga el token como **hoja** de la regla de arriba de la pila |
| `cerrar()` | Al terminar el método | Quita la regla de arriba de la pila |

Si hay un error, el `throw` se salta los `cerrar()` y la pila queda desordenada. No importa, porque con errores el árbol de derivación no se entrega (`derivacion` es `null` en el JSON).

**Detalle de la gramática extendida.** Como la gramática usa `*`, `{ }` y `[ ]`, las repeticiones aparecen como **hermanos** (tres `declaracion` seguidas bajo `programa`), y una parte opcional que no viene (el `else`, la duración `-> 5min`) simplemente no aparece. Por eso no hay nodos ε (vacío).

### Lo que el sintáctico agrega a la tabla de símbolos

Cada declaración se guarda como `Declaracion(nombre, categoria, tipo, ubicacion, linea)`. El IDE la junta con la tabla de símbolos del léxico por el nombre, y así se llenan las columnas que el léxico no podía saber (doc 12 §3):

| Identificador | Token | Categoría | Tipo | Ubicación |
|---|---|---|---|---|
| `Tropical01` | `ID` | domo | | |
| `temp` | `ID` | sensor | temperature | @A1 |
| `ventilador` | `ID` | actuador | ventilation | @B2 |

## 5. Errores sintácticos

Formato del mensaje: `Error sintáctico: Se esperaba <qué> y llegó <qué llegó>`. La línea y columna son las del token donde se notó el error.

| Código | Cuándo pasa | Ejemplo | Mensaje (resumido) | Qué hace después |
|---|---|---|---|---|
| **SIN-001** | Falta un símbolo que la regla pide: `;`, `{`, `}`, `(`, `)`, un nombre, una ubicación, un tiempo, un texto, `dome` | `sensor temperature temp @A1` *(sin `;`)* | Se esperaba ';' al final de la declaración y llegó 'sensor' | Modo pánico (§6) |
| **SIN-002** | El tipo no corresponde a un sensor o a un actuador | `sensor irrigation riego @A1;` | Se esperaba un tipo de sensor (temperature, humidity, soil, light o co2) y llegó 'irrigation' | Modo pánico |
| **SIN-003** | Algo que no puede empezar una instrucción: `=`, un número, una acción fuera de `every`, un `else` sin `if` | `temp = 5;` | Se esperaba una instrucción (if, activate, deactivate, alert o log) y llegó 'temp' | Se salta ese token y sigue en modo pánico |
| **SIN-004** | La condición del `if` está mal formada: sin operador, sin valor, `-` sin número, o un tiempo | `if (temp > ) { … }` | Se esperaba un sensor o un número en la comparación y llegó ')' | Salta hasta la `{` del if y **sí** revisa el bloque |
| **SIN-005** | Hay algo después de la `}` que cierra el dome | `dome D { } sensor` | Ya se cerró el dome: no debe haber nada después, y llegó 'sensor' | Termina |
| **SIN-006** | Una declaración aparece después de un `every` | `every 1min { } sensor …;` | Las declaraciones de sensor y actuator van antes de los bloques every | Reporta, pero **sí** revisa la declaración |

**Casos límite (`10sensor`, `30c`, `1.5h`, `1temp`).** Hasta el 2026-12-10 el léxico los cortaba en número + `ID` y el error lo daba el sintáctico. Desde el 2026-12-11 los detecta el **léxico** como **LEX-008** palabra mal formada ([06](06-errores-lexicos.md)): la palabra se descarta y el parser ya no la recibe.

## 6. Recuperación de errores: modo pánico

El parser **no se detiene** en el primer error, para mostrar todos en una sola pasada. Cuando encuentra uno:

1. **Lo anota** con su línea y columna.
2. **Abandona la instrucción** que estaba leyendo. En Java lanza `ErrorDeSintaxis` con `throw`. Ese aviso "sube" hasta el ciclo que está leyendo instrucciones (en `dome()` o `bloque()`), donde un `catch` lo atrapa.
3. **Se salta tokens hasta un punto seguro** (método `sincronizar()`):
   - un `;` → se lo come y para: ahí terminaba la instrucción mala;
   - una `}` → para sin comérsela: la necesita el bloque para cerrarse;
   - una palabra que empieza instrucción (`sensor`, `actuator`, `every`, `if`, `activate`, `deactivate`, `alert`, `log`) → para.
4. Sigue con la siguiente instrucción.

Así sale **un error por instrucción**, y no una lluvia de errores por uno solo.

Ejemplo con 4 errores (está en la prueba `encuentraVariosErroresEnUnaPasada`):

```
dome D {
    sensor temperature temp @A1        ← SIN-001: falta ';' (se nota en el 'sensor' de abajo)
    sensor agua a @A2;                 ← SIN-002: 'agua' no es tipo de sensor
    every 1min {
        activate;                      ← SIN-001: falta el nombre del actuador
        if (temp > ) { log "x"; }      ← SIN-004: falta el valor
        log "fin";                     ✔ se revisa normal
    }
}
```

**Dos casos especiales para no perder bloques:**
- Si la **cabecera** de un `dome`, `every` o `if` está mal (falta el tiempo, la condición está rota…), se salta solo hasta su `{` y el bloque **sí se revisa** (`saltarHastaLlaveAbierta()`).
- Si falta la **`}` final** de un bloque, se reporta SIN-001, pero el bloque se queda en el árbol (`cerrarBloque()`).

## 7. Dónde está en el código

| Archivo | Qué es |
|---|---|
| `backend/src/main/java/bdl/parser/Parser.java` | El analizador: un método por regla, más la recuperación |
| `backend/src/main/java/bdl/parser/Nodo.java` | Un nodo del árbol |
| `backend/src/main/java/bdl/parser/ErrorSintactico.java` | Un error (código, mensaje, línea, columna) |
| `backend/src/main/java/bdl/parser/Declaracion.java` | Datos de una declaración, para la tabla de símbolos |
| `backend/src/main/java/bdl/parser/ResultadoSintactico.java` | Lo que devuelve: árbol + errores + declaraciones |
| `backend/src/main/java/bdl/api/Servidor.java` | `POST /api/analizar`: corre el léxico y luego el sintáctico |
| `backend/src/test/java/bdl/parser/ParserTest.java` | 30 pruebas |
| `frontend/src/tablas.ts` → `mostrarArbol()`, `mostrarDerivacion()` | Dibujan el AST en la pestaña **Árbol** y el árbol de derivación en la pestaña **Derivación** |

Cómo probarlo: [13](13-como-probar.md) §6.4 y §6.5.

## 8. Lo que el sintáctico **no** revisa (fuera del alcance)

Revisar el **sentido** del programa le toca al análisis semántico, que no forma parte de este proyecto. Estos programas son **sintácticamente correctos** y no dan error:

| Programa | Por qué el sintáctico lo acepta | Lo detectaría un semántico |
|---|---|---|
| `if (temp > 30%)` | Tiene la forma `valor OP_REL valor` | `temp` es de temperatura y `30%` es humedad |
| `activate fantasma;` | Tiene la forma `activate ID ;` | `fantasma` no está declarado |
| `activate temp;` | Tiene la forma `activate ID ;` | `temp` es un sensor, no un actuador |
| Dos sensores llamados `temp` | Cada declaración está bien formada | Nombre repetido |
