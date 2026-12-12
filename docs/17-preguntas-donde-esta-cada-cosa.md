# 17 · Preguntas de la exposición: "¿dónde se hace…?" y "¿qué usaron?"

> **Para qué sirve:** en la exposición, la maestra puede pedir *"enséñame dónde se hace tal cosa"* o *"¿qué usaste para esto?"*. Esta guía da, para cada pregunta, **el archivo, el método, qué buscar con `Ctrl + F`** y una respuesta corta.
> Incluye a detalle **el autómata de las palabras** (§4) y un **mapa de los dos archivos grandes**, `Lexer.java` y `Parser.java` (§5), para no perderse en sus 500 líneas.

## 1. Cómo usar esta guía en la exposición

1. La maestra pregunta, por ejemplo: *"¿Dónde se reconocen las palabras reservadas?"*
2. Busquen la pregunta en la tabla de §2.
3. Abran el archivo y presionen `Ctrl + F` con el texto de la columna **Buscar**. Llega directo al lugar.
4. Expliquen con la frase de la columna **Respuesta corta**, señalando el código.

> **Truco:** los métodos importantes tienen un título grande en un comentario, como `// AUTÓMATA DE PALABRAS`. Buscar ese título es más rápido que bajar con la rueda del mouse.

Todas las rutas empiezan en `backend/src/main/java/bdl/` (backend) o en `frontend/src/` (frontend).

## 2. "¿Dónde se hace…?" — tabla de búsqueda rápida

### 2.1 Análisis léxico

| Pregunta | Archivo | Buscar (`Ctrl + F`) | Respuesta corta |
|---|---|---|---|
| ¿Dónde empieza el análisis léxico? | `lexer/Lexer.java` | `public ResultadoLexico analizar` | "Es un ciclo: salta espacios y comentarios, pide el siguiente token y lo guarda, hasta que se acaba el texto" |
| ¿Dónde se decide qué autómata usar? | `lexer/Lexer.java` | `private Token siguienteToken` | "Es el estado q0 del AFD unido: mira el primer carácter. Letra → palabras, dígito → números, `@` → ubicación…" |
| ¿Dónde está el autómata de las palabras / identificadores? | `lexer/Lexer.java` | `AUTÓMATA DE PALABRAS` | "`leerPalabra()`: q0 –letra→ q1, y q1 se queda en q1 con letras o dígitos" (detalle en §4) |
| ¿Dónde están las palabras reservadas? | `lexer/TipoToken.java` | `PR_DOME` | "En el enum. Cada una con su texto y su descripción. Agregar una es agregar una línea" |
| ¿Cómo sabe si una palabra es reservada o identificador? | `lexer/PalabrasReservadas.java` | `public static TipoToken buscar` | "Recorre el enum y compara con `equals`. Si la encuentra es `PR_…`; si no, es `ID`" |
| ¿Por qué `Dome` no es reservada? | `lexer/PalabrasReservadas.java` | `equals(texto)` | "`equals` distingue mayúsculas. Para ignorarlas sería `equalsIgnoreCase`" |
| ¿Por qué `sensorAgua` es un solo identificador? | `lexer/Lexer.java` | `q1 → q1` | "Coincidencia más larga: el ciclo sigue mientras haya letras o dígitos, y hasta el final se busca en la tabla" |
| ¿Dónde está la tabla de símbolos? | `lexer/Lexer.java` | `tablaDeSimbolos` | "Es una `ArrayList` de `Simbolo`. Igual que MatrixCore, guarda todo lo que lee el léxico en orden: cada token en una fila y los errores con existe = No" |
| ¿Dónde se agregan los símbolos? | `lexer/Lexer.java` | `analizar` → `anotarEnTablaDeSimbolos` | "Después de cada `siguienteToken()`. Si hubo token se agrega con existe = sí; si hubo error se agrega lo que se leyó mal como `ERROR` con existe = no" |
| ¿Dónde se calcula la línea y la columna? | `lexer/Lexer.java` | `private char avanzar` | "Cada vez que el cursor avanza: si el carácter es `\n`, línea + 1 y columna = 1; si no, columna + 1" |
| ¿Dónde está el autómata de números y unidades? | `lexer/Lexer.java` | `AUTÓMATA DE NÚMEROS` | "`leerNumero()`: dígitos, decimales opcionales y la unidad (`C`, `%`, `lx`, `ms`, `s`, `min`, `h`, `ppm`)" |
| ¿Dónde está el retroceso del autómata? | `lexer/Lexer.java` | `private char mirar` | "En lugar de regresar el cursor, miramos adelante antes de avanzar con `mirar(n)`. En `->` miramos si después del `-` viene `>`" |
| ¿Dónde sale el error de `1temp`? | `lexer/Lexer.java` | `LEX-008` en `leerNumero` | "Después de leer el número revisamos el siguiente carácter. Si es letra, dígito o `_`, toda la palabra está mal formada: un nombre no puede empezar con dígito" |
| ¿Dónde se reconocen `@A1`, los textos, los operadores y los delimitadores? | `lexer/Lexer.java` | `AUTÓMATA DE UBICACIÓN`, `AUTÓMATA DE TEXTO`, `AUTÓMATA DE OPERADORES`, `AUTÓMATA DE DELIMITADORES` | "Un método por autómata: `leerUbicacion()`, `leerTexto()`, `leerOperador()`, `leerDelimitador()`" |
| ¿Dónde se ignoran los comentarios y espacios? | `lexer/Lexer.java` | `saltarEspaciosYComentarios` | "No generan token: se avanza el cursor hasta donde empieza algo útil" |
| ¿Dónde está el alfabeto Σ / las clases de caracteres? | `lexer/Lexer.java` | `CLASES DE CARACTERES` | "`esLetra`, `esDigito`, `esMayuscula`, `esEspacio`… Son las clases L, D, M del doc 04" |
| ¿Dónde se reportan los errores léxicos? | `lexer/Lexer.java` | `reportarError("LEX-` | "Cada `reportarError` es un estado de error del autómata negado (doc 05 §5.9). Hay uno por código LEX-001 … LEX-008" |
| ¿Dónde está el autómata negado / De Morgan? | `docs/05-automatas.md` §5.9 y `docs/11` | — | "El negado está en los documentos. En el código se usa así: **llegar a un estado que el autómata no acepta** es el error. Por eso cada `reportarError` está justo donde el autómata se atora" |
| ¿Qué pasa después de un error léxico? | `lexer/Lexer.java` | `return null` | "Se anota el error, se descarta lo leído y se sigue. `analizar()` ignora el `null`" |
| ¿Cómo es un token en el código? | `lexer/Token.java` | `record Token` | "Un `record` con tipo, categoría, lexema, línea y columna" |

### 2.2 Análisis sintáctico

| Pregunta | Archivo | Buscar | Respuesta corta |
|---|---|---|---|
| ¿Dónde está la gramática? | `parser/Parser.java` (arriba) y `docs/14` §2 | `LA GRAMÁTICA` | "En el comentario de arriba del parser. Cada regla es un método con el mismo nombre" |
| ¿Qué tipo de parser es? | `parser/Parser.java` | `DESCENSO RECURSIVO` | "Descendente recursivo, LL(1): cada regla es un método, y para decidir solo miramos el token actual" |
| ¿Dónde se revisa una declaración de sensor? | `parser/Parser.java` | `private Nodo declaracion` | "Lee `sensor`, revisa el tipo, el nombre, la ubicación y el `;`" |
| ¿Dónde se revisa el `if`? | `parser/Parser.java` | `private Nodo si` | "`si()` porque `if` es palabra de Java. Lee `( condicion )`, el bloque y el `else` opcional" |
| ¿Dónde está la precedencia de `and` y `or`? | `parser/Parser.java` | `PRECEDENCIA` | "Tres métodos: `condicion` (or) llama a `termino` (and), que llama a `factor` (not). El de más abajo se agrupa primero" |
| ¿Dónde se arma el árbol? | `parser/Nodo.java` y `parser/Parser.java` | `new Nodo(` y `.agregar(` | "Cada método crea su nodo y le agrega como hijos los nodos de las reglas que llamó" |
| ¿Dónde se arma el árbol de derivación? | `parser/Parser.java` | `abrir(`, `cerrar()` y `reglaActual()` | "Con una pila de reglas: cada método abre su regla, `avanzar()` cuelga cada token como hoja y al terminar se cierra. Si hay errores no se entrega" |
| ¿Dónde se resuelve el signo negativo? | `parser/Parser.java` | `private Nodo valor` | "Si viene `-` y luego un número, se juntan: `-5C`" |
| ¿Dónde se reportan los errores sintácticos? | `parser/Parser.java` | `private Token esperar` y `"SIN-` | "`esperar()`: si el token no es el que pide la regla, reporta SIN-001. Los demás códigos están en su regla" |
| ¿Cómo se recupera de un error sintáctico? | `parser/Parser.java` | `private void sincronizar` | "Modo pánico: salta tokens hasta un `;`, una `}` o el inicio de otra instrucción" |
| ¿Dónde se llena la categoría y el tipo de la tabla de símbolos? | `parser/Parser.java` | `declaraciones.add` | "En cada declaración se guarda nombre, categoría, tipo y ubicación. El IDE lo junta con la tabla del léxico" |

### 2.3 Conexión y el IDE

| Pregunta | Archivo | Buscar | Respuesta corta |
|---|---|---|---|
| ¿Dónde se juntan el léxico y el sintáctico? | `api/Servidor.java` | `/api/analizar` | "Primero `new Lexer(codigo).analizar()`, y sus tokens se le pasan a `new Parser(...)`" |
| ¿Dónde arranca el programa (el `main`)? | `api/Servidor.java` | `public static void main` | "Arranca el servidor web en el puerto 7070 y define las rutas" |
| ¿Cómo llega el código del navegador a Java? | `frontend/src/api.ts` | `fetch('/api/analizar'` | "`fetch` manda el código en JSON. Vite lo reenvía al puerto 7070 (`vite.config.ts`)" |
| ¿Qué pasa al pulsar Analizar? | `frontend/src/main.ts` | `async function analizar` | "Toma el código, lo manda al backend, espera la respuesta y llena las tablas" |
| ¿Dónde se dibuja el árbol? | `frontend/src/tablas.ts` | `function dibujarNodo` | "Función recursiva: dibuja un nodo y luego a cada hijo con `├─` o `└─`" |
| ¿Dónde se pintan los colores del editor? | `frontend/src/resaltado.ts` | `export function colorearCodigo` | "Un mini lexer que solo elige colores. Las reservadas llegan del backend" |
| ¿Dónde se llenan las tablas? | `frontend/src/tablas.ts` | `mostrarTokens`, `mostrarSimbolos`, `mostrarErrores` | "Una función por pestaña" |
| ¿Dónde están las pruebas? | `backend/src/test/java/bdl/` | `@Test` | "`LexerTest` (29) y `ParserTest` (30). Se corren con `mvn test`" |

## 3. "¿Qué usaron?" — herramientas y por qué

| Pregunta | Respuesta |
|---|---|
| ¿En qué lenguaje está el compilador? | **Java 21.** Es el del curso, y tiene `record` y `enum`, que dejan el código corto |
| ¿Usaron JFlex, ANTLR, Cup o alguna librería para el lexer o el parser? | **No.** Los dos están programados a mano: el lexer con un cursor y un método por autómata, y el parser con un método por regla. Tampoco se usan expresiones regulares de Java (`Pattern`) en el lexer |
| ¿Por qué no usaron expresiones regulares (`regex`) en el lexer? | Porque queríamos que el código **fuera** el autómata: cada `if` y cada `while` es una transición y se puede señalar en el diagrama. Con regex el autómata queda escondido dentro de la librería |
| ¿Qué es Maven? ¿Por qué tantas carpetas? | La herramienta que compila, corre las pruebas y descarga las librerías. Exige la estructura `src/main/java` y `src/test/java`. Ver §6 |
| ¿Qué es Javalin? | Una librería para hacer un **servidor web** pequeño en Java. La usamos porque el IDE es una página web y el navegador no puede ejecutar Java |
| ¿Qué es Jackson? | La librería que convierte objetos Java a **JSON** (texto) y de regreso, para que viajen entre Java y el navegador |
| ¿Qué es JUnit? | La librería de **pruebas automáticas** (`@Test`, `assertEquals`) |
| ¿En qué está hecho el IDE? | **TypeScript** (JavaScript con tipos), HTML y CSS, **sin frameworks** (sin React), para que sea fácil de leer |
| ¿Qué es Vite? | El servidor que muestra el IDE en `localhost:5173` mientras programamos, y reenvía `/api` a Java |
| ¿Por qué un IDE web y no Swing como MatrixCore? | Se puede abrir en cualquier navegador, y el compilador queda separado de la interfaz: el mismo backend lo puede usar cualquier otra pantalla |
| ¿Cómo dibujaron los autómatas? | Con **Graphviz**, generados por scripts de Python (`docs/img/generar_afd_por_lexema.py`). El script además **verifica** cada autómata contra su ER con miles de cadenas |

## 4. El autómata de las palabras, a detalle

Es el autómata más importante para explicar, porque reconoce **las 23 palabras reservadas y todos los identificadores**.

### 4.1 Qué reconoce

| Entrada | Token | Por qué |
|---|---|---|
| `dome` | `PR_DOME` | Está en la tabla de reservadas |
| `Tropical01` | `ID` | No está en la tabla |
| `sensorAgua` | `ID` | Se lee completa (coincidencia más larga) y `sensorAgua` no está en la tabla |
| `Dome` | `ID` | La tabla distingue mayúsculas |
| `_tmp1` | `ID` | `_` cuenta como letra |
| `co2` | `PR_CO2` | Los dígitos pueden ir después de la primera letra |
| `2co` | — | No entra a este autómata: empieza con dígito (entra al de números) |

### 4.2 El autómata en papel (doc 05 §5.1)

**ER:** `L (L | D)*` — una letra, y después letras o dígitos, cuantos sean.
`L` = letra `a…z`, `A…Z` o `_` · `D` = dígito `0…9`

```
         L               L, D
 q0 ───────────► (q1) ◄───────┐
                  └───────────┘
                    │ llega otra cosa (espacio, ;, {, …)
                    ▼
            ACEPTA → ¿está en la tabla de reservadas?
                     sí → PR_…     no → ID
```

| Estado | L | D | Otro |
|---|---|---|---|
| → q0 (inicial) | q1 | — | — |
| *q1* (acepta) | q1 | q1 | termina y acepta |

### 4.3 El mismo autómata en Java

Son **tres piezas**, en tres archivos:

| Pieza | Archivo | Qué pone |
|---|---|---|
| Las 23 palabras | `TipoToken.java` | La tabla de reservadas (cada valor del enum con su texto) |
| La búsqueda | `PalabrasReservadas.java` → `buscar()` | "¿Este texto está en la tabla?" |
| El autómata | `Lexer.java` → `leerPalabra()` | Los estados q0 y q1 |

**Pieza 1 · `TipoToken.java`: la tabla de palabras reservadas**

```java
public enum TipoToken {
    PR_DOME("dome", "Declara un ecosistema artificial."),
    PR_SENSOR("sensor", "Declara un sensor."),
    ...                                // las 23 reservadas
    ID(null, "Identificador ..."),     // null = no tiene texto fijo
    ...
}
```

Cada línea es un token. El primer dato (`"dome"`) es **cómo se escribe** en BDL. Los tokens que no son reservadas llevan `null`, porque no tienen un texto fijo.

**Pieza 2 · `PalabrasReservadas.java` → `buscar()`: ¿es reservada?**

```java
public static TipoToken buscar(String texto) {
    for (TipoToken tipo : TipoToken.values()) {                       // recorre TODOS los tokens del enum
        if (tipo.esReservada() && tipo.palabra().equals(texto)) {     // ¿es reservada y se escribe igual?
            return tipo;                                              // sí → devuelve PR_DOME, PR_IF, ...
        }
    }
    return null;                                                      // no es reservada → será ID
}
```

- `TipoToken.values()` da todos los valores del enum, en orden.
- `esReservada()` es `true` solo si el token tiene texto (no es `null`).
- `equals` compara **exacto**: `"Dome".equals("dome")` es `false`.

**Pieza 3 · `Lexer.java` → `leerPalabra()`: el autómata**

```java
private Token leerPalabra() {
    int lin = linea;                    // 1. guardar dónde EMPIEZA la palabra
    int col = columna;                  //    (para el token y para los errores)
    String texto = "";                  // aquí se van juntando las letras (el lexema)

    // q0 → q1: la primera letra (siguienteToken() ya revisó que es letra o '_')
    texto = texto + avanzar();

    // q1 → q1: seguir mientras haya letras, dígitos o '_'
    while (!seAcabo() && (esLetra(caracterActual()) || esDigito(caracterActual()))) {
        texto = texto + avanzar();
    }
    // Al salir del while llegó "otro" carácter (espacio, ';', '{', fin…): estamos en q1 y se ACEPTA.

    // ¿Es palabra reservada? (en empate gana la reservada)
    TipoToken reservada = PalabrasReservadas.buscar(texto);
    if (reservada != null) {
        return crearToken(reservada, texto, lin, col);      // PR_DOME, PR_SENSOR, ...
    }

    // Si no, es un identificador.
    return crearToken(TipoToken.ID, texto, lin, col);
}
```

| Línea del código | Parte del autómata |
|---|---|
| `texto = texto + avanzar();` (antes del `while`) | La flecha **q0 –L→ q1** |
| `while (… esLetra … \|\| esDigito …)` | El ciclo **q1 –L,D→ q1** |
| Salir del `while` | Llega "otro": **se acepta en q1** |
| `PalabrasReservadas.buscar(texto)` | La **acción al aceptar**: buscar en la tabla |

**¿Quién llama a `leerPalabra()`?** `siguienteToken()`, cuando el primer carácter es letra:

```java
if (esLetra(c)) {
    return leerPalabra();          // ID o palabra reservada
}
```

### 4.4 Recorrido paso a paso: `sensor temp`

El cursor (`posicion`) empieza en la `s`.

| Paso | Carácter actual | Estado | Qué hace el código | `texto` |
|---|---|---|---|---|
| 1 | `s` | q0 → q1 | `texto + avanzar()` (antes del `while`) | `s` |
| 2 | `e` | q1 → q1 | `esLetra('e')` ✔ → `avanzar()` | `se` |
| 3 | `n` | q1 → q1 | ✔ | `sen` |
| 4 | `s` | q1 → q1 | ✔ | `sens` |
| 5 | `o` | q1 → q1 | ✔ | `senso` |
| 6 | `r` | q1 → q1 | ✔ | `sensor` |
| 7 | ` ` (espacio) | q1, acepta | `esLetra(' ')` ✘ → sale del `while` | `sensor` |
| 8 | — | — | `buscar("sensor")` → `PR_SENSOR` → devuelve el token | |

Luego `analizar()` se salta el espacio y vuelve a llamar a `siguienteToken()`. La `t` es letra → `leerPalabra()` otra vez → `temp` → `buscar("temp")` da `null` → `ID`. Al volver a `analizar()`, el token se agrega a la lista y se anota en la tabla de símbolos (igual que todos los demás tokens).

**Con `sensorAgua`:** en el paso 7 llega `A`, que **sí** es letra, así que el ciclo sigue hasta juntar `sensorAgua`. `buscar("sensorAgua")` da `null` → `ID`. Por eso **no** sale `sensor` + `Agua`: es la **coincidencia más larga**.

### 4.5 "¿Y los 23 autómatas de cada palabra (doc 11)? ¿Dónde están en el código?"

Es la pregunta más probable. Respuesta:

> *"Los 23 autómatas de las palabras reservadas, unidos con el de identificadores, forman un solo AFD: el árbol de prefijos del doc 05 §5.1.1. En el código lo programamos de la forma equivalente, que es la técnica estándar de los compiladores: **un solo autómata `L (L | D)*` que lee la palabra completa, y al aceptar se busca en la tabla de reservadas.** El resultado es el mismo para cualquier palabra, y agregar una reservada es agregar una línea al enum, sin tocar el autómata."*

**Demostración con `sensorAgua`:**

| Árbol de prefijos (doc 05 §5.1.1) | Código (`leerPalabra` + `buscar`) |
|---|---|
| `s-e-n-s-o-r` llega al estado de `PR_SENSOR` | El `while` junta `sensor` |
| Llega `A`: no hay flecha `A` → regla "otro" → q1 (ID) | `A` es letra: el `while` sigue |
| Termina en q1 → `ID` | `buscar("sensorAgua")` = `null` → `ID` |

**Por qué así y no 23 métodos:** 23 métodos casi iguales (uno por palabra) serían cientos de líneas repetidas. Si se agrega una palabra, habría que escribir otro método. Con la tabla, el autómata no cambia nunca.

### 4.6 Los ayudantes que usa (sección `MOVER EL CURSOR` de `Lexer.java`)

```java
private boolean seAcabo()        { return posicion >= codigo.length(); }   // ¿ya no hay texto?
private char caracterActual()    { return mirar(0); }                      // el carácter del cursor, sin avanzar
private char mirar(int adelante) { ... codigo.charAt(posicion + adelante) ... }  // ver adelante sin avanzar ('\0' si ya no hay)

private char avanzar() {
    char c = codigo.charAt(posicion);   // el carácter actual
    posicion++;                         // el cursor pasa al siguiente
    if (c == '\n') {                    // si era salto de línea:
        linea++;                        //    siguiente línea
        columna = 1;                    //    y la columna vuelve a 1
    } else {
        columna++;                      // si no, solo avanza la columna
    }
    return c;
}
```

Y de la sección `CLASES DE CARACTERES`:

```java
private static boolean esLetra(char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_';   // la clase L
}
private static boolean esDigito(char c) {
    return c >= '0' && c <= '9';                                            // la clase D
}
```

`c >= 'a' && c <= 'z'` funciona porque cada carácter es un número (su código), y las letras están en orden: `'a'` = 97, `'b'` = 98, …, `'z'` = 122.

### 4.7 Dónde se prueba

En `backend/src/test/java/bdl/lexer/LexerTest.java`:

| Prueba | Qué revisa |
|---|---|
| `reconoceTodasLasPalabrasReservadas` | Cada una de las 23 da su `PR_…` |
| `hayVeintitresPalabrasReservadas` | La tabla tiene exactamente 23 |
| `identificadores` | Nombres válidos dan `ID` |
| `palabraMasLargaQueReservadaEsIdentificador` | `sensorAgua` es un solo `ID` |
| `distingueMayusculas` | `Dome` es `ID` |
| `identificadorNoEmpiezaConDigito` | `1abc` no es un `ID`: es error **LEX-008** palabra mal formada |
| `tablaDeSimbolos`, `todosLosTokensEntranALaTablaDeSimbolos`, `losErroresTambienEntranALaTablaDeSimbolos` | Cada token entra en su fila (también repetidos) y los errores entran con existe = no |

## 5. Mapa de los dos archivos grandes

**La clave:** un archivo de 500 líneas **no** es un método de 500 líneas. Son unos 12 métodos chicos (20 a 40 líneas cada uno), cada uno con su título. Se leen **por secciones**, no de arriba a abajo.

¿Y los archivos de 15 a 50 líneas? Casi todos son `record` (`Token`, `Simbolo`, `ErrorLexico`, `Nodo`…): **solo guardan datos**, no hacen nada. Por eso son tan cortos. El trabajo de verdad está en `Lexer.java` y `Parser.java`.

### 5.1 `Lexer.java` (≈ 520 líneas)

Las líneas son aproximadas (cambian si se edita el archivo); busquen el **título** con `Ctrl + F`.

| Líneas aprox. | Título de la sección (buscar) | Qué hay | Métodos |
|---|---|---|---|
| 1–62 | *(comentario inicial)* | Explicación del lexer, las variables (`codigo`, `posicion`, `linea`, `columna`, `tokens`, `errores`, `tablaDeSimbolos`) y el constructor | `Lexer(codigo)` |
| 64–123 | `PUNTO DE ENTRADA` | El ciclo principal y la elección de autómata | `analizar()`, `siguienteToken()` |
| 125–170 | `AUTÓMATA DE PALABRAS` | Reservadas e identificadores (§4) | `leerPalabra()` |
| 172–249 | `AUTÓMATA DE NÚMEROS Y UNIDADES` | Enteros, reales, temperatura, humedad, tiempo, luz, CO₂. **El más largo**, porque son 7 literales | `leerNumero()` |
| 251–280 | `AUTÓMATA DE UBICACIÓN` | `@A1` y LEX-004 | `leerUbicacion()` |
| 282–333 | `AUTÓMATA DE TEXTO` | `"…"`, escapes, LEX-002 y LEX-006 | `leerTexto()` |
| 335–375 | `AUTÓMATA DE OPERADORES` | `< <= > >= == != = -> + - * /` y LEX-003 | `leerOperador()` |
| 377–401 | `AUTÓMATA DE DELIMITADORES` | `{ } ( ) ; ,` | `leerDelimitador()` |
| 403–445 | `LO QUE SE DESCARTA` | Espacios, `//`, `/* */` y LEX-007 | `saltarEspaciosYComentarios()`, `saltarComentarioDeBloque()` |
| 447–473 | `CLASES DE CARACTERES` | Las clases de Σ | `esLetra()`, `esDigito()`, `esMayuscula()`, `esEspacio()`, `esInicioDeOperador()`, `esDelimitador()` |
| 475–512 | `MOVER EL CURSOR` | El cursor, línea y columna | `seAcabo()`, `caracterActual()`, `mirar()`, `avanzar()` |
| 514–fin | `CREAR TOKENS Y ERRORES` | Ayudantes finales | `crearToken()`, `reportarError()` |

**Orden para leerlo o explicarlo:**
1. `MOVER EL CURSOR` y `CLASES DE CARACTERES` (las herramientas).
2. `PUNTO DE ENTRADA` (el ciclo y la elección de autómata).
3. `AUTÓMATA DE PALABRAS` (el más simple, §4).
4. Cualquier otro autómata, comparándolo con su diagrama del PDF.

**Todos los autómatas tienen la misma forma.** Si entienden uno, entienden todos:

```java
private Token leerXxx() {
    int lin = linea;  int col = columna;    // 1. guardar dónde empieza
    String texto = "";
    texto = texto + avanzar();              // 2. q0 → q1: el primer carácter
    while (... sigue siendo válido ...) {   // 3. el ciclo del autómata
        texto = texto + avanzar();
    }
    if (... quedó en un estado que no acepta ...) {
        reportarError("LEX-00x", ...);      // 4a. error (el autómata negado)
        return null;
    }
    return crearToken(TIPO, texto, lin, col);  // 4b. acepta: devuelve el token
}
```

### 5.2 `Parser.java` (≈ 550 líneas)

| Líneas aprox. | Título / método (buscar) | Qué hay |
|---|---|---|
| 1–83 | *(comentario inicial)* | La gramática completa, cómo funciona el descenso recursivo y el modo pánico; variables y constructor |
| 85–108 | `PUNTO DE ENTRADA` | `analizar()`: llama a `dome()` y revisa SIN-005 |
| 109–160 | `private Nodo dome` | Cabecera `dome ID {` y el ciclo de declaraciones y `every` (SIN-003, SIN-006) |
| 161–192 | `private Nodo declaracion` | `sensor/actuator tipo ID @ubic ;` (SIN-002) |
| 193–230 | `private Nodo every`, `private void bloque` | `every LIT_TIEMPO` y `{ instruccion* }` |
| 231–320 | `private Nodo instruccion` | Elige la instrucción, y las 4: `si()`, `activar()`, `desactivar()`, `mensaje()` |
| 322–422 | `PRECEDENCIA` | `condicion()`, `termino()`, `factor()`, `comparacion()`, `valor()` |
| 424–472 | `RECUPERACIÓN DE ERRORES` | `sincronizar()`, `saltarHastaLlaveAbierta()`, `cerrarBloque()` |
| 474–fin | `AYUDANTES` | `actual()`, `es()`, `avanzar()`, `esperar()`, los mensajes de error y las preguntas `esTipoDeSensor()`… |

**Orden para leerlo:**
1. El comentario de arriba (la gramática).
2. `AYUDANTES`, solo `actual()`, `es()`, `avanzar()` y `esperar()`.
3. Un método sencillo: `desactivar()` (3 líneas útiles: `deactivate ID ;`).
4. `declaracion()`, luego `dome()`.
5. Las condiciones.
6. Al final, la recuperación de errores.

**La regla para leer cualquier método del parser:**

| En la gramática | En el código |
|---|---|
| un token (`;`, `ID`, `{`) | `esperar(TipoToken.X, "…")` |
| otra regla (`condicion`) | una llamada al método (`condicion()`) |
| `X*` (se repite) | `while (…) { … }` |
| `[ X ]` (opcional) | `if (es(…)) { … }` |
| `A \| B` (alternativas) | `if (es(A)) … else if (es(B)) …` |

Ejemplo: `deactivate ID ;`

```java
private Nodo desactivar() {
    Token palabra = avanzar();                                               // deactivate
    Token actuador = esperar(TipoToken.ID, "el nombre del actuador ...");    // ID
    esperar(TipoToken.PUNTO_COMA, "';' al final de la instrucción");         // ;
    return new Nodo("deactivate", actuador.lexema(), palabra);               // el nodo del árbol
}
```

## 6. "¿Por qué tienen más carpetas que MatrixCore?"

| | MatrixCore | BioDome |
|---|---|---|
| Cómo se compila | `javac` / NetBeans, sin configuración | **Maven** (`pom.xml`) |
| Dónde está el código | Todo en la carpeta principal, sin `package` | `backend/src/main/java/bdl/…`, un paquete por fase |
| Dónde quedan los `.class` | Revueltos junto a los `.java` | Aparte, en `backend/target/` |
| Librerías | Copiadas a mano en `lib/` | Maven las descarga solo |
| Pruebas automáticas | No tiene | `src/test/…` (55 pruebas) |
| Interfaz | Swing, en el mismo programa Java | Página web aparte (`frontend/`) |

**Respuesta corta:** *"Usamos Maven, el estándar en proyectos Java profesionales. Exige `src/main/java` para el programa y `src/test/java` para las pruebas. A cambio corre las pruebas con un comando, descarga las librerías y separa lo que escribimos (`src/`) de lo que se genera al compilar (`target/`). Además, cada carpeta es un paquete: `lexer` es la fase 1, `parser` la fase 2 y `api` el servidor."*

Más detalle en [16](16-recorrido-del-codigo.md) §2 y §3.

## 7. Otras preguntas probables

| Pregunta | Respuesta |
|---|---|
| ¿Qué es un lexema y qué es un token? | El lexema es el texto tal cual (`"30C"`). El token es su clasificación (`LIT_TEMP`). Varios lexemas pueden ser el mismo token (`30C`, `25.5C`) |
| ¿Qué es la coincidencia más larga? | Tomar siempre el token más largo posible: `sensorAgua` es un `ID`, `>=` es un solo operador, `//` es comentario y no dos `/` |
| ¿Por qué el error de `;` sale en la línea de abajo? | El parser solo se da cuenta cuando lee el siguiente token, y ese está en la línea de abajo |
| ¿El lexer se detiene en el primer error? | No: lo anota, descarta lo leído y sigue. El parser igual (modo pánico) |
| ¿Por qué `-5C` son dos tokens? | El léxico no sabe si es signo o resta. Lo decide el sintáctico en `valor()` |
| ¿Qué diferencia hay entre un error léxico y uno sintáctico? | Léxico: una **palabra** mal escrita (`#`, `@a1`, `"sin cerrar`). Sintáctico: palabras bien escritas en **orden** equivocado (falta `;`, `sensor` con tipo de actuador) |
| ¿Detecta si uso un sensor que no declaré? | No. Eso es análisis semántico, que está fuera del alcance del proyecto (doc 14 §8) |
| ¿Cuántos estados tiene el AFD unido? | 157 (q0 … q156), en el doc 05 §5.8 |
| ¿Cómo saben que el código hace lo que dicen los autómatas? | Con las 55 pruebas automáticas (`mvn test`), que usan los ejemplos de los documentos |
