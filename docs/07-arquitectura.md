# 07 · Arquitectura del compilador

## Visión general

```mermaid
flowchart LR
    U[Usuario] -->|escribe código .bdl| F[Frontend<br/>Vite + TypeScript<br/>:5173]
    F -->|POST /api/lex<br/>JSON| B[Backend<br/>Java + Javalin<br/>:7070]
    B --> L[Lexer]
    L -->|tokens, errores,<br/>símbolos| B
    B -->|JSON| F
    F -->|tablas| U
```

En desarrollo, Vite redirige `/api/*` al puerto 7070 (`frontend/vite.config.ts`), así que el navegador solo habla con `localhost:5173`.

## Fases del compilador

| Fase | Entrada | Salida | Estado |
|---|---|---|---|
| 1. Análisis léxico | Texto fuente | Tokens + tabla de símbolos + errores léxicos | ✅ |
| 2. Análisis sintáctico | Tokens | Árbol sintáctico + errores sintácticos + declaraciones ([14](14-analizador-sintactico.md)) | ✅ |
| 3. Análisis semántico | AST | AST validado (tipos/unidades, declaraciones) | — fuera del alcance |
| 4. Simulación / ejecución | AST | Estado del domo, alertas, registros | — fuera del alcance |

## Backend (`backend/`)

| Paquete / clase | Responsabilidad |
|---|---|
| `bdl.lexer.TipoToken` | Enum de todos los tipos de token. Cada palabra reservada guarda su lexema y descripción. |
| `bdl.lexer.PalabrasReservadas` | Mapa `lexema → TipoToken` construido del enum. |
| `bdl.lexer.Lexer` | Recorre el fuente carácter por carácter; produce `ResultadoLexico`. |
| `bdl.lexer.Token` | `(tipo, categoria, lexema, linea, columna)`. |
| `bdl.lexer.Simbolo` | `(lexema, token, categoria, linea, columna, existe)`: una fila por cada lexema leído. |
| `bdl.lexer.ErrorLexico` | `(codigo, mensaje, linea, columna)`. |
| `bdl.lexer.ResultadoLexico` | `(tokens, errores, simbolos)` — es exactamente lo que devuelve la API. |
| `bdl.api.Servidor` | Servidor HTTP Javalin con los endpoints. |

**Dependencias:** Javalin 6.3 (HTTP), Jackson 2.17 (JSON), SLF4J simple (logs), JUnit 5 (pruebas).

### Herramienta de construcción: por qué Maven

Una herramienta de construcción descarga las librerías (Javalin, Jackson, JUnit), compila, corre las pruebas y arranca el programa con un solo comando, igual en todas las computadoras del equipo.

| Opción | Pros | Contras | ¿Para nosotros? |
|---|---|---|---|
| **Maven** (`pom.xml`) | Estándar más extendido; configuración declarativa en XML (se lee como lista de dependencias); lo abren directo IntelliJ, NetBeans, Eclipse y VS Code; ya estaba instalado | XML verboso; menos flexible para tareas personalizadas | ✅ **Elegido** |
| **Gradle** (`build.gradle`) | Más rápido en proyectos grandes; scripts más cortos; es el de Android | Se configura con código (Groovy/Kotlin), errores más difíciles de entender; más pesado de arrancar | Buena alternativa, pero más curva de aprendizaje |
| **`javac` a mano / proyecto de NetBeans o IntelliJ** | Cero configuración; es como está MatrixCore | Hay que descargar y copiar los `.jar` a mano (como `lib/flatlaf-3.7.jar`); cada IDE guarda el proyecto distinto; sin pruebas automáticas fáciles | ❌ No escala con 4 personas y dependencias |
| **Ant** | Antecesor de Maven | Prácticamente en desuso, sin manejo automático de dependencias | ❌ |

**Cambiar a Gradle** es posible más adelante sin tocar el código fuente: solo se reemplaza `pom.xml` por `build.gradle` (la estructura `src/main/java` y `src/test/java` es la misma en ambos).

Cada fase vive en su paquete: `bdl.lexer` y `bdl.parser`. La ruta `POST /api/analizar` (en `Servidor.java`) las corre en cadena: primero el `Lexer`, y sus tokens pasan al `Parser`.

## Frontend (`frontend/`)

| Archivo | Responsabilidad |
|---|---|
| `index.html` | Estructura: editor + pestañas (Tokens, Símbolos, Árbol, Errores, Palabras reservadas). |
| `src/main.ts` | Punto de entrada: junta las piezas y define qué pasa al pulsar *Analizar*. |
| `src/api.ts` | **Único archivo que habla con el backend.** Interfaces que copian los records de Java + funciones `fetch`. |
| `src/editor.ts` | El editor: números de línea, Tab, Ctrl+Enter, ir a línea/columna. |
| `src/resaltado.ts` | Colores del código mientras se escribe (palabras reservadas, números, textos, ubicaciones, comentarios), con los colores del editor de MatrixCore. Usa dos capas: un `<pre>` pintado debajo y el `<textarea>` con letra transparente encima. |
| `src/tablas.ts` | Dibuja las tablas de resultados y el árbol sintáctico, y controla las pestañas. |
| `src/style.css` | Tema oscuro; colores por categoría de token. |
| `vite.config.ts` | Proxy: reenvía `/api/*` al backend en `:7070`. |

Detalle de la comunicación: [09-conexion-backend-frontend.md](09-conexion-backend-frontend.md).

Sin frameworks (TypeScript puro + Vite) para que sea fácil de entender. Si crece, se puede migrar a React y usar Monaco (el editor de VS Code) para resaltado de sintaxis.

## Contrato de la API

### `POST /api/lex`

Petición:
```json
{ "codigo": "sensor temperature temp" }
```

Respuesta:
```json
{
  "tokens": [
    { "tipo": "PR_SENSOR", "categoria": "PALABRA_RESERVADA", "lexema": "sensor", "linea": 1, "columna": 1 },
    { "tipo": "PR_TEMPERATURE", "categoria": "PALABRA_RESERVADA", "lexema": "temperature", "linea": 1, "columna": 8 },
    { "tipo": "ID", "categoria": "IDENTIFICADOR", "lexema": "temp", "linea": 1, "columna": 20 },
    { "tipo": "EOF", "categoria": "FIN", "lexema": "", "linea": 1, "columna": 24 }
  ],
  "errores": [],
  "simbolos": [
    {"lexema":"sensor","token":"PR_SENSOR","categoria":"PALABRA_RESERVADA","linea":1,"columna":1,"existe":true},
    {"lexema":"temperature","token":"PR_TEMPERATURE","categoria":"PALABRA_RESERVADA","linea":1,"columna":8,"existe":true},
    {"lexema":"temp","token":"ID","categoria":"IDENTIFICADOR","linea":1,"columna":20,"existe":true}
  ]
}
```

### `GET /api/reservadas`

```json
[ { "palabra": "dome", "token": "PR_DOME", "descripcion": "Declara un ecosistema artificial." }, ... ]
```

> Si se cambia un record de Java, actualizar también la interfaz equivalente en `frontend/src/api.ts`.

## Proyectos de referencia

En la carpeta padre hay dos compiladores de otros equipos que sirvieron de referencia:

| Proyecto | Lenguaje | Qué tomamos como idea |
|---|---|---|
| MatrixCore | Java + Swing | Tabla de tokens y de errores en la UI, árbol sintáctico visual, parser LL(1) |
| GameScript | Python + Tkinter | Lexer carácter por carácter con línea/columna, catálogo de errores con sugerencias, parser descendente recursivo |
