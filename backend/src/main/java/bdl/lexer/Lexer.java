package bdl.lexer;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * ANALIZADOR LÉXICO de BioDome (BDL).
 *
 * Recibe el código fuente como texto y lo convierte en una lista de tokens.
 *
 *     new Lexer("sensor temp").analizar()
 *         → tokens:   PR_SENSOR("sensor"), ID("temp"), EOF
 *         → símbolos: temp
 *
 * CÓMO TRABAJA
 *   Lee el texto carácter por carácter, de izquierda a derecha, usando
 *   un "cursor" (la variable posicion). En cada vuelta:
 *     1. Se salta los espacios y saltos de línea.
 *     2. Mira el carácter actual y decide qué tipo de token empieza ahí.
 *     3. Lee el token completo y lo guarda en la lista.
 *   Repite hasta llegar al final del texto.
 *
 * QUÉ RECONOCE HOY
 *   - Palabras: reservadas (dome, if, ...) o identificadores (temp, riego, ...).
 *   - Espacios, tabuladores y saltos de línea (se ignoran).
 *   - Cualquier otro carácter se marca como NO_CLASIFICADO, porque el equipo
 *     aún no ha especificado literales, operadores, delimitadores ni comentarios.
 *
 * PARA AGREGAR UNA CLASE DE TOKEN NUEVA
 *   Agregar un "if" en siguienteToken() y un método leerXxx() (ver los TODO).
 */
public final class Lexer {

    // ── El texto y el cursor ────────────────────────────────────────────

    private final String codigo;   // el programa completo
    private int posicion = 0;      // índice del carácter que toca leer
    private int linea = 1;         // línea actual (para reportar al usuario)
    private int columna = 1;       // columna actual

    // ── Lo que se va acumulando ─────────────────────────────────────────

    private final List<Token> tokens = new ArrayList<>();
    private final List<ErrorLexico> errores = new ArrayList<>();
    /** nombre del identificador → su fila en la tabla de símbolos (en orden de aparición). */
    private final Map<String, Simbolo> tablaDeSimbolos = new LinkedHashMap<>();

    public Lexer(String codigo) {
        // Si llega null (petición vacía), se trata como texto vacío.
        this.codigo = (codigo == null) ? "" : codigo;
    }

    // ════════════════════════════════════════════════════════════════════
    //  PUNTO DE ENTRADA
    // ════════════════════════════════════════════════════════════════════

    /** Analiza todo el código y devuelve tokens, errores y tabla de símbolos. */
    public ResultadoLexico analizar() {
        while (true) {
            saltarEspacios();
            if (seAcabo()) {
                break;
            }
            Token token = siguienteToken();
            tokens.add(token);
        }

        // Token final que indica "aquí termina el archivo".
        tokens.add(crearToken(TipoToken.EOF, "", linea, columna));

        List<Simbolo> simbolos = new ArrayList<>(tablaDeSimbolos.values());
        return new ResultadoLexico(tokens, errores, simbolos);
    }

    // ════════════════════════════════════════════════════════════════════
    //  DECIDIR QUÉ TOKEN EMPIEZA EN LA POSICIÓN ACTUAL
    // ════════════════════════════════════════════════════════════════════

    private Token siguienteToken() {
        char c = caracterActual();

        // Empieza con letra o '_'  →  es una palabra (reservada o identificador)
        if (esLetra(c)) {
            return leerPalabra();
        }

        // TODO: dígito           → literal numérico / con unidad
        // TODO: '@'              → ubicación
        // TODO: '"'              → texto
        // TODO: operadores, delimitadores y comentarios

        // Nada de lo anterior: lo marcamos como "todavía sin clasificar".
        int lineaInicio = linea;
        int columnaInicio = columna;
        char leido = avanzar();
        return crearToken(TipoToken.NO_CLASIFICADO, String.valueOf(leido), lineaInicio, columnaInicio);
    }

    // ════════════════════════════════════════════════════════════════════
    //  AUTÓMATA DE PALABRAS:  letra (letra | dígito)*
    //  (docs/05-automatas.md, sección 5.1)
    // ════════════════════════════════════════════════════════════════════

    private Token leerPalabra() {
        int lineaInicio = linea;
        int columnaInicio = columna;
        String texto = "";

        // q0 → q1: la primera letra (ya sabemos que es letra o '_')
        texto = texto + avanzar();

        // q1 → q1: seguir mientras haya letras, dígitos o '_'
        while (!seAcabo() && (esLetra(caracterActual()) || esDigito(caracterActual()))) {
            texto = texto + avanzar();
        }

        // ¿Es palabra reservada?
        TipoToken reservada = PalabrasReservadas.buscar(texto);
        if (reservada != null) {
            return crearToken(reservada, texto, lineaInicio, columnaInicio);
        }

        // Si no, es un identificador: lo anotamos en la tabla de símbolos.
        anotarEnTablaDeSimbolos(texto, lineaInicio);
        return crearToken(TipoToken.ID, texto, lineaInicio, columnaInicio);
    }

    private void anotarEnTablaDeSimbolos(String nombre, int lineaDondeAparece) {
        Simbolo anterior = tablaDeSimbolos.get(nombre);
        if (anterior == null) {
            // Primera vez que aparece
            tablaDeSimbolos.put(nombre, new Simbolo(nombre, lineaDondeAparece, 1));
        } else {
            // Ya existía: sumamos una aparición (conservando la primera línea)
            tablaDeSimbolos.put(nombre, new Simbolo(nombre, anterior.primeraLinea(), anterior.apariciones() + 1));
        }
    }

    // ════════════════════════════════════════════════════════════════════
    //  ESPACIOS EN BLANCO (se ignoran)
    // ════════════════════════════════════════════════════════════════════

    private void saltarEspacios() {
        while (!seAcabo() && esEspacio(caracterActual())) {
            avanzar();
        }
    }

    // ════════════════════════════════════════════════════════════════════
    //  CLASES DE CARACTERES
    // ════════════════════════════════════════════════════════════════════

    private static boolean esLetra(char c) {
        return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_';
    }

    private static boolean esDigito(char c) {
        return c >= '0' && c <= '9';
    }

    private static boolean esEspacio(char c) {
        return c == ' ' || c == '\t' || c == '\r' || c == '\n';
    }

    // ════════════════════════════════════════════════════════════════════
    //  MOVER EL CURSOR
    // ════════════════════════════════════════════════════════════════════

    /** ¿Ya leímos todo el texto? */
    private boolean seAcabo() {
        return posicion >= codigo.length();
    }

    /** Mira el carácter actual SIN avanzar. */
    private char caracterActual() {
        return codigo.charAt(posicion);
    }

    /** Devuelve el carácter actual y mueve el cursor uno a la derecha, actualizando línea y columna. */
    private char avanzar() {
        char c = codigo.charAt(posicion);
        posicion++;
        if (c == '\n') {
            linea++;
            columna = 1;
        } else {
            columna++;
        }
        return c;
    }

    private static Token crearToken(TipoToken tipo, String lexema, int linea, int columna) {
        return new Token(tipo, tipo.categoria(), lexema, linea, columna);
    }
}
