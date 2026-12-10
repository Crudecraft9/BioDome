package bdl.api;

import bdl.lexer.Lexer;
import bdl.lexer.PalabrasReservadas;
import bdl.lexer.ResultadoLexico;
import bdl.lexer.TipoToken;
import bdl.parser.Parser;
import bdl.parser.ResultadoSintactico;
import io.javalin.Javalin;

import java.util.ArrayList;
import java.util.List;

/**
 * SERVIDOR HTTP: es la "puerta" por la que el frontend habla con el compilador.
 *
 * El frontend (navegador) no puede ejecutar Java. Por eso el compilador corre
 * aquí como un pequeño servidor web, y el frontend le manda el código por HTTP.
 *
 *   Navegador ──POST /api/lex { "codigo": "..." }──►  este servidor
 *                                                      │ new Lexer(codigo).analizar()
 *   Navegador ◄──── { tokens, errores, simbolos } ─────┘
 *
 * Rutas (endpoints):
 *   POST /api/lex         solo el léxico: tokens, errores y símbolos
 *   POST /api/analizar    léxico + sintáctico: lo anterior, más el árbol y los errores sintácticos
 *   GET  /api/reservadas  devuelve la lista de palabras reservadas
 *
 * Arrancar:  cd backend  →  mvn compile exec:java
 * Escucha en http://localhost:7070
 *
 * Explicación completa: docs/09-conexion-backend-frontend.md
 */
public final class Servidor {

    public static final int PUERTO = 7070;

    /**
     * Forma del JSON que manda el frontend:  { "codigo": "dome X { ... }" }
     * Javalin convierte ese JSON en este objeto automáticamente.
     */
    record PeticionAnalisis(String codigo) {}

    /**
     * Respuesta de POST /api/analizar: el resultado de cada fase por separado.
     *     { "lexico": { tokens, errores, simbolos }, "sintactico": { arbol, errores, declaraciones } }
     */
    record ResultadoAnalisis(ResultadoLexico lexico, ResultadoSintactico sintactico) {}

    /** Forma de cada elemento que devuelve GET /api/reservadas. */
    record PalabraReservada(String palabra, String token, String descripcion) {}

    public static void main(String[] args) {
        Javalin app = Javalin.create();

        // ── POST /api/lex ───────────────────────────────────────────────
        app.post("/api/lex", ctx -> {
            // 1. Leer el JSON que llegó y convertirlo a objeto Java
            PeticionAnalisis peticion = ctx.bodyAsClass(PeticionAnalisis.class);

            // 2. Ejecutar el analizador léxico
            ResultadoLexico resultado = new Lexer(peticion.codigo()).analizar();

            // 3. Responder: Javalin convierte el objeto Java a JSON
            ctx.json(resultado);
        });

        // ── POST /api/analizar ──────────────────────────────────────────
        //    Las fases van en cadena: el lexer hace los tokens y el parser los revisa.
        app.post("/api/analizar", ctx -> {
            PeticionAnalisis peticion = ctx.bodyAsClass(PeticionAnalisis.class);

            // Fase 1: análisis léxico (texto → tokens)
            ResultadoLexico lexico = new Lexer(peticion.codigo()).analizar();

            // Fase 2: análisis sintáctico (tokens → árbol)
            ResultadoSintactico sintactico = new Parser(lexico.tokens()).analizar();

            ctx.json(new ResultadoAnalisis(lexico, sintactico));
        });

        // ── GET /api/reservadas ─────────────────────────────────────────
        app.get("/api/reservadas", ctx -> {
            List<PalabraReservada> lista = new ArrayList<>();
            for (TipoToken tipo : PalabrasReservadas.todas()) {
                lista.add(new PalabraReservada(tipo.palabra(), tipo.name(), tipo.descripcion()));
            }
            ctx.json(lista);
        });

        app.start(PUERTO);
    }
}
