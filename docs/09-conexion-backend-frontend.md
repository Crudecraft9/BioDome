# 09 · Cómo se conectan el backend y el frontend

## La idea en una frase

El **navegador no puede ejecutar Java**. Por eso el compilador (Java) corre como un **pequeño servidor web**, y la página (TypeScript) le manda el código por **HTTP** y recibe la respuesta en **JSON**.

Es lo mismo que pasa cuando una app pide datos a internet, solo que aquí el "internet" es tu propia computadora (`localhost`).

## Los dos programas

| | Backend | Frontend |
|---|---|---|
| Lenguaje | Java | TypeScript (se convierte a JavaScript) |
| Corre en | La terminal (JVM) | El navegador |
| Arranca con | `mvn compile exec:java` | `npm run dev` |
| Dirección | http://localhost:7070 | http://localhost:5173 |
| Qué hace | Analiza el código (Lexer) | Muestra el editor y las tablas |
| Archivo de conexión | `backend/.../api/Servidor.java` | `frontend/src/api.ts` |

## Recorrido completo de un "Analizar"

```mermaid
sequenceDiagram
    actor U as Usuario
    participant M as main.ts<br/>(navegador)
    participant A as api.ts<br/>(navegador)
    participant V as Vite<br/>:5173
    participant S as Servidor.java<br/>:7070
    participant L as Lexer.java

    U->>M: clic en "Analizar" (o Ctrl+Enter)
    M->>A: analizarLexico(codigo)
    A->>V: POST /api/lex  {"codigo": "..."}
    V->>S: reenvía (proxy) a localhost:7070/api/lex
    S->>L: new Lexer(codigo).analizar()
    L-->>S: ResultadoLexico (objeto Java)
    S-->>V: JSON {tokens, errores, simbolos}
    V-->>A: misma respuesta
    A-->>M: objeto ResultadoLexico (TypeScript)
    M->>U: llena las tablas (tablas.ts)
```

### Paso a paso, con el código real

**1. El usuario pulsa "Analizar"** — `frontend/src/main.ts`

```ts
const resultado = await analizarLexico(obtenerCodigo());
```

**2. Se hace la petición HTTP** — `frontend/src/api.ts`

```ts
const respuesta = await fetch('/api/lex', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ codigo: codigo }),
});
```

Lo que viaja es texto como este:

```http
POST /api/lex HTTP/1.1
Content-Type: application/json

{"codigo":"sensor temperature temp"}
```

**3. Vite reenvía la petición al backend** — `frontend/vite.config.ts`

```ts
proxy: {
  '/api': 'http://localhost:7070',
},
```

El navegador solo conoce `localhost:5173`. Todo lo que empieza con `/api` Vite lo pasa a `localhost:7070`. (Ver [¿Por qué el proxy?](#por-qué-el-proxy-de-vite).)

**4. El servidor Java recibe, analiza y responde** — `backend/src/main/java/bdl/api/Servidor.java`

```java
app.post("/api/lex", ctx -> {
    PeticionAnalisis peticion = ctx.bodyAsClass(PeticionAnalisis.class); // JSON → objeto Java
    ResultadoLexico resultado = new Lexer(peticion.codigo()).analizar(); // analizar
    ctx.json(resultado);                                                  // objeto Java → JSON
});
```

- `ctx.bodyAsClass(...)` convierte `{"codigo":"..."}` en un `PeticionAnalisis`.
- `ctx.json(...)` convierte el `ResultadoLexico` en JSON. Lo hace la librería **Jackson** automáticamente, usando los nombres de los campos del record.

**5. La respuesta regresa como JSON**

```json
{
  "tokens": [
    {"tipo":"PR_SENSOR","categoria":"PALABRA_RESERVADA","lexema":"sensor","linea":1,"columna":1},
    {"tipo":"PR_TEMPERATURE","categoria":"PALABRA_RESERVADA","lexema":"temperature","linea":1,"columna":8},
    {"tipo":"ID","categoria":"IDENTIFICADOR","lexema":"temp","linea":1,"columna":20},
    {"tipo":"EOF","categoria":"FIN","lexema":"","linea":1,"columna":24}
  ],
  "errores": [],
  "simbolos": [
    {"lexema":"sensor","token":"PR_SENSOR","categoria":"PALABRA_RESERVADA","linea":1,"columna":1,"existe":true},
    {"lexema":"temperature","token":"PR_TEMPERATURE","categoria":"PALABRA_RESERVADA","linea":1,"columna":8,"existe":true},
    {"lexema":"temp","token":"ID","categoria":"IDENTIFICADOR","linea":1,"columna":20,"existe":true}
  ]
}
```

**6. TypeScript lo recibe y lo dibuja** — `api.ts` hace `respuesta.json()`, y `main.ts` llama a `mostrarTokens`, `mostrarSimbolos` y `mostrarErrores` de `tablas.ts`.

## El "contrato": Java y TypeScript deben coincidir

El JSON es el idioma común. Los nombres de los campos en Java y en TypeScript **tienen que ser iguales**, si no, el frontend recibe `undefined`.

| Java (`backend/.../lexer/`) | TypeScript (`frontend/src/api.ts`) |
|---|---|
| `record Token(TipoToken tipo, String categoria, String lexema, int linea, int columna)` | `interface Token { tipo: string; categoria: string; lexema: string; linea: number; columna: number }` |
| `record Simbolo(String lexema, String token, String categoria, int linea, int columna, boolean existe)` | `interface Simbolo { lexema: string; token: string; categoria: string; linea: number; columna: number; existe: boolean }` |
| `record ErrorLexico(String codigo, String mensaje, int linea, int columna)` | `interface ErrorLexico { codigo: string; mensaje: string; linea: number; columna: number }` |
| `record ResultadoLexico(List<Token> tokens, List<ErrorLexico> errores, List<Simbolo> simbolos)` | `interface ResultadoLexico { tokens: Token[]; errores: ErrorLexico[]; simbolos: Simbolo[] }` |

Equivalencia de tipos: `String` → `string`, `int` → `number`, `List<X>` → `X[]`, `enum` → `string` (se manda el nombre, ej. `"PR_SENSOR"`).

> ⚠️ **Regla del equipo:** si cambias un record en Java, cambia la interfaz en `api.ts` en el mismo commit.

## ¿Por qué el proxy de Vite?

Por seguridad, el navegador **bloquea** que una página de `localhost:5173` lea respuestas de `localhost:7070` (son "orígenes" distintos por tener otro puerto). Esto se llama política **CORS**.

Hay dos soluciones:

1. Configurar el backend para que permita a `localhost:5173` (CORS).
2. **Usar un proxy** para que el navegador crea que todo viene de `localhost:5173`. ✅ *Es la que usamos: no hay que tocar el backend.*

```mermaid
flowchart LR
    N[Navegador] -- "fetch('/api/lex')" --> V["Vite :5173"]
    V -- "reenvía" --> J["Java :7070"]
    N -- "index.html, main.ts, style.css" --> V
```

## Cómo agregar un endpoint nuevo

Así se hizo con el parser: `POST /api/analizar` corre el léxico y el sintáctico, y es la ruta que usa hoy el IDE (`analizarCodigo()` en `api.ts`). `/api/lex` sigue existiendo y funciona igual que se explica arriba.

1. **Backend** — en `Servidor.java`:
   ```java
   app.post("/api/parse", ctx -> {
       PeticionAnalisis peticion = ctx.bodyAsClass(PeticionAnalisis.class);
       ResultadoSintactico resultado = new Parser(...).analizar();
       ctx.json(resultado);
   });
   ```
2. **Frontend** — en `api.ts`, la interfaz `ResultadoSintactico` (copiando los campos del record) y la función:
   ```ts
   export async function analizarSintaxis(codigo: string): Promise<ResultadoSintactico> {
     const respuesta = await fetch('/api/parse', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ codigo }) });
     return await respuesta.json();
   }
   ```
3. **Frontend** — usarla en `main.ts` y dibujar el resultado.

No hace falta tocar `vite.config.ts`: todo lo que empiece con `/api` ya se reenvía.

## Cómo depurar la conexión

| Síntoma | Qué revisar |
|---|---|
| *"No se pudo conectar con el backend"* | ¿Está corriendo `mvn compile exec:java`? ¿Dice `Listening on http://localhost:7070/`? |
| Error HTTP 404 | La ruta en `fetch(...)` no coincide con la de `app.post(...)` |
| Error HTTP 500 | Excepción en Java: mira la terminal del backend |
| Una columna de la tabla sale vacía o `undefined` | El nombre del campo en `api.ts` no coincide con el del record de Java |
| Cambié Java y no se nota | Reiniciar el backend (`Ctrl + C` y volver a arrancar) |

**Ver las peticiones en el navegador:** `F12` → pestaña **Red / Network** → pulsar *Analizar* → clic en `lex`. En *Payload* ves lo que se envió y en *Response* lo que contestó Java.

**Probar el backend sin el frontend:** ver el paso 2 de la sección *Verificar* del [README](../README.md#-paso-2--api-del-backend).
