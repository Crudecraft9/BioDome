# 16 · Recorrido del código: qué hace cada carpeta y cada archivo

> **Para qué sirve:** para entender (y poder explicar) **todo** el código del proyecto: qué es cada carpeta, qué hace cada archivo, qué métodos tiene y cómo se conectan entre sí.
> **Cómo leerlo:** primero el mapa (§1) y el viaje de un programa (§4). Después, cada archivo en el orden de §5 y §6.

## 1. Mapa del proyecto

✍️ = lo escribimos nosotros (se explica) · ⚙️ = lo genera una herramienta (**no** se toca ni se explica)

```
BioDome/
├── README.md                       ✍️ cómo instalar, correr y probar
├── .gitignore                      ✍️ qué carpetas NO se suben a git
├── docs/                           ✍️ toda la especificación (01 … 16)
├── ejemplos/Invernadero.bdl        ✍️ programa BDL de ejemplo
│
├── backend/                        ← el COMPILADOR (Java)
│   ├── pom.xml                     ✍️ configuración de Maven: versión de Java y librerías
│   ├── src/                        ✍️ CÓDIGO FUENTE (lo que escribimos)
│   │   ├── main/java/bdl/          ✍️ el programa
│   │   │   ├── api/                ✍️ el servidor web
│   │   │   │   └── Servidor.java
│   │   │   ├── lexer/              ✍️ FASE 1: analizador léxico
│   │   │   │   ├── TipoToken.java
│   │   │   │   ├── PalabrasReservadas.java
│   │   │   │   ├── Lexer.java
│   │   │   │   ├── Token.java
│   │   │   │   ├── Simbolo.java
│   │   │   │   ├── ErrorLexico.java
│   │   │   │   └── ResultadoLexico.java
│   │   │   └── parser/             ✍️ FASE 2: analizador sintáctico
│   │   │       ├── Parser.java
│   │   │       ├── Nodo.java
│   │   │       ├── Declaracion.java
│   │   │       ├── ErrorSintactico.java
│   │   │       └── ResultadoSintactico.java
│   │   └── test/java/bdl/          ✍️ las pruebas automáticas
│   │       ├── lexer/LexerTest.java
│   │       └── parser/ParserTest.java
│   └── target/                     ⚙️ lo que genera Maven al compilar (ver §2)
│
└── frontend/                       ← el IDE (página web)
    ├── index.html                  ✍️ la estructura de la página
    ├── package.json                ✍️ nombre del proyecto y herramientas (Vite, TypeScript)
    ├── tsconfig.json               ✍️ cómo revisar el TypeScript
    ├── vite.config.ts              ✍️ el servidor de desarrollo y el proxy a Java
    ├── src/                        ✍️ CÓDIGO FUENTE del IDE
    │   ├── main.ts                 ✍️ punto de entrada: qué pasa al pulsar Analizar
    │   ├── api.ts                  ✍️ habla con el backend
    │   ├── editor.ts               ✍️ el editor de código
    │   ├── resaltado.ts            ✍️ los colores del editor
    │   ├── tablas.ts               ✍️ las pestañas de resultados y el árbol
    │   └── style.css               ✍️ colores y acomodo
    ├── package-lock.json           ⚙️ versiones exactas instaladas (lo escribe npm)
    ├── node_modules/               ⚙️ librerías descargadas por npm
    └── dist/                       ⚙️ versión final de la página (npm run build)
```

**Regla rápida:** todo lo que se explica está en `backend/src/` y `frontend/src/`, más los archivos de configuración. **Nunca** se explica ni se abre lo que está en `target/`, `node_modules/` o `dist/`.

## 2. La carpeta `target/` y los `.class` ("Error while getting decompiled source")

**Qué es:** cuando corren `mvn compile` (o `mvn test`, o `mvn compile exec:java`), Maven traduce cada `.java` a un `.class` y los guarda en `target/`. El `.class` es **bytecode**: el "código máquina" de Java, que lee la JVM y no las personas.

```
backend/src/main/java/bdl/lexer/ErrorLexico.java     ← lo escribimos (texto)
              │  mvn compile  (javac)
              ▼
backend/target/classes/bdl/lexer/ErrorLexico.class   ← lo genera Maven (binario)
```

**Por qué sale "Error while getting decompiled source":** un `.class` no es texto. Al abrirlo, el editor intenta **descompilarlo** (adivinar el `.java` de donde salió) y a veces no puede. **Es normal y no es un error del proyecto.** El código que hay que leer es el `.java` de `src/`.

| Carpeta dentro de `target/` | Qué guarda |
|---|---|
| `classes/bdl/…` | Los `.class` del programa (uno por cada `.java` de `src/main`) |
| `test-classes/bdl/…` | Los `.class` de las pruebas |
| `surefire-reports/` | Los resultados de `mvn test` (cuántas pruebas pasaron), en `.txt` y `.xml` |
| `maven-status/`, `generated-sources/` | Notas internas de Maven |

**¿Por qué hay `.class` con `$`?** Como `Servidor$PeticionAnalisis.class` o `Parser$ErrorDeSintaxis.class`. Son **clases internas**: un `record` o una `class` declarada *dentro* de otra. Java les da su propio `.class` con el nombre `Externa$Interna`.

**Qué hacer con `target/`:**
- **No editar nada ahí.** Se sobrescribe en cada compilación.
- **Se puede borrar sin miedo:** se vuelve a crear con `mvn compile`. Para borrarla:

```powershell
mvn -f backend/pom.xml clean
```

- **No se sube a git:** está en `.gitignore`, junto con `node_modules/` y `dist/`.

Lo mismo pasa en el frontend: `node_modules/` (librerías que descarga `npm install`) y `dist/` (lo que genera `npm run build`) también son generadas.

## 3. ¿Por qué tantas carpetas? (`src/main/java/bdl/…`)

Es la **convención de Maven**: todos los proyectos Java con Maven se acomodan igual. Así cualquier IDE (IntelliJ, NetBeans, VS Code) los abre sin configurar nada.

| Carpeta | Significa |
|---|---|
| `src` | *source*: código fuente |
| `main` | el programa de verdad |
| `test` | las pruebas automáticas (no van en el programa final) |
| `java` | en qué lenguaje está escrito |
| `bdl` | el **paquete** raíz: todo nuestro código empieza con `package bdl…` |
| `api`, `lexer`, `parser` | un **subpaquete** por responsabilidad |

En Java, **cada carpeta es un paquete**. Por eso `Lexer.java` empieza con `package bdl.lexer;`, y `Servidor.java` lo usa con `import bdl.lexer.Lexer;`.

**¿Por qué MatrixCore tiene todo en la carpeta principal?** Porque se compila con `javac`/NetBeans sin Maven y sin paquetes: los `.java` y los `.class` quedan juntos, y las librerías se copian a mano en `lib/`. La comparación completa y la respuesta para la exposición están en [17](17-preguntas-donde-esta-cada-cosa.md) §6.

**Por qué un paquete por fase:** cada carpeta es una fase del compilador. `lexer` no sabe que existe `parser`; `parser` solo usa los `Token` del lexer; `api` junta las dos. Si algo falla en el árbol, se busca en `parser/`; si falla un token, en `lexer/`.

## 4. El viaje de un programa: qué pasa al pulsar **Analizar**

Este es el recorrido completo, archivo por archivo. Es la mejor forma de explicar cómo se conecta todo.

```
 NAVEGADOR (frontend, TypeScript)                        SERVIDOR (backend, Java)
 ───────────────────────────────                         ─────────────────────────
 1. main.ts      analizar()
       │  toma el código con obtenerCodigo()  (editor.ts)
 2. api.ts       analizarCodigo(codigo)
       │  fetch POST /api/analizar  { "codigo": "dome X {…}" }
 3. vite.config.ts  proxy: reenvía /api → localhost:7070  ──────►  4. Servidor.java   app.post("/api/analizar")
                                                                        │
                                                                   5. Lexer.java      analizar()
                                                                        │   texto → tokens + errores LEX + símbolos
                                                                   6. Parser.java     analizar()
                                                                        │   tokens → árbol + errores SIN + declaraciones
                                                                   7. Servidor.java   ctx.json(...)  → JSON
 8. api.ts       recibe el JSON  ◄─────────────────────────────────────┘
 9. main.ts      mostrarResultado()
       │
10. tablas.ts    mostrarTokens, mostrarSimbolos, mostrarArbol, mostrarErrores
                 → se llenan las pestañas
```

Además, **mientras se escribe**, sin ir al backend: `editor.ts` llama a `colorearCodigo()` de `resaltado.ts` en cada tecla, y el código se pinta.

---

## 5. Backend, archivo por archivo

Orden sugerido: primero los datos (qué es un token), luego el lexer, luego el parser, al final el servidor que los une.

### 5.1 Paquete `bdl.lexer` (fase 1: análisis léxico)

#### `TipoToken.java` — la lista de todos los tokens

| | |
|---|---|
| **Qué es** | Un `enum`: un tipo con un número fijo de valores. Cada valor es una clase de token: `PR_DOME`, `PR_SENSOR`, …, `ID`, `LIT_TEMP`, `OP_REL`, `LLAVE_A`, `EOF` |
| **Para qué** | Es el "catálogo" oficial de tokens. Lo usan el lexer, el parser, las pruebas y el IDE |
| **Qué guarda cada valor** | `palabra` (el texto, solo las reservadas: `"dome"`; las demás `null`) y `descripcion` (para la pestaña Palabras reservadas) |

| Método | Qué hace |
|---|---|
| `esReservada()` | `true` si el token tiene palabra propia, o sea, si es palabra reservada |
| `categoria()` | Dice el grupo: `PALABRA_RESERVADA`, `IDENTIFICADOR`, `LITERAL` (si el nombre empieza con `LIT_`), `OPERADOR` (`OP_`), `DELIMITADOR` o `FIN`. El IDE lo usa para el color |

**Frase para explicarlo:** *"Aquí están los 23 tokens de palabras reservadas y todos los demás. Si mañana agregamos una palabra, solo se agrega aquí."*

#### `PalabrasReservadas.java` — ¿este texto es reservado?

| Método | Qué hace |
|---|---|
| `buscar(texto)` | Recorre `TipoToken` y devuelve el token si el texto es una palabra reservada (`"dome"` → `PR_DOME`), o `null` si no (`"riego"` → `null`). Distingue mayúsculas (`equals`) |
| `todas()` | Devuelve la lista de las 23 reservadas (para `GET /api/reservadas`) |

**Frase:** *"No escribimos las palabras dos veces: las sacamos del enum."*

#### `Token.java`, `Simbolo.java`, `ErrorLexico.java`, `ResultadoLexico.java` — los datos

Los cuatro son `record`: clases que **solo guardan datos**. Java genera solo el constructor y los métodos para leerlos (`token.lexema()`, `error.linea()`…).

| Record | Campos | Es… |
|---|---|---|
| `Token` | `tipo`, `categoria`, `lexema`, `linea`, `columna` | Una palabra del programa ya clasificada. `sensor` en la línea 3 → `Token(PR_SENSOR, "PALABRA_RESERVADA", "sensor", 3, 5)` |
| `Simbolo` | `lexema`, `token`, `categoria`, `linea`, `columna`, `existe` | Una fila de la tabla de símbolos (cada lexema leído, válido o con error) |
| `ErrorLexico` | `codigo`, `mensaje`, `linea`, `columna` | Un error `LEX-001` … `LEX-007` |
| `ResultadoLexico` | `tokens`, `errores`, `simbolos` | La "caja" con todo lo que devuelve el lexer |

**Frase:** *"Estos campos son exactamente los que llegan al navegador en JSON."*

#### `Lexer.java` — el analizador léxico (el archivo más importante de la fase 1)

**Idea:** un **cursor** (`posicion`) recorre el texto carácter por carácter. Cada método `leerXxx()` es **un autómata** del doc 05: los comentarios `// q0 → q1` dicen en qué estado del diagrama va.

| Método | Qué hace | Autómata / doc |
|---|---|---|
| `Lexer(codigo)` | Constructor: guarda el texto. Si llega `null`, usa `""` | |
| `analizar()` | **Ciclo principal:** salta espacios y comentarios, pide el siguiente token, lo guarda; repite hasta el final. Agrega `EOF` y devuelve el `ResultadoLexico` | AFD unido (05 §5.8) |
| `siguienteToken()` | Mira el **primer carácter** y elige el autómata: letra → `leerPalabra`, dígito → `leerNumero`, `@` → `leerUbicacion`, `"` → `leerTexto`, operador → `leerOperador`, delimitador → `leerDelimitador`; cualquier otro → **LEX-001** | Estado `q0` |
| `leerPalabra()` | Lee letras, dígitos y `_`. Si es reservada devuelve `PR_…`; si no, `ID` | `L (L \| D)*` |
| `anotarEnTablaDeSimbolos(...)` | `analizar()` la llama con cada lexema leído: si hubo token lo agrega con `existe = true`; si hubo error, agrega lo que se leyó mal como `ERROR` con `existe = false` | doc 12 §4 |
| `leerNumero()` + `leerNumeroYUnidad()` | `leerNumeroYUnidad()` lee dígitos, decimales opcionales y la unidad: `C`, `%`, `lx`, `ms`, `s`, `min`, `h`, `ppm`; `25.` sin decimales → **LEX-005**. Después `leerNumero()` revisa que no venga nada pegado: si sigue una letra, dígito o `_` (`1temp`, `10m`) → **LEX-008** | Literales numéricos |
| `leerUbicacion()` | `@` + mayúscula + letras/dígitos con al menos un dígito. Si no → **LEX-004** | `LIT_UBICACION` |
| `leerTexto()` | De `"` a `"`. Acepta los escapes `\" \\ \n \t`; otro escape → **LEX-006**; sin cierre → **LEX-002** | `LIT_TEXTO` |
| `leerOperador()` | `< > <= >= == != = -> + - * /`. Un `!` solo → **LEX-003** | Operadores |
| `leerDelimitador()` | `{ } ( ) ; ,` | Delimitadores |
| `saltarEspaciosYComentarios()` | Se salta espacios, saltos de línea y comentarios `//` | Espacios y `//` |
| `saltarComentarioDeBloque()` | Se salta `/* … */`. Si no se cierra → **LEX-007** | Comentario de bloque |
| `esLetra`, `esDigito`, `esMayuscula`, `esEspacio`, `esInicioDeOperador`, `esDelimitador` | Preguntas sobre un carácter (las "clases de caracteres" de Σ, doc 04) | |
| `caracterActual()`, `mirar(n)`, `avanzar()`, `seAcabo()` | Manejo del cursor. `avanzar()` también actualiza **línea y columna**. `mirar(n)` ve adelante **sin avanzar** (así se hace el retroceso del autómata) | |
| `crearToken()`, `reportarError()` | Arman un `Token` o anotan un `ErrorLexico` | |

**Frase:** *"Cada autómata del PDF es un método. El lexer no se detiene en un error: lo anota y sigue."*

### 5.2 Paquete `bdl.parser` (fase 2: análisis sintáctico)

#### `Parser.java` — el analizador sintáctico (el archivo más importante de la fase 2)

**Idea:** **descenso recursivo**. Cada regla de la gramática (doc 14 §2) es un método con el mismo nombre. Otro cursor (`posicion`) recorre la **lista de tokens** (ya no caracteres).

| Método | Regla de la gramática | Qué hace |
|---|---|---|
| `Parser(tokens)` | | Guarda la lista de tokens (se asegura de que termine en `EOF`) |
| `analizar()` | `programa` | Llama a `dome()` y revisa que no haya nada después (**SIN-005**). Devuelve el `ResultadoSintactico` |
| `dome()` | `dome ID { declaracion* every* }` | Lee la cabecera; luego un ciclo: `sensor/actuator` → `declaracion()`, `every` → `every()`, otra cosa → **SIN-003**. Si una declaración va después de un `every` → **SIN-006** |
| `declaracion()` | `sensor tipo ID @ubic ;` | Revisa que el tipo corresponda (**SIN-002**), lee nombre, ubicación y `;`, y guarda una `Declaracion` |
| `every()` | `every LIT_TIEMPO bloque` | Lee el tiempo y llama a `bloque()` |
| `bloque(padre)` | `{ instruccion* }` | Ciclo de `instruccion()` hasta la `}`. Mete cada instrucción como hijo de `padre` |
| `instruccion()` | `if \| activate \| …` | Mira el token actual y llama a `si()`, `activar()`, `desactivar()` o `mensaje()`. Otra cosa → **SIN-003** |
| `si()` | `if ( condicion ) bloque [else bloque]` | Arma el nodo `if` con hijos `condición`, `entonces` y, si hay, `sino` |
| `activar()`, `desactivar()`, `mensaje()` | `activate …`, `deactivate …`, `alert/log …` | Cada uno lee sus tokens y termina con `;` |
| `condicion()`, `termino()`, `factor()` | `or`, `and`, `not/()/true/false` | Los tres niveles hacen la **precedencia**: `not` > `and` > `or` |
| `comparacion()` | `valor OP_REL valor` | Sin operador → **SIN-004** |
| `valor()` | `ID \| [-] numero` | Junta el `-` con el número (`-5C`). Otra cosa → **SIN-004** |
| `sincronizar()` | | **Modo pánico:** después de un error, salta hasta `;`, `}` o el inicio de otra instrucción |
| `saltarHastaLlaveAbierta()`, `cerrarBloque()` | | Recuperación especial para no perder bloques |
| `actual()`, `es(tipo)`, `avanzar()`, `esperar(tipo, "…")` | | La caja de herramientas: `esperar` avanza si el token es el esperado, o reporta **SIN-001** |
| `error()`, `anotarEsperado()`, `reportar()`, `describir()` | | Arman el mensaje "Se esperaba X y llegó Y" |
| `esTipoDeSensor`, `esTipoDeActuador`, `esNumero`, `empiezaInstruccion` | | Preguntas sobre un tipo de token |
| `ErrorDeSintaxis` (clase interna) | | El "aviso" que se lanza con `throw` para salir de una regla cuando hay un error |

**Frase:** *"Leer este archivo es leer la gramática: cada `→` es un método, cada `*` es un `while`, cada `[ ]` es un `if`."*

#### `Nodo.java`, `Declaracion.java`, `ErrorSintactico.java`, `ResultadoSintactico.java` — los datos

| Record | Campos | Es… |
|---|---|---|
| `Nodo` | `tipo`, `valor`, `linea`, `columna`, `hijos` | Un nodo del árbol. `hijos` es la lista de nodos que están **dentro**. Método `agregar(hijo)` |
| `Declaracion` | `nombre`, `categoria`, `tipo`, `ubicacion`, `linea` | Lo que el parser sabe de cada nombre declarado (completa la tabla de símbolos) |
| `ErrorSintactico` | `codigo`, `mensaje`, `linea`, `columna` | Un error `SIN-001` … `SIN-006` |
| `ResultadoSintactico` | `arbol`, `derivacion`, `errores`, `declaraciones` | La "caja" con todo lo que devuelve el parser |

### 5.3 Paquete `bdl.api`

#### `Servidor.java` — la puerta entre el navegador y el compilador

**Por qué existe:** el navegador no puede ejecutar Java. Por eso el compilador corre como un pequeño **servidor web** (con la librería Javalin), y el IDE le manda el código por internet local (HTTP).

| Parte | Qué hace |
|---|---|
| `PUERTO = 7070` | El "número de puerta" donde escucha. Si otro programa ya lo usa: error *Port already in use* (README §9) |
| `record PeticionAnalisis(codigo)` | La forma del JSON que llega: `{ "codigo": "…" }` |
| `record ResultadoAnalisis(lexico, sintactico)` | La forma del JSON que responde `/api/analizar` |
| `record PalabraReservada(…)` | Cada elemento de `/api/reservadas` |
| `main()` | Arranca el servidor y define las **rutas**: |
| → `POST /api/lex` | Solo el léxico |
| → `POST /api/analizar` | Léxico **y luego** sintáctico (la que usa el IDE): `new Lexer(codigo).analizar()` → `new Parser(tokens).analizar()` |
| → `GET /api/reservadas` | La lista de las 23 palabras |

`ctx.bodyAsClass(...)` convierte el JSON que llega en un objeto Java, y `ctx.json(...)` convierte la respuesta en JSON. Lo hace la librería Jackson, sin que escribamos nada.

### 5.4 Las pruebas (`src/test/java/bdl/`)

| Archivo | Qué prueba | Cuántas |
|---|---|---|
| `lexer/LexerTest.java` | Cada autómata (palabras, números, ubicaciones, textos, operadores…) y cada error LEX | 29 |
| `parser/ParserTest.java` | Cada regla de la gramática, la precedencia, el árbol, el árbol de derivación y cada error SIN | 30 |

Cada método con `@Test` le da un código al compilador y revisa el resultado con `assertEquals(esperado, obtenido)`. Se corren con `mvn test`. La guía completa está en [13](13-como-probar.md).

### 5.5 `pom.xml` — la configuración de Maven

| Parte | Para qué |
|---|---|
| `maven.compiler.release 21` | Compilar para Java 21 |
| `javalin` | La librería del servidor web |
| `jackson-databind` | Convierte objetos Java ↔ JSON |
| `slf4j-simple` | Los mensajes `INFO …` que salen en la terminal al arrancar |
| `junit-jupiter` (scope `test`) | Las pruebas automáticas; solo se usa en `mvn test` |
| `exec-maven-plugin` con `mainClass bdl.api.Servidor` | Lo que hace funcionar `mvn exec:java`: arranca `Servidor.main()` |

Maven descarga estas librerías solo, la primera vez, y las guarda en `~/.m2` (por eso esa vez tarda más).

---

## 6. Frontend, archivo por archivo

Orden sugerido: la página (`index.html`), quién manda (`main.ts`), y luego cada ayudante.

| Archivo | Qué es | Funciones principales |
|---|---|---|
| **`index.html`** | La estructura de la página: el botón **Analizar**, el editor (números de línea + capa de colores + `<textarea>`) y las 5 pestañas con sus tablas vacías | — |
| **`src/main.ts`** | **Punto de entrada.** Junta las piezas y dice qué pasa al pulsar Analizar | `analizar()`: manda el código y espera la respuesta (`async/await`). `mostrarResultado()`: reparte la respuesta a las tablas y escribe el resumen de arriba. `cargarPalabrasReservadas()`: pide la lista de reservadas para la pestaña y para los colores. Al final del archivo: lo que se ejecuta al abrir la página |
| **`src/api.ts`** | **El único archivo que habla con el backend.** Las `interface` copian la forma de los records de Java (`Token`, `Nodo`, `ErrorSintactico`…) | `analizarCodigo()` → `POST /api/analizar`. `analizarLexico()` → `POST /api/lex`. `obtenerPalabrasReservadas()` → `GET /api/reservadas`. Las tres usan `fetch` |
| **`src/editor.ts`** | El editor de código (panel izquierdo) | `obtenerCodigo()` / `ponerCodigo()`: leer y escribir el texto. `iniciarEditor()`: Tab = 4 espacios, Ctrl+Enter = analizar, desplazamiento sincronizado. `irALinea()`: mover el cursor al dar clic en un token o error. `actualizar()`: números de línea + colores en cada tecla |
| **`src/resaltado.ts`** | Los colores mientras se escribe (como MatrixCore). Es un **mini lexer** que solo elige colores, no reporta errores | `colorearCodigo(texto)`: recorre el texto y devuelve HTML con `<span class="c-reservada">`, `c-numero`, `c-texto`, `c-comentario`, `c-ubicacion`. `ponerPalabrasReservadas()`: recibe la lista del backend. `escapar()`: cambia `< > &` para que no se interpreten como HTML |
| **`src/tablas.ts`** | Las pestañas de resultados (panel derecho) | `mostrarTokens()`, `mostrarSimbolos()` (junta los símbolos del léxico con las declaraciones del parser), `mostrarErrores()` (LEX en ámbar, SIN en rojo), `mostrarPalabrasReservadas()`, `mostrarArbol()` + `dibujarNodo()` (recursiva, dibuja `├─ └─ │`), `iniciarPestanas()`. Ayudantes: `vaciarTabla()`, `agregarFila()`, `ponerContador()` |
| **`src/style.css`** | Tema oscuro, acomodo en dos columnas, colores por categoría de token, colores del editor y del árbol | — |
| **`vite.config.ts`** | Configura **Vite**, el servidor de desarrollo del IDE (puerto 5173). Su **proxy** reenvía todo lo que empiece con `/api` a Java en el 7070. Así el navegador cree que todo viene del mismo sitio | — |
| **`package.json`** | Nombre del proyecto y sus herramientas (`vite`, `typescript`). Sus `scripts` son los comandos: `npm run dev` arranca Vite, `npm run build` genera `dist/` | — |
| **`tsconfig.json`** | Reglas de TypeScript. `strict: true` hace que avise si usamos mal un tipo. `npx tsc --noEmit` revisa todo sin generar archivos | — |

**¿Por qué TypeScript y no JavaScript?** Es JavaScript con **tipos**. Si `api.ts` dice que un `Token` tiene `linea: number`, y en otro archivo escribimos `token.linia`, TypeScript avisa del error antes de abrir la página.

---

## 7. Otros archivos

| Archivo | Qué es |
|---|---|
| `.gitignore` | Lista de lo que git **no** sube: `backend/target/`, `frontend/node_modules/`, `frontend/dist/`, `*.class` y las carpetas de configuración de los IDE (`.vscode/`, `.idea/`) |
| `.claude/launch.json` | Configuración para que Claude pueda arrancar el backend y el IDE y probarlos. No hace falta explicarlo |
| `ejemplos/Invernadero.bdl` | Programa BDL completo. Lo usa la prueba `elEjemploInvernaderoNoTieneErrores` |
| `docs/img/…` y `docs/*.pdf` | Los autómatas dibujados y los PDF, generados con scripts de Python (doc 11) |

## 8. Cómo repartir la explicación (4 integrantes)

Es una versión actualizada del guion del doc [10](10-guia-exposicion.md), que solo llegaba al léxico.

| Parte | Quién | Archivos | Idea central |
|---|---|---|---|
| 1. El lenguaje y la estructura | Integrante 1 | Este doc §1–§4, `docs/`, `ejemplos/` | Qué es BDL; mapa de carpetas; el viaje de un programa |
| 2. Análisis léxico | Integrante 2 | `TipoToken`, `PalabrasReservadas`, `Token`, `Lexer`, `LexerTest` | Cada autómata es un método; cursor, línea y columna; errores LEX |
| 3. Análisis sintáctico | Integrante 3 | `Parser`, `Nodo`, `Declaracion`, `ParserTest` | Cada regla es un método; precedencia; árbol; modo pánico; errores SIN |
| 4. Conexión y demo | Integrante 4 | `Servidor`, `api.ts`, `main.ts`, `tablas.ts`, `editor.ts`, `resaltado.ts` | Por qué hay servidor; JSON; proxy; demo con los ejemplos del doc [15](15-ejemplos-para-la-demo.md) |

## 9. Conceptos de programación que aparecen

| Concepto | Dónde | En una frase |
|---|---|---|
| `package` / `import` | Todos los `.java` | El paquete es la carpeta; `import` trae una clase de otro paquete |
| `enum` | `TipoToken` | Tipo con valores fijos, cada uno con sus datos |
| `record` | `Token`, `Nodo`, `Simbolo`… | Clase que solo guarda datos; Java escribe el constructor y los métodos para leerlos |
| `static` | `PalabrasReservadas.buscar()` | Se usa sin crear un objeto: `PalabrasReservadas.buscar("dome")` |
| `List`, `ArrayList`, `Map`, `LinkedHashMap` | Lexer, Parser | Listas y tablas de "nombre → dato" (la tabla de reservadas es un `Map`; la de símbolos, una `List`) |
| `throw` / `try` / `catch` | `Parser` | Salir de golpe de una regla cuando hay un error y atraparlo donde se recupera |
| Recursividad | `Parser` (`factor()` llama a `factor()`), `dibujarNodo()` | Un método que se llama a sí mismo, para cosas que tienen partes dentro de partes (árboles) |
| `@Test`, `assertEquals` | Pruebas | Método que revisa solo que el resultado sea el esperado |
| `interface` (TypeScript) | `api.ts` | Describe la forma de un objeto (qué campos tiene y de qué tipo) |
| `async` / `await` / `fetch` | `api.ts`, `main.ts` | Pedir algo al servidor y esperar la respuesta sin congelar la página |
| `export` / `import` (TypeScript) | Todos los `.ts` | Compartir funciones entre archivos |
| JSON | Entre `api.ts` y `Servidor.java` | El formato de texto en que viajan los datos: `{ "codigo": "…" }` |
| HTTP, ruta (*endpoint*), puerto | `Servidor.java`, `vite.config.ts` | `POST /api/analizar` en el puerto 7070 es "la puerta" donde el compilador recibe código |
