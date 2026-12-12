# 10 · Guía para la exposición y el video

> **Nota (2026-12-09):** esta guía se escribió cuando solo existía el léxico. El recorrido completo del código, con el sintáctico y un reparto actualizado en 4 partes, está en [16](16-recorrido-del-codigo.md).

Guion para explicar el proyecto en clase o en video. Está dividido en **4 partes, una por integrante**, de unos 3–4 minutos cada una.

> Antes de empezar: tener abiertos el backend (`mvn compile exec:java`), el frontend (`npm run dev`) y http://localhost:5173 en el navegador. Ver el [README](../README.md#5-ejecutar).

---

## Mapa del código (para mostrar al inicio)

```
                 FRONTEND (navegador)                         BACKEND (Java)
 ┌──────────────────────────────────────────┐      ┌────────────────────────────────┐
 │ editor.ts  ── el usuario escribe código  │      │ Servidor.java  ── recibe HTTP  │
 │     │                                    │      │     │                          │
 │ main.ts    ── botón "Analizar"           │ HTTP │     ▼                          │
 │     │                                    │ JSON │ Lexer.java     ── el analizador│
 │ api.ts     ── fetch('/api/lex') ─────────┼─────►│     │  usa                     │
 │     ▲                                    │      │     ├─ PalabrasReservadas.java │
 │     └──────────── respuesta ─────────────┼◄─────┤     └─ TipoToken.java          │
 │ tablas.ts  ── muestra tokens y símbolos  │      │ Token / Simbolo / ErrorLexico  │
 └──────────────────────────────────────────┘      └────────────────────────────────┘
```

Solo hay **12 archivos de código**: 8 en Java y 4 en TypeScript (más `LexerTest.java` con las pruebas).

---

## Parte 1 — El lenguaje (integrante 1)

**Qué mostrar:** [01-descripcion-del-lenguaje.md](01-descripcion-del-lenguaje.md) y [02-palabras-reservadas.md](02-palabras-reservadas.md).

**Qué decir:**

1. *Qué es BioDome:* un lenguaje para automatizar invernaderos y domos (sensores, actuadores, reglas).
2. *Por qué hace falta:* mostrar la comparación de C para Arduino contra BDL (sección 2 de 01).
3. *Las 23 palabras reservadas*, por grupo: estructura (`dome`, `sensor`, `actuator`), tipos de sensor, tipos de actuador, acciones, control y lógicos.
4. *El programa de ejemplo* (`ejemplos/Invernadero.bdl`) explicado en español.

---

## Parte 2 — Los tokens en Java (integrante 2)

**Qué mostrar, en este orden:**

### 2.1 `TipoToken.java` — la lista de tokens

```java
PR_DOME("dome", "Declara un ecosistema artificial."),
```

- *"Un `enum` es una lista cerrada de valores. Cada palabra reservada tiene su nombre de token, cómo se escribe y una descripción."*
- *"`ID` es para los nombres que pone el usuario; los números con unidad, ubicaciones y textos son literales, y lo que no pertenece al lenguaje se reporta como error léxico (LEX-001 … LEX-008)."*

### 2.2 `PalabrasReservadas.java` — buscar si un texto es reservado

```java
for (TipoToken tipo : TipoToken.values()) {
    if (tipo.esReservada() && tipo.palabra().equals(texto)) {
        return tipo;
    }
}
return null;
```

- *"Recorre la lista de tokens; si encuentra uno cuya palabra es igual al texto, lo devuelve. Si no, devuelve null: no es reservada."*
- *"Usamos `equals`, que distingue mayúsculas: `dome` es reservada pero `Dome` no."*

### 2.3 `Token.java`, `Simbolo.java`, `ErrorLexico.java` — los datos

- *"Son `record`: clases que solo guardan datos. Un token guarda su tipo, categoría, lexema, línea y columna."*
- Mostrar el ejemplo del comentario de `Token.java`.

---

## Parte 3 — El analizador léxico (integrante 3)

**Qué mostrar:** `Lexer.java` y la sección 5.1 de [05-automatas.md](05-automatas.md).

### 3.1 La idea: un cursor que recorre el texto

```java
private final String codigo;   // el programa completo
private int posicion = 0;      // índice del carácter que toca leer
private int linea = 1;
private int columna = 1;
```

- *"El lexer lee el código carácter por carácter con un cursor, y va contando línea y columna para poder decir dónde está cada token."*

### 3.2 El ciclo principal — `analizar()`

```java
while (true) {
    saltarEspacios();
    if (seAcabo()) break;
    Token token = siguienteToken();
    tokens.add(token);
}
```

- *"Mientras quede texto: se salta los espacios, lee un token y lo guarda. Al final agrega EOF."*

### 3.3 Decidir qué token empieza — `siguienteToken()`

- *"Mira el primer carácter. Si es letra, es una palabra. Lo demás todavía está marcado como TODO porque el equipo no lo ha especificado."*

### 3.4 El autómata de palabras — `leerPalabra()`

Mostrar el AFD al lado del código:

```
q0 ──letra──► (q1) ◄─┐  letra, dígito
                └────┘
```

```java
texto = texto + avanzar();                        // q0 → q1
while (!seAcabo() && (esLetra(caracterActual()) || esDigito(caracterActual()))) {
    texto = texto + avanzar();                    // q1 → q1
}
```

- *"La primera letra nos lleva de q0 a q1. Mientras sigan letras o dígitos nos quedamos en q1. q1 es de aceptación."*
- *"Al terminar buscamos el texto en la tabla de reservadas: si está, es palabra reservada; si no, es identificador. Cada token que aceptamos, sea cual sea, lo anotamos en la tabla de símbolos."*
- *"Por eso `sensorAgua` es un identificador: el autómata lee la palabra completa antes de buscarla (coincidencia más larga)."*

### 3.5 Las pruebas — `LexerTest.java`

- Correr `mvn test` en vivo y mostrar `Tests run: 29` (léxico) y `Tests run: 26` (sintáctico), con `Failures: 0`.
- Leer una prueba, por ejemplo `palabraMasLargaQueReservadaEsIdentificador`.

---

## Parte 4 — Conexión y demo del IDE (integrante 4)

**Qué mostrar:** [09-conexion-backend-frontend.md](09-conexion-backend-frontend.md), `Servidor.java`, `api.ts` y el IDE.

### 4.1 Por qué hay un servidor

- *"El navegador no puede ejecutar Java. Por eso el compilador corre como un servidor web pequeño en el puerto 7070, y la página le manda el código por HTTP."*

### 4.2 El backend recibe — `Servidor.java`

```java
app.post("/api/lex", ctx -> {
    PeticionAnalisis peticion = ctx.bodyAsClass(PeticionAnalisis.class); // 1. JSON → Java
    ResultadoLexico resultado = new Lexer(peticion.codigo()).analizar(); // 2. analizar
    ctx.json(resultado);                                                  // 3. Java → JSON
});
```

### 4.3 El frontend envía — `api.ts`

```ts
const respuesta = await fetch('/api/lex', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ codigo: codigo }),
});
```

- *"`fetch` manda el código. `await` espera la respuesta sin congelar la página."*
- *"Las `interface` de TypeScript tienen los mismos campos que los `record` de Java: así los dos lados entienden el mismo JSON."*

### 4.4 Demo en vivo

1. Mostrar el ejemplo cargado y la tabla de tokens con sus colores (azul = reservada, verde = identificador, ámbar = pendiente).
2. Dar clic en un token → el cursor salta a esa posición.
3. Escribir `sensorAgua Dome dome` y pulsar `Ctrl + Enter`:
   - `sensorAgua` → `ID` (coincidencia más larga)
   - `Dome` → `ID` (distingue mayúsculas)
   - `dome` → `PR_DOME`
4. Pestaña **Símbolos**: los identificadores y cuántas veces aparecen.
5. Pestaña **Palabras reservadas**: las 23.
6. *(Opcional)* `F12` → **Network** → pulsar *Analizar* → mostrar la petición `lex` con el JSON que va y el que vuelve.

---

## Preguntas probables y cómo responderlas

| Pregunta | Respuesta corta |
|---|---|
| ¿Qué diferencia hay entre token y lexema? | El lexema es el texto (`humedadSuelo`); el token es su clasificación (`ID`). |
| ¿Cómo distinguen una palabra reservada de un identificador? | El mismo autómata lee la palabra completa y luego se busca en la tabla de reservadas. |
| ¿Por qué `sensorAgua` no se parte en `sensor` + `Agua`? | Regla de la coincidencia más larga: se lee la palabra entera antes de clasificarla. |
| ¿Qué es la tabla de símbolos? | El registro de todo lo que leyó el léxico, en orden: cada token en una fila (reservadas, identificadores, literales, operadores y delimitadores) con su línea y columna, y también los lexemas con error, marcados con *Existe símbolo = No*. El sintáctico le agrega qué es cada identificador (sensor, actuador…). |
| ¿Qué pasa con un carácter que no es del lenguaje, como `#`? | Se reporta LEX-001 con su línea y columna, se salta ese carácter y el análisis sigue. |
| ¿Por qué Java y TypeScript? | Java para el compilador (lo vimos en clase); TypeScript para una interfaz web. Se comunican con JSON por HTTP. |
| ¿Por qué Maven? | Descarga las librerías y compila/prueba con un comando, igual en todas las computadoras. Ver [07](07-arquitectura.md#herramienta-de-construcción-por-qué-maven). |
| ¿Cómo agregan un token nuevo? | Se documenta en `docs/`, se agrega a `TipoToken`, se programa su autómata en `Lexer` y se prueba en `LexerTest`. |
| ¿Cómo manejan errores léxicos? | La estructura ya existe (`ErrorLexico` y la pestaña Errores); el catálogo se definirá en [06](06-errores-lexicos.md). |

---

## Conceptos de programación que aparecen

Por si preguntan qué significa algo del código:

### Java

| Concepto | Dónde | Qué es |
|---|---|---|
| `enum` | `TipoToken` | Lista cerrada de valores posibles. |
| `record` | `Token`, `Simbolo`, `ErrorLexico`, `ResultadoLexico` | Clase que solo guarda datos; Java crea solo el constructor y los métodos para leerlos. |
| `static` | `PalabrasReservadas.buscar()` | Método que se usa sin crear un objeto: `PalabrasReservadas.buscar("dome")`. |
| `List` / `ArrayList` | `Lexer` | Lista que crece al agregar elementos. |
| `List` / `ArrayList` | tabla de símbolos | Lista que guarda los elementos en el orden en que se agregaron. |
| `null` | `buscar()` | "No hay nada": la palabra no es reservada. |
| `ctx -> { ... }` | `Servidor` | Función que Javalin ejecuta cada vez que llega una petición. |
| `@Test` | `LexerTest` | Marca un método como prueba automática para JUnit. |

### TypeScript

| Concepto | Dónde | Qué es |
|---|---|---|
| `interface` | `api.ts` | Describe la forma de un objeto (qué campos tiene y de qué tipo). |
| `export` / `import` | todos | Compartir funciones entre archivos. |
| `async` / `await` | `main.ts`, `api.ts` | Esperar una respuesta del servidor sin congelar la página. |
| `fetch` | `api.ts` | Hacer una petición HTTP. |
| `JSON.stringify` | `api.ts` | Convertir un objeto a texto JSON para enviarlo. |
| `try` / `catch` | `main.ts` | Si algo falla (backend apagado), mostrar un mensaje en vez de romperse. |
| `addEventListener` | `editor.ts`, `tablas.ts` | Ejecutar una función cuando pasa algo (clic, tecla). |
| `as HTMLTextAreaElement` | `editor.ts` | Decirle a TypeScript qué tipo de elemento HTML es. |
