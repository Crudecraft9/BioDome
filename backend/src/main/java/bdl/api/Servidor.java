package bdl.api;

import bdl.lexer.Lexer;
import bdl.lexer.PalabrasReservadas;
import bdl.lexer.ResultadoLexico;
import bdl.lexer.TipoToken;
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
 *   POST /api/lex         analiza el código y devuelve tokens, errores y símbolos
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
