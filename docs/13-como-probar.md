# 13 · Cómo probar el compilador (léxico y sintáctico)

> **Para qué sirve esta guía:** para que cualquiera del equipo pueda comprobar que el lexer hace lo que dicen los autómatas y que el parser hace lo que dice la gramática, **antes de exponer** o **después de cambiar algo**.
> **Regla:** cada vez que se agregue un autómata, un token, una regla de la gramática o un error, se actualiza esta guía (sección 6 y el historial de la sección 8).

## 1. Qué está programado hoy

Todo lo especificado en [03](03-tabla-de-tokens.md)–[06](06-errores-lexicos.md) y [12](12-tabla-de-simbolos.md):

- 23 palabras reservadas e identificadores.
- Tabla de símbolos con **todo** lo que lee el léxico: cada token en una fila y los lexemas con error (`Existe = No`).
- 9 literales: entero, real, temperatura, humedad, tiempo, luz, CO₂, ubicación y texto.
- Operadores, delimitadores y comentarios `//` y `/* */`.
- Los 8 errores léxicos, LEX-001 … LEX-008.

Y todo lo de [14](14-analizador-sintactico.md) (analizador sintáctico):

- La gramática completa: dome, declaraciones, `every`, las 5 instrucciones y las condiciones con `and`, `or`, `not` y paréntesis.
- El árbol sintáctico (pestaña **Árbol** del IDE) y el árbol de derivación (pestaña **Derivación**).
- Categoría, tipo y ubicación de cada declaración en la tabla de símbolos.
- Los 6 errores sintácticos, SIN-001 … SIN-006, con recuperación en modo pánico.

Hay **3 formas de probarlo**. Las 3 usan el mismo `Lexer.java` y `Parser.java`.

| Forma | Para qué | Cuándo usarla |
|---|---|---|
| **A. Pruebas automáticas** (`mvn test`) | Revisa en segundos los ejemplos de los docs 04, 05, 06 y 14 (59 pruebas: 29 del léxico y 30 del sintáctico) | Siempre, después de cambiar cualquier cosa del backend |
| **B. En el IDE** (navegador) | Ver tokens, símbolos, árbol y errores con colores | Para la demo y para probar a mano un caso nuevo |
| **C. Directo a la API** | Ver el JSON que manda el backend | Si el IDE muestra algo raro y hay que saber si el problema es del backend o del frontend |

### Requisitos (una sola vez)

- **Java 21 o mayor** y **Maven**: `java -version` y `mvn -version` deben responder.
- **Node.js**, solo para el IDE: `node -v`.
- La primera vez, instalar las dependencias del IDE:

```powershell
npm --prefix frontend install
```

---

## 2. Forma A · Pruebas automáticas

**Qué es:** los archivos [`LexerTest.java`](../backend/src/test/java/bdl/lexer/LexerTest.java) y [`ParserTest.java`](../backend/src/test/java/bdl/parser/ParserTest.java) tienen métodos `@Test`. Cada uno le da un código al compilador y compara lo que sale contra lo que dicen los autómatas o la gramática. Si el código deja de coincidir con la documentación, la prueba **falla** y dice en cuál caso.

**Cómo correrlas** (desde la carpeta `BioDome`):

```powershell
mvn -f backend/pom.xml test
```

**Cómo leer el resultado:**

| Ves | Significa |
|---|---|
| `Tests run: 29` (LexerTest) y `Tests run: 30` (ParserTest), `Failures: 0, Errors: 0` y `BUILD SUCCESS` | ✅ Todo coincide con los autómatas y la gramática |
| `Failures: 1` y `expected: <[LEX-005]> but was: <[]>` | ❌ Ese caso esperaba el error LEX-005 y el lexer no lo dio. El nombre del método dice qué parte revisar |
| `COMPILATION ERROR` | El código Java no compila: hay un error de escritura antes de llegar a las pruebas |

**Correr una sola prueba** (más rápido mientras se arregla algo):

```powershell
mvn -f backend/pom.xml test "-Dtest=LexerTest#lex005LiteralRealIncompleto"
```

```powershell
mvn -f backend/pom.xml test "-Dtest=ParserTest"
```

**Cómo están organizadas:** hay un bloque por autómata y **una prueba por cada error** (`lex001…` a `lex007…`). La prueba `ejemploCompletoDelDoc06` revisa el programa de [06](06-errores-lexicos.md#ejemplo-completo), con su línea y columna exactas.

En `ParserTest.java` hay un bloque por regla de la gramática, **una prueba por cada error** (`sin001…` a `sin006…`) y pruebas de recuperación. Para comparar árboles usa `forma()`, que escribe el árbol en una línea: `comparación >(ID temp, LIT_TEMP 30C)` = un nodo `comparación >` con dos hijos.

---

## 3. Forma B · En el IDE

**Qué es:** la página donde se escribe código BDL y se ven las tablas. Necesita **dos** programas corriendo, cada uno en su propia terminal.

```powershell
mvn -f backend/pom.xml -q compile exec:java
```

```powershell
npm --prefix frontend run dev
```

Abrir **http://localhost:5173**. Al abrir ya analiza un programa de ejemplo. Para probar algo, se escribe en el editor y se pulsa **Analizar** (o `Ctrl + Enter`).

| Pestaña | Qué muestra | Qué revisar |
|---|---|---|
| **Tokens** | Cada lexema con su token, categoría, línea y columna | Que cada lexema tenga el token esperado. Al dar clic en una fila, el cursor va a esa posición |
| **Símbolos** | Cada lexema leído, en orden: token, categoría, línea, columna, existe símbolo, declarado como, tipo, ubicación | Que salga cada token (también repetidos), que los errores salgan con *Existe = No* en rojo, que no aparezcan comentarios ni `EOF` y que cada sensor/actuador tenga su tipo y ubicación |
| **Árbol** | El árbol sintáctico, un renglón por nodo | Que la forma coincida con el programa (qué está dentro de qué). Al dar clic en un nodo, va a su línea |
| **Errores** | Código, mensaje, línea y columna de las **dos** fases. `LEX-…` en ámbar, `SIN-…` en rojo | Que salga el código correcto en la posición correcta. Al dar clic, va a esa línea |
| **Palabras reservadas** | Las 23 palabras | Que estén las 23 |

**Colores del editor** (mientras se escribe, `resaltado.ts`): morado en negritas = palabra reservada · verde claro = número con unidad · ámbar = ubicación · naranja = texto · verde en cursiva = comentario. Las palabras reservadas llegan del backend: si el backend no está corriendo, no se pintan. Los colores **no** revisan errores; eso lo hace Analizar.

**Colores de la categoría** (pestaña Tokens): azul = palabra reservada · verde = identificador · ámbar = literal · morado = operador · gris = delimitador.

> Si arriba dice **"No se pudo conectar con el backend"**, falta arrancar el primer comando (Java), o todavía está compilando: espera unos segundos y pulsa Analizar otra vez.

---

## 4. Forma C · Directo a la API

**Qué es:** pedirle el análisis al backend sin el navegador. Sirve para saber si un problema viene del backend (Java) o del IDE. Con el backend corriendo:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:7070/api/lex -ContentType 'application/json' -Body '{"codigo":"temp > 25.C"}' | ConvertTo-Json -Depth 5
```

Devuelve `tokens`, `errores` y `simbolos`. En este ejemplo debe aparecer un error `LEX-005`.

Para el léxico **y** el sintáctico juntos (lo que usa el IDE):

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:7070/api/analizar -ContentType 'application/json' -Body '{"codigo":"dome D { sensor temperature t @A1 }"}' | ConvertTo-Json -Depth 20
```

Devuelve `lexico` (lo mismo de arriba) y `sintactico` (`arbol`, `errores`, `declaraciones`). En este ejemplo debe aparecer un `SIN-001`: falta el `;`.

---

## 5. Programas de prueba listos para pegar en el IDE

### 5.1 Sin errores (debe dar **0 errores léxicos y 0 sintácticos**)

```
// Domo tropical
dome Tropical01 {
    sensor temperature temp @A1;
    sensor light luminosidad @A4;
    sensor co2 dioxido @A5;
    actuator ventilation ventilador @B2;

    /* cada 10 minutos
       revisa todo */
    every 10min {
        if (temp > 30C and luminosidad < 500lx) {
            activate ventilador -> 5min;
            alert "Calor: \"revisar\"\n";
        }
        if (dioxido != 400ppm) {
            log "CO2 fuera de rango";
        }
    }
}
```

Qué revisar: `30C` sale como `LIT_TEMP`, `500lx` como `LIT_LUZ`, `400ppm` como `LIT_CO2`, `10min` y `5min` como `LIT_TIEMPO`. Los dos comentarios **no** aparecen en Tokens. El texto con `\"` y `\n` es un solo `LIT_TEXTO`. En **Árbol**: un `dome` con 4 declaraciones y un `every` con dos `if`. En **Símbolos**: `temp`, `luminosidad` y `dioxido` son sensores y `ventilador` es actuador (columna *Declarado como*); `30C`, `500lx`, `;`, `{`… también salen, cada vez que aparecen.

### 5.2 Un error léxico de cada tipo (debe dar **8 errores léxicos + 1 sintáctico**)

Es el ejemplo de [06](06-errores-lexicos.md#ejemplo-completo):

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

Resultado esperado en la pestaña **Errores**:

| Código | Lín | Col | Mensaje |
|---|---|---|---|
| LEX-004 | 1 | 25 | ubicación mal formada '@A' |
| LEX-005 | 2 | 12 | literal real incompleto '25.' |
| LEX-003 | 2 | 28 | operador incompleto '!' |
| LEX-002 | 3 | 11 | cadena sin cierre |
| LEX-001 | 5 | 7 | carácter no reconocido '#' |
| LEX-006 | 6 | 7 | escape inválido '\x' |
| LEX-008 | 7 | 5 | palabra mal formada '1temp' (un nombre no puede empezar con dígito) |
| LEX-007 | 8 | 1 | comentario sin cierre |
| SIN-001 | 1 | 1 | Se esperaba 'dome' al inicio del programa y llegó 'sensor' |

El `SIN-001` sale porque este programa no está dentro de un `dome`. Es normal: el parser se detiene ahí porque no encuentra la `{` del dome.

### 5.3 Un error sintáctico de cada tipo (debe dar **7 errores sintácticos**)

```
dome Prueba {
    sensor temperature temp @A1
    sensor agua a @A2;
    every 10min {
        activate;
        temp = 5;
        if (temp > ) { log "x"; }
    }
    actuator irrigation riego @B1;
}
log "fin";
```

Resultado esperado en la pestaña **Errores** (verificado con la API):

| Código | Lín | Col | Mensaje (sin el "Error sintáctico:") |
|---|---|---|---|
| SIN-001 | 3 | 5 | Se esperaba ';' al final de la declaración y llegó 'sensor' |
| SIN-002 | 3 | 12 | Se esperaba un tipo de sensor (temperature, humidity, soil, light o co2) y llegó 'agua' |
| SIN-001 | 5 | 17 | Se esperaba el nombre del actuador después de activate y llegó ';' |
| SIN-003 | 6 | 9 | Se esperaba una instrucción (if, activate, deactivate, alert o log) y llegó 'temp' |
| SIN-004 | 7 | 20 | Se esperaba un sensor o un número en la comparación y llegó ')' |
| SIN-006 | 9 | 5 | Las declaraciones de sensor y actuator van antes de los bloques every |
| SIN-005 | 11 | 1 | Ya se cerró el dome: no debe haber nada después, y llegó 'log' |

Fíjate en dos cosas:
- El primer error está en la **línea 3** aunque el `;` falta en la 2: el parser se da cuenta cuando llega el `sensor` de la línea 3.
- Aunque hay 7 errores, el parser revisó todo el programa (modo pánico, doc 14 §6). En **Símbolos**, `temp` y `riego` sí tienen su *Declarado como*.
---

## 6. Cada autómata y cada error: cómo funciona, cómo probarlo y para qué sirve

Cada autómata es **un método** de [`Lexer.java`](../backend/src/main/java/bdl/lexer/Lexer.java). Los comentarios `// q119 → q120` del código son los estados del diagrama en [05](05-automatas.md). El método `siguienteToken()` es el estado `q0`: mira el **primer carácter** y elige qué autómata usar.

### 6.1 Autómatas (tokens)

| Autómata | Método | Para qué sirve | Cómo funciona | Pruébalo con | Debe salir | Prueba automática |
|---|---|---|---|---|---|---|
| Palabras · `L (L\|D)*` | `leerPalabra()` | Reservadas (`dome`, `if`…) y nombres del usuario | Lee letras, dígitos y `_`. Al final busca en la tabla de reservadas: si está, es `PR_*`; si no, es `ID` | `sensor temp sensorAgua Dome` | `PR_SENSOR`, `ID`, `ID`, `ID` | `reconoceTodasLasPalabrasReservadas`, `identificadores`, `distingueMayusculas` |
| Números y unidades | `leerNumero()` | Valores con unidad para comparar con los sensores | Lee la parte entera; si hay `.` y dígitos, los decimales; después **mira** qué letra sigue para elegir la unidad | `25 25.5 30C 80.5% 10min 500lx 800ppm` | `LIT_ENTERO`, `LIT_REAL`, `LIT_TEMP`, `LIT_HUMEDAD`, `LIT_TIEMPO`, `LIT_LUZ`, `LIT_CO2` | `literalesNumericosConUnidad` |
| ↳ nada pegado | `leerNumero()` | Que después del número no venga una letra o dígito pegado | Lee el número con `leerNumeroYUnidad()` y luego revisa el siguiente carácter: si es letra, dígito o `_`, es LEX-008 | `10 m` · `10m` | `10` + `ID m` sin error · LEX-008 | `numeroSeguidoDeEspacioOSimboloNoEsError`, `unidadAMediasOLetraPegadaEsLex008` |
| Ubicación · `@ M+ D+` | `leerUbicacion()` | Dónde está conectado un sensor o actuador | Lee `@`, luego mayúsculas, luego dígitos | `@A1 @AA10` | `LIT_UBICACION` ×2 | `ubicaciones` |
| Texto | `leerTexto()` | Mensajes de `alert` y `log` | Lee hasta la `"` de cierre. Una `\` inicia un escape: solo valen `\"`, `\\`, `\n` y `\t` | `"Alerta" "dijo \"hola\""` | `LIT_TEXTO` ×2 | `textos` |
| Operadores | `leerOperador()` | Comparar (`>=`), asignar (`=`), duración (`->`), aritmética | Lee el primer símbolo y **mira** si el siguiente forma uno de dos caracteres | `< >= == != = -> + - * /` | `OP_REL` ×4, `OP_ASIG`, `OP_DIR`, `OP_ARIT` ×4 | `operadores`, `coincidenciaMasLargaEnOperadores` |
| Delimitadores | `leerDelimitador()` | Agrupar bloques e instrucciones | Un carácter = un token | `{ } ( ) ; ,` | `LLAVE_A`, `LLAVE_C`, `PAREN_A`, `PAREN_C`, `PUNTO_COMA`, `COMA` | `delimitadores` |
| Comentarios y espacios | `saltarEspaciosYComentarios()` | Notas del programador; se tiran | Antes de cada token se salta espacios, `// …` hasta el fin de línea y `/* … */` aunque tenga varias líneas | `x // nota` · `x /* a`↵`b */ y` | Solo `ID x` · `ID x`, `ID y` | `comentariosNoGeneranTokens`, `comentariosDeBloqueNoSeAnidan` |

### 6.2 Errores léxicos

Todos se reportan con `reportarError(código, mensaje, línea, columna)`. **El lexer no se detiene**: anota el error, descarta lo que leyó mal (recuperación) y sigue.

| Error | Dónde se detecta | Para qué sirve | Pruébalo con | Debe salir | Recuperación (qué sigue después) | Prueba automática |
|---|---|---|---|---|---|---|
| **LEX-001** carácter no reconocido | `siguienteToken()`: ningún autómata empieza con ese carácter | Avisar de símbolos que no existen en BDL | `x # y` | 1 error en `#`; tokens `x`, `y` | Se descarta solo ese carácter | `lex001CaracterNoReconocido` |
| **LEX-002** cadena sin cierre | `leerTexto()`: llega el fin de línea o de archivo antes de la `"` | Que un texto sin cerrar no se coma el resto del programa | `"Calor;` y en la línea siguiente `}` | 1 error; luego `LLAVE_C` | Se descarta hasta el fin de la línea | `lex002CadenaSinCierre` |
| **LEX-003** operador incompleto | `leerOperador()`: `!` sin `=` | En BDL la negación es `not`; el `!` solo no existe | `! =` | 1 error; luego `OP_ASIG` | Se descarta el `!` | `lex003OperadorIncompleto` |
| **LEX-004** ubicación mal formada | `leerUbicacion()`: falta la letra o el número | Que toda ubicación tenga fila y puerto | `@` · `@A` · `@1` · `@a1` | 1 error cada uno | Se descarta lo leído | `lex004UbicacionMalFormada` |
| **LEX-005** literal real incompleto | `leerNumero()`: punto sin decimales | Evitar números a medias como `25.` | `25.C` | 1 error en `25.`; luego `ID C` | Se descarta `25.` | `lex005LiteralRealIncompleto` |
| **LEX-006** escape inválido | `leerTexto()`: después de `\` viene algo que no es `" \ n t` | Solo permitir los 4 escapes acordados | `"a\x"` | 1 error en `\x`; el texto **sí** sale como `LIT_TEXTO` | Se ignora el escape y se sigue dentro del texto | `lex006EscapeInvalido` |
| **LEX-007** comentario sin cierre | `saltarComentarioDeBloque()`: se acaba el archivo antes de `*/` | Avisar que medio programa quedó comentado | `x /* nota` | 1 error en el `/*`; token `x` | Se descarta hasta el fin del archivo | `lex007ComentarioSinCierre` |
| **LEX-008** palabra mal formada | `leerNumero()` (estado q157): después del número viene pegada una letra, dígito o `_` | Un nombre no puede empezar con dígito (`1temp`), y una unidad mal escrita (`10m`, `30c`) no debe pasar como número + nombre | `sensor temperature 1temp @A1;` | 1 error en `1temp` (col 20); tokens `sensor`, `temperature`, `@A1`, `;` | Se descarta toda la palabra (`1temp`) | `lex008PalabraMalFormada`, `unidadAMediasOLetraPegadaEsLex008` |

### 6.3 Lo que **no** debe dar error

Si alguno de estos da error, hay un problema (ver [06](06-errores-lexicos.md#lo-que-no-es-error-léxico)):

| Entrada | Debe salir |
|---|---|
| `10 m` (con espacio) | `LIT_ENTERO 10` + `ID m` |
| `30C;` | `LIT_TEMP 30C` + `PUNTO_COMA` |
| `temp < -5C` | `ID`, `OP_REL`, `OP_ARIT -`, `LIT_TEMP 5C` |
| `/* a /* b */ c */` | `ID c`, `OP_ARIT *`, `OP_ARIT /` (no se anidan) |

---

### 6.4 Reglas de la gramática (analizador sintáctico)

Cada regla es **un método** de [`Parser.java`](../backend/src/main/java/bdl/parser/Parser.java) con el mismo nombre (doc [14](14-analizador-sintactico.md) §3).

| Regla | Método | Para qué sirve | Cómo funciona | Escribe esto | Debe salir en Árbol | Prueba |
|---|---|---|---|---|---|---|
| `programa` | `analizar()`, `dome()` | Todo programa es un dome con nombre | Lee `dome ID {`, un ciclo de declaraciones y `every`, y `}` | `dome Vacio { }` | `programa` → `dome Vacio` | `programaMinimo` |
| `declaracion` | `declaracion()` | Declarar sensores y actuadores | Revisa que el tipo corresponda (sensor o actuador), luego `ID`, ubicación y `;` | `sensor soil s @A3;` | `sensor s` → `tipo soil`, `ubicación @A3` | `declaracionesEnElArbol` |
| `every` | `every()` | Repetir instrucciones cada cierto tiempo | Lee `every LIT_TIEMPO` y llama a `bloque()` | `every 10min { }` | `every 10min` | `todasLasInstrucciones` |
| `bloque` | `bloque()` | Agrupar instrucciones entre llaves | Lee `{`, un ciclo de `instruccion()` hasta `}` | `{ log "a"; log "b"; }` | dos nodos `log` dentro del padre | `todasLasInstrucciones` |
| `if … else` | `si()` | Hacer algo solo si se cumple la condición | Lee `( condicion )`, el bloque y, si viene `else`, otro bloque | `if (t > 5C) { … } else { … }` | `if` → `condición`, `entonces`, `sino` | `ifConElse`, `ifAnidado` |
| `activate` | `activar()` | Encender un actuador, con duración opcional | `ID` y, solo si viene `->`, un tiempo; luego `;` | `activate riego -> 2min;` | `activate riego` → `duración 2min` | `todasLasInstrucciones` |
| `deactivate` | `desactivar()` | Apagar un actuador | `ID` y `;` | `deactivate riego;` | `deactivate riego` | `todasLasInstrucciones` |
| `alert` / `log` | `mensaje()` | Avisar o registrar un evento | `LIT_TEXTO` y `;` | `alert "Calor";` | `alert "Calor"` | `todasLasInstrucciones` |
| `condicion` / `termino` | `condicion()`, `termino()` | Unir condiciones con `or` / `and`, con `and` primero | Mientras venga `or` (o `and`), lee otra parte y las junta en un nodo | `a > 1 or b > 2 and c > 3` | `or` arriba, `and` a la derecha | `andSeHaceAntesQueOr` |
| `factor` | `factor()` | `not`, paréntesis y `true`/`false` | Decide por el token actual | `not (luz >= 500lx)` | `not` → `comparación >=` | `notSeAplicaAlFactor`, `parentesisCambianElOrden`, `booleanos` |
| `comparacion` | `comparacion()` | Comparar un sensor con un valor | `valor`, `OP_REL`, `valor` | `temp > 30C` | `comparación >` → `ID temp`, `LIT_TEMP 30C` | `todosLosNumerosSePuedenComparar` |
| `valor` | `valor()` | Nombres, números y el signo negativo | `ID`, o `-` opcional + número; junta `-` y el número | `temp < -5C` | `LIT_TEMP -5C` | `signoNegativo` |
| **Árbol de derivación** | `abrir()`, `cerrar()`, `avanzar()` | Mostrar qué regla se usó en cada parte y demostrar que la gramática genera el programa | Pila de reglas abiertas: cada método abre su regla, cada token aceptado se cuelga como hoja, y al terminar se cierra | `dome D { sensor temperature temp @A1; }` | En la pestaña **Derivación**: `programa` → `PR_DOME dome`, `ID D`, `LLAVE_A {`, `declaracion` (→ `PR_SENSOR sensor`, `tipoSensor`, `ID temp`, `LIT_UBICACION @A1`, `PUNTO_COMA ;`), `LLAVE_C }`, `EOF`. Con un error (quitar el `;`) sale el aviso "Hay errores sintácticos…" | `derivacionDeUnaDeclaracion`, `derivacionDeUnaComparacionConNegativo`, `lasHojasDelArbolDeDerivacionSonTodosLosTokens`, `conErroresNoHayArbolDeDerivacion` |

### 6.5 Errores sintácticos

| Error | Dónde se detecta | Para qué sirve | Escribe esto | Debe salir | Recuperación | Prueba |
|---|---|---|---|---|---|---|
| **SIN-001** falta un símbolo | `esperar()` en cualquier regla, `cerrarBloque()` | Avisar qué faltó: `;`, `{`, `}`, `(`, `)`, nombre, ubicación, tiempo, texto o `dome` | `dome D { sensor temperature t @A1 }` | 1 error en la `}`: se esperaba `;` | Modo pánico: salta hasta `;`, `}` o una palabra que empieza instrucción | `sin001FaltaPuntoYComa`, `sin001FaltaLlaveDeCierre`, `sin001ProgramaVacio`, `sin001FaltaParentesisDelIf` |
| **SIN-002** tipo inválido | `declaracion()` | Que un sensor solo tenga tipos de sensor y un actuador solo de actuador | `dome D { sensor irrigation r @A1; }` | 1 error en `irrigation` | Modo pánico | `sin002TipoDeSensorInvalido` |
| **SIN-003** instrucción no válida | `dome()` y `instruccion()` | Detectar lo que no puede empezar una instrucción (`=`, números, acciones fuera de `every`, `else` suelto) | `dome D { activate r; }` | 1 error en `activate` | Se salta ese token y sigue en modo pánico | `sin003InstruccionNoValida`, `sin003ElseSinIf` |
| **SIN-004** condición mal formada | `comparacion()`, `valor()` | Que cada comparación tenga valor, operador y valor | `if (temp > ) { … }` dentro de un every | 1 error en `)` | Salta hasta la `{` del if y revisa el bloque | `sin004CondicionMalFormada` |
| **SIN-005** algo después del dome | `analizar()` | Que el programa termine con la `}` del dome | `dome D { } sensor` | 1 error en `sensor` | Termina | `sin005TextoDespuesDelDome` |
| **SIN-006** declaración después de every | `dome()` | Mantener el orden: primero declarar, luego usar | `dome D { every 1min { } sensor soil s @A1; }` | 1 error en `sensor` | Reporta y **sí** revisa la declaración | `sin006DeclaracionDespuesDeEvery` |

### 6.6 Lo que el sintáctico **no** revisa

Estos programas dan **0 errores sintácticos**, y está bien: revisar el sentido es tarea del semántico, que queda fuera del alcance (doc [14](14-analizador-sintactico.md) §8).

| Entrada (dentro de un `every`) | Por qué no es error sintáctico |
|---|---|
| `if (temp > 30%) { … }` | Tiene la forma `valor OP_REL valor`; que las unidades no cuadren es semántico |
| `activate fantasma;` | Tiene la forma `activate ID ;`; que no esté declarado es semántico |
| `activate temp;` | Tiene la forma correcta; que `temp` sea sensor es semántico |

---

## 7. Cómo agregar un autómata, token o error nuevo

El orden importa: **primero el papel, luego el código, al final la prueba**.

1. **Especificar.** Agregar el token a [03](03-tabla-de-tokens.md), su ER a [04](04-expresiones-regulares.md) y, si produce un error, el código `LEX-00x` a [06](06-errores-lexicos.md). Anotar la decisión con fecha en [08](08-decisiones.md).
2. **Dibujar el autómata.** Agregarlo con `agregar(...)` en `docs/img/generar_afd_por_lexema.py` y correr `python docs/img/generar_afd_por_lexema.py`. El script compara el autómata contra la ER y avisa si no coinciden.
3. **Declarar el token** en [`TipoToken.java`](../backend/src/main/java/bdl/lexer/TipoToken.java). Si empieza con `LIT_` u `OP_`, la categoría y el color salen solos.
4. **Programarlo** en `Lexer.java`:
   - si empieza con un carácter nuevo, agregar un `if` en `siguienteToken()`;
   - escribir el método `leerXxx()` con un comentario por estado (`// q0 → q1`);
   - si hay error, usar `reportarError("LEX-00x", "…", lin, col)` y `return null`.
5. **Probarlo.** Agregar en `LexerTest.java` una prueba con los ejemplos válidos e inválidos de la ER y correr `mvn test`.
6. **Actualizar esta guía:** una fila en la tabla 6.1 o 6.2 (qué método, para qué sirve, cómo funciona, con qué probarlo, qué debe salir y qué prueba lo cubre) y una línea en el historial.

### 7.1 Cómo agregar una regla o un error sintáctico

1. **Especificar.** Escribir la regla en la gramática de [14](14-analizador-sintactico.md) §2, o el error en §5. Revisar que cada alternativa empiece con un token distinto (tabla PRIMERO de §2), para que siga siendo LL(1). Anotar la decisión en [08](08-decisiones.md).
2. **Programarla** en `Parser.java`: un método con el nombre de la regla. Cada token que pide la regla es un `esperar(...)`, cada regla que usa es una llamada a su método, cada `*` es un `while` y cada `[ ]` es un `if`.
3. **Si es una instrucción nueva**, agregar su `if` en `instruccion()` y su palabra en `empiezaInstruccion()` (para el modo pánico).
4. **Probarla** en `ParserTest.java`: una prueba que revise el árbol con `forma()` y una por cada error nuevo.
5. **Actualizar esta guía:** una fila en la tabla 6.4 o 6.5 y una línea en el historial.

---

## 8. Historial

| Fecha | Cambio |
|---|---|
| 2026-12-07 | Se programaron todos los autómatas (literales, operadores, delimitadores, comentarios) y los errores LEX-001 … LEX-007. La tabla de símbolos ya tiene `token` y `lineas`. Se quitó `NO_CLASIFICADO`. 29 pruebas automáticas, todas pasan. Probado en el IDE con los programas de la sección 5. |
| 2026-12-11 | La **tabla de símbolos** ahora guarda todo, igual que MatrixCore: cada token en una fila y los lexemas con error (`Existe = No`). Columnas `lexema`, `token`, `categoria`, `linea`, `columna`, `existe`. Pruebas `todosLosTokensEntranALaTablaDeSimbolos` y `losErroresTambienEntranALaTablaDeSimbolos` (sustituyen a `reservadasNoEntranALaTablaDeSimbolos`). 60 pruebas, todas pasan. |
| 2026-12-11 | Nuevo error **LEX-008** palabra mal formada (estado q157): `1temp`, `10m`, `30c`, `1.5h` ya son error léxico (antes número + `ID`, lo detectaba el sintáctico). Pruebas `lex008PalabraMalFormada`, `unidadAMediasOLetraPegadaEsLex008`, `numeroSeguidoDeEspacioOSimboloNoEsError`; se quitaron `retrocesoCuandoLaUnidadQuedaAMedias`, `casosLimiteConfirmados` y `casosLimiteDelLexicoLosDetectaElParser`. 60 pruebas, todas pasan. |
| 2026-12-11 | Prueba en el IDE: escribir `x # y` → en **Símbolos** salen 3 filas; `#` con token `ERROR` y *Existe símbolo* = **No** en rojo. |
| 2026-12-09 | Se programó el **analizador sintáctico** (doc 14): gramática LL(1) por descenso recursivo, árbol sintáctico, errores SIN-001 … SIN-006 con modo pánico, y categoría/tipo/ubicación en la tabla de símbolos. Nueva ruta `POST /api/analizar` y pestaña **Árbol** en el IDE. 26 pruebas nuevas (55 en total), todas pasan. Probado en el IDE y con la API con los programas 5.1, 5.2 y 5.3. |
| 2026-12-10 | Se agregó el **árbol de derivación** (doc 14 §4): el parser lo arma con una pila de reglas mientras revisa, la API lo manda como `derivacion` (`null` si hay errores sintácticos) y el IDE lo dibuja en la nueva pestaña **Derivación**. 4 pruebas nuevas (59 en total), todas pasan. Probado en el IDE con el ejemplo y quitando un `;`. |
| 2026-12-09 | El editor pinta el código mientras se escribe (`frontend/src/resaltado.ts`), con los colores del editor de MatrixCore. Probado en el IDE: escapes, `<` y `>` dentro de textos, comentarios y desplazamiento horizontal. |
