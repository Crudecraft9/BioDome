# Documentación de BioDome (BDL)

Aquí está **toda la especificación del lenguaje**. Regla del equipo: *primero se documenta aquí, después se programa*.

## Índice

| # | Documento | Contenido | Estado |
|---|---|---|---|
| 01 | [Descripción del proyecto y del lenguaje](01-descripcion-del-lenguaje.md) | Motivación, objetivos, alcance, casos de uso, modelo del dominio, comparación, entregables, glosario | ✅ |
| 02 | [Palabras reservadas](02-palabras-reservadas.md) | Las 23 palabras reservadas y su significado | ✅ |
| 03 | [Tabla de tokens](03-tabla-de-tokens.md) | Todas las clases de token (lexema, patrón, ejemplo, acción) | ✅ especificado y programado |
| 04 | [Alfabeto y expresiones regulares](04-expresiones-regulares.md) | Σ, definiciones regulares y ER de cada token | ✅ |
| 05 | [Autómatas finitos](05-automatas.md) | AFD por clase de token + AFD combinado + negados (De Morgan) + tablas de transición | ✅ especificado |
| 06 | [Errores léxicos](06-errores-lexicos.md) | Catálogo de errores con código y mensaje | ✅ confirmado y programado |
| 07 | [Arquitectura del compilador](07-arquitectura.md) | Backend, frontend, API, flujo de datos | ✅ |
| 08 | [Decisiones y pendientes](08-decisiones.md) | Lo que el equipo ha decidido y lo que falta decidir | 🟡 |
| 09 | [Conexión backend ↔ frontend](09-conexion-backend-frontend.md) | Cómo viaja el código del navegador a Java y de vuelta (HTTP, JSON, proxy) | ✅ |
| 10 | [Guía para la exposición](10-guia-exposicion.md) | Guion en 4 partes (una por integrante), demo, preguntas probables, conceptos de Java/TS | ✅ |
| 11 | [Un autómata por cada lexema](11-automatas-por-lexema.md) | 54 AFD individuales (23 reservadas, ID, 9 literales, 12 operadores, 6 delimitadores, 2 comentarios, espacio), cada uno con su negado, tabla, explicación y ejemplos | ✅ generado y verificado |
| 12 | [Tabla de símbolos](12-tabla-de-simbolos.md) | Qué entra, columnas (léxico y fases siguientes), operaciones, ejemplo paso a paso y errores relacionados | ✅ confirmada · programada |
| 13 | [Cómo probar el compilador](13-como-probar.md) | Pruebas automáticas, IDE y API; qué hace cada autómata, regla y error, entradas de prueba y checklist para agregar uno nuevo | ✅ |
| 14 | [Analizador sintáctico](14-analizador-sintactico.md) | Gramática (BNF), por qué es LL(1), un método por regla, árbol sintáctico, errores SIN-001 … SIN-006 y modo pánico | ✅ programado |
| 15 | [Ejemplos para la demo](15-ejemplos-para-la-demo.md) | 11 programas cortos para pegar en el IDE al mostrar el proyecto: qué demuestra cada uno, qué pestaña ver, qué debe salir y qué decir | ✅ verificados |
| 16 | [Recorrido del código](16-recorrido-del-codigo.md) | Qué es cada carpeta (incluida `target/` y los `.class`) y qué hace cada archivo y método del backend y del frontend; el viaje de un programa al pulsar Analizar; reparto para exponer | ✅ |
| 17 | [Preguntas: dónde está cada cosa](17-preguntas-donde-esta-cada-cosa.md) | Para la exposición: "¿dónde se hace…?" con archivo, método y qué buscar con Ctrl+F; "¿qué usaron?"; el autómata de palabras línea por línea; mapa de `Lexer.java` y `Parser.java`; comparación con MatrixCore | ✅ |

Leyenda: ✅ completo · 🟡 parcial · ⏳ por hacer

## PDF para la exposición

- [avance-automatas.pdf](avance-automatas.pdf) — **para el avance:** solo los 8 autómatas más importantes (`dome`, `ID`, `LIT_TEMP`, `LIT_TIEMPO`, `LIT_UBICACION`, `LIT_TEXTO`, `!=`, `//`), cada uno en 2 páginas: para qué sirve, cómo leer su ER, diagrama, significado de cada estado, tabla, recorridos paso a paso, negado explicado e idea clave para exponer. Se arma con `docs/img/pdf/pdf_avance.py`.
- [automatas-por-lexema.pdf](automatas-por-lexema.pdf) — **un autómata por cada lexema** con su negado y explicación paso a paso (el principal para explicar).
- [automatas-palabras-reservadas.pdf](automatas-palabras-reservadas.pdf) — AFD de las 23 palabras reservadas.
- [automatas-negados-palabras-reservadas.pdf](automatas-negados-palabras-reservadas.pdf) — complemento y De Morgan.
- [automatas-tokens.pdf](automatas-tokens.pdf) — Σ, ER y AFD de los demás tokens + AFD principal.
- [automatas-negados-tokens.pdf](automatas-negados-tokens.pdf) — complemento de cada clase y catálogo de errores léxicos.

## Carpetas

- `img/` — imágenes de los autómatas (exportadas de JFLAP, draw.io, etc.). Nómbralas `afd-<clase>.png`, por ejemplo `afd-identificadores.png`.

## Convenciones

- **Nombres de token:** `PR_*` palabras reservadas, `LIT_*` literales, `OP_*` operadores, y nombres descriptivos en mayúsculas para delimitadores (`LLAVE_A`, `PUNTO_COMA`...). El nombre debe coincidir **exactamente** con la constante en `backend/src/main/java/bdl/lexer/TipoToken.java`.
- **Estados de autómatas:** `q0` es siempre el inicial; numerar de forma global (no reiniciar en cada autómata) para poder combinarlos en el AFD principal. Estados de aceptación entre paréntesis en diagramas de texto: `(q1)`.
- **Diagramas:** se pueden escribir en [Mermaid](https://mermaid.js.org/) dentro del `.md` (GitHub y VS Code los dibujan) o como imagen en `img/`.
- **Cada cambio en la especificación** se anota en [08-decisiones.md](08-decisiones.md) con fecha.

## Documentos de la materia

- *Tema 4 – Actividad: Analizador Léxico* (requisitos del entregable): tokens a reconocer, formato de comentarios y errores morfológicos a detectar.
- *Resumen Analizador Léxico* (cuestionario: token vs lexema, AFD, manejo de errores).
