package bdl.lexer;

import java.util.ArrayList;
import java.util.List;

/**
 * ANALIZADOR LÉXICO de BioDome (BDL).
 *
 * Recibe el código fuente como texto y lo convierte en una lista de tokens.
 *
 *     new Lexer("sensor temp @A1;").analizar()
 *         → tokens:   PR_SENSOR("sensor"), ID("temp"), LIT_UBICACION("@A1"), PUNTO_COMA(";"), EOF
 *         → símbolos: sensor, temp, @A1, ;   (una fila por cada token leído)
 *         → errores:  (ninguno)
 *
 * CÓMO TRABAJA
 *   Lee el texto carácter por carácter, de izquierda a derecha, usando
 *   un "cursor" (la variable posicion). En cada vuelta:
 *     1. Se salta los espacios y los comentarios (no generan token).
 *     2. Mira el PRIMER carácter y decide qué autómata usar
 *        (es el estado q0 del AFD unido, docs/05 §5.8).
 *     3. Ese autómata lee el token completo y lo guarda en la lista,
 *        o reporta un error léxico y se recupera para seguir.
 *   Repite hasta llegar al final del texto.
 *
 * CÓMO SE RELACIONA CON LOS AUTÓMATAS
 *   Cada método leerXxx() es UN autómata de docs/05-automatas.md.
 *   Los comentarios "q119 → q120" dicen en qué estado del diagrama va.
 *
 * COINCIDENCIA MÁS LARGA Y RETROCESO
 *   El lexer siempre forma el token más largo posible ("30C" y no "30" + "C").
 *   Para no tener que regresar el cursor, MIRA ANTES DE AVANZAR con mirar(n):
 *   en "10m" ve que después de la m no viene "s" ni "in", así que no la toma
 *   y entrega LIT_ENTERO 10. Es lo mismo que el retroceso del autómata.
 *
 * ERRORES (docs/06-errores-lexicos.md)
 *   El lexer NO se detiene en un error: lo anota en la lista "errores",
 *   descarta lo que leyó mal y sigue, para encontrar todos en una pasada.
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
    /** Tabla de símbolos: una fila por cada lexema que se leyó, en orden (también los que tienen error). */
    private final List<Simbolo> tablaDeSimbolos = new ArrayList<>();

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
            saltarEspaciosYComentarios();
            if (seAcabo()) {
                break;
            }
            // Se guarda dónde empieza el lexema, para la tabla de símbolos.
            int inicio = posicion;
            int lin = linea;
            int col = columna;
            int erroresAntes = errores.size();

            Token token = siguienteToken();

            // ¿Hubo error léxico mientras se leía este lexema?
            boolean existe = (errores.size() == erroresAntes);

            if (token != null) {
                tokens.add(token);
                anotarEnTablaDeSimbolos(token.lexema(), token.tipo().name(), token.categoria(), lin, col, existe);
            } else {
                // Si hubo un error léxico, siguienteToken() devuelve null:
                // el error ya quedó anotado. Igual lo ponemos en la tabla de símbolos
                // con lo que se leyó mal, marcado como "no existe".
                String leido = codigo.substring(inicio, posicion).trim();
                anotarEnTablaDeSimbolos(leido, "ERROR", "ERROR", lin, col, false);
            }
        }

        // Token final que indica "aquí termina el archivo".
        tokens.add(new Token(TipoToken.EOF, TipoToken.EOF.categoria(), "", linea, columna));

        return new ResultadoLexico(tokens, errores, tablaDeSimbolos);
    }

    // ════════════════════════════════════════════════════════════════════
    //  q0: DECIDIR QUÉ AUTÓMATA USAR SEGÚN EL PRIMER CARÁCTER
    //  (docs/05 §5.8, tabla "Primer carácter → sub-autómata")
    // ════════════════════════════════════════════════════════════════════

    private Token siguienteToken() {
        char c = caracterActual();

        if (esLetra(c)) {
            return leerPalabra();          // ID o palabra reservada
        }
        if (esDigito(c)) {
            return leerNumero();           // LIT_ENTERO, LIT_REAL, LIT_TEMP, ...
        }
        if (c == '@') {
            return leerUbicacion();        // LIT_UBICACION
        }
        if (c == '"') {
            return leerTexto();            // LIT_TEXTO
        }
        if (esInicioDeOperador(c)) {
            return leerOperador();         // OP_REL, OP_ASIG, OP_DIR, OP_ARIT
        }
        if (esDelimitador(c)) {
            return leerDelimitador();      // { } ( ) ; ,
        }

        // Ningún autómata empieza con este carácter → q118: LEX-001
        int lin = linea;
        int col = columna;
        char leido = avanzar();            // recuperación: se descarta ese carácter
        reportarError("LEX-001", "carácter no reconocido '" + leido + "'", lin, col);
        return null;
    }

    // ════════════════════════════════════════════════════════════════════
    //  AUTÓMATA DE PALABRAS:  L (L | D)*            (docs/05 §5.1)
    // ════════════════════════════════════════════════════════════════════

    private Token leerPalabra() {
        int lin = linea;
        int col = columna;
        String texto = "";

        // q0 → q1: la primera letra (ya sabemos que es letra o '_')
        texto = texto + avanzar();

        // q1 → q1: seguir mientras haya letras, dígitos o '_'
        while (!seAcabo() && (esLetra(caracterActual()) || esDigito(caracterActual()))) {
            texto = texto + avanzar();
        }

        // ¿Es palabra reservada? (en empate gana la reservada)
        TipoToken reservada = PalabrasReservadas.buscar(texto);
        if (reservada != null) {
            return crearToken(reservada, texto, lin, col);
        }

        // Si no, es un identificador.
        return crearToken(TipoToken.ID, texto, lin, col);
    }

    // ════════════════════════════════════════════════════════════════════
    //  TABLA DE SÍMBOLOS                              (docs/12 §4)
    //  Guarda TODO lo que lee el léxico, igual que la tabla de MatrixCore:
    //  cada token en una fila (si "temp" aparece 3 veces, son 3 filas),
    //  y también lo que dio error, con existe = false.
    // ════════════════════════════════════════════════════════════════════

    private void anotarEnTablaDeSimbolos(String lexema, String token, String categoria,
                                         int lin, int col, boolean existe) {
        tablaDeSimbolos.add(new Simbolo(lexema, token, categoria, lin, col, existe));
    }

    // ════════════════════════════════════════════════════════════════════
    //  AUTÓMATA DE NÚMEROS Y UNIDADES               (docs/05 §5.3)
    //
    //    LIT_ENTERO  = D+                 LIT_TIEMPO = D+ (ms | s | min | h)
    //    LIT_REAL    = D+ . D+            LIT_LUZ    = D+ (. D+)? lx
    //    LIT_TEMP    = D+ (. D+)? C       LIT_CO2    = D+ ppm
    //    LIT_HUMEDAD = D+ (. D+)? %
    //
    //  Después del número (con o sin unidad) NO puede venir pegada una
    //  letra, un dígito ni '_'. Si viene, toda la palabra está mal formada
    //  → LEX-008 (ej. "1temp", "10m", "30c"). Es la misma idea de MatrixCore:
    //  se toma la palabra completa y, si no es un literal válido, es error.
    // ════════════════════════════════════════════════════════════════════

    private Token leerNumero() {
        int inicio = posicion;
        int lin = linea;
        int col = columna;

        // 1. Leer el número y su unidad (si tiene)
        Token token = leerNumeroYUnidad();
        if (token == null) {
            return null;   // ya se reportó LEX-005
        }

        // 2. ¿Viene algo pegado? → q157 (palabra mal formada)
        if (!seAcabo() && (esLetra(caracterActual()) || esDigito(caracterActual()))) {
            // recuperación: se descarta toda la palabra
            while (!seAcabo() && (esLetra(caracterActual()) || esDigito(caracterActual()))) {
                avanzar();
            }
            String palabra = codigo.substring(inicio, posicion);
            reportarError("LEX-008", "palabra mal formada '" + palabra
                    + "' (un nombre no puede empezar con dígito)", lin, col);
            return null;
        }

        // 3. Si no viene nada pegado, el número es válido
        return token;
    }

    private Token leerNumeroYUnidad() {
        int lin = linea;
        int col = columna;
        String texto = "";

        // q0 → q119 → q119: la parte entera
        while (!seAcabo() && esDigito(caracterActual())) {
            texto = texto + avanzar();
        }
        boolean tieneDecimales = false;

        // q119 → q120: un punto
        if (caracterActual() == '.') {
            if (esDigito(mirar(1))) {
                // q120 → q121 → q121: los decimales
                texto = texto + avanzar();
                while (!seAcabo() && esDigito(caracterActual())) {
                    texto = texto + avanzar();
                }
                tieneDecimales = true;
            } else {
                // q120 se atora: punto sin decimales → LEX-005
                texto = texto + avanzar();   // recuperación: se descarta "25."
                reportarError("LEX-005", "literal real incompleto '" + texto + "'", lin, col);
                return null;
            }
        }

        // ── Unidades que valen para enteros y reales ──
        if (caracterActual() == 'C') {                                   // q119/q121 → q122
            texto = texto + avanzar();
            return crearToken(TipoToken.LIT_TEMP, texto, lin, col);
        }
        if (caracterActual() == '%') {                                   // q119/q121 → q123
            texto = texto + avanzar();
            return crearToken(TipoToken.LIT_HUMEDAD, texto, lin, col);
        }
        if (caracterActual() == 'l' && mirar(1) == 'x') {               // q149 → q150
            texto = texto + avanzar() + avanzar();
            return crearToken(TipoToken.LIT_LUZ, texto, lin, col);
        }

        if (tieneDecimales) {
            // LIT_TIEMPO y LIT_CO2 solo admiten enteros: en "1.5h" la h queda pegada → LEX-008
            return crearToken(TipoToken.LIT_REAL, texto, lin, col);
        }

        // ── Unidades que solo valen para enteros ──
        if (caracterActual() == 'm' && mirar(1) == 's') {               // q125 → q124  (ms)
            texto = texto + avanzar() + avanzar();
            return crearToken(TipoToken.LIT_TIEMPO, texto, lin, col);
        }
        if (caracterActual() == 'm' && mirar(1) == 'i' && mirar(2) == 'n') {   // q125 → q126 → q124  (min)
            texto = texto + avanzar() + avanzar() + avanzar();
            return crearToken(TipoToken.LIT_TIEMPO, texto, lin, col);
        }
        if (caracterActual() == 's' || caracterActual() == 'h') {      // q119 → q124  (s, h)
            texto = texto + avanzar();
            return crearToken(TipoToken.LIT_TIEMPO, texto, lin, col);
        }
        if (caracterActual() == 'p' && mirar(1) == 'p' && mirar(2) == 'm') {   // q151 → q152 → q153
            texto = texto + avanzar() + avanzar() + avanzar();
            return crearToken(TipoToken.LIT_CO2, texto, lin, col);
        }

        // Sin unidad (o unidad a medias, como "10m" o "800p"): se queda en q119.
        // Si lo que sigue es una letra pegada, leerNumero() lo marca como LEX-008.
        return crearToken(TipoToken.LIT_ENTERO, texto, lin, col);
    }

    // ════════════════════════════════════════════════════════════════════
    //  AUTÓMATA DE UBICACIÓN:  @ M+ D+               (docs/05 §5.4)
    // ════════════════════════════════════════════════════════════════════

    private Token leerUbicacion() {
        int lin = linea;
        int col = columna;
        String texto = "";

        // q0 → q127: la arroba
        texto = texto + avanzar();

        // q127 → q128 → q128: una o más mayúsculas
        while (!seAcabo() && esMayuscula(caracterActual())) {
            texto = texto + avanzar();
        }
        // q128 → q129 → q129: uno o más dígitos
        int digitos = 0;
        while (!seAcabo() && esDigito(caracterActual())) {
            texto = texto + avanzar();
            digitos++;
        }

        // Si faltó la letra ("@1") o el número ("@", "@A") se atoró en q127 o q128 → LEX-004
        if (texto.length() == 1 || digitos == 0 || !esMayuscula(texto.charAt(1))) {
            reportarError("LEX-004", "ubicación mal formada '" + texto + "'", lin, col);
            return null;   // recuperación: se descarta lo leído
        }
        return crearToken(TipoToken.LIT_UBICACION, texto, lin, col);
    }

    // ════════════════════════════════════════════════════════════════════
    //  AUTÓMATA DE TEXTO:  " ( [^"\\\n] | \\ ["\\nt] )* "     (docs/05 §5.5)
    // ════════════════════════════════════════════════════════════════════

    private Token leerTexto() {
        int lin = linea;
        int col = columna;
        String texto = "";

        // q0 → q130: la comilla de apertura
        texto = texto + avanzar();

        while (true) {
            // q130 recibe salto de línea o fin de archivo → LEX-002
            if (seAcabo() || caracterActual() == '\n') {
                reportarError("LEX-002", "cadena sin cierre", lin, col);
                return null;   // recuperación: se descarta hasta el fin de la línea
            }

            char c = caracterActual();

            // q130 → q132: comilla de cierre → acepta
            if (c == '"') {
                texto = texto + avanzar();
                return crearToken(TipoToken.LIT_TEXTO, texto, lin, col);
            }

            // q130 → q131: diagonal invertida = inicio de una secuencia de escape
            if (c == '\\') {
                int linEscape = linea;
                int colEscape = columna;
                texto = texto + avanzar();

                if (seAcabo() || caracterActual() == '\n') {
                    // q131 recibe fin de línea → también es cadena sin cierre
                    reportarError("LEX-002", "cadena sin cierre", lin, col);
                    return null;
                }
                char siguiente = avanzar();
                texto = texto + siguiente;
                // q131 → q130 solo con " \ n t; cualquier otro → LEX-006
                if (siguiente != '"' && siguiente != '\\' && siguiente != 'n' && siguiente != 't') {
                    // recuperación: se ignora el escape y se sigue dentro del texto
                    reportarError("LEX-006", "escape inválido '\\" + siguiente + "'", linEscape, colEscape);
                }
                continue;
            }

            // q130 → q130: cualquier otro carácter es parte del texto
            texto = texto + avanzar();
        }
    }

    // ════════════════════════════════════════════════════════════════════
    //  AUTÓMATA DE OPERADORES                        (docs/05 §5.6)
    //    OP_REL = < > <= >= == !=    OP_ASIG = =    OP_DIR = ->    OP_ARIT = + - * /
    //  (los comentarios // y /* */ se saltan antes, en saltarEspaciosYComentarios)
    // ════════════════════════════════════════════════════════════════════

    private Token leerOperador() {
        int lin = linea;
        int col = columna;
        char c = avanzar();

        if (c == '<' || c == '>') {                    // q0 → q133
            if (caracterActual() == '=') {             // q133 → q134
                return crearToken(TipoToken.OP_REL, "" + c + avanzar(), lin, col);
            }
            return crearToken(TipoToken.OP_REL, "" + c, lin, col);
        }
        if (c == '=') {                                // q0 → q135
            if (caracterActual() == '=') {             // q135 → q134
                return crearToken(TipoToken.OP_REL, "=" + avanzar(), lin, col);
            }
            return crearToken(TipoToken.OP_ASIG, "=", lin, col);
        }
        if (c == '!') {                                // q0 → q136
            if (caracterActual() == '=') {             // q136 → q134
                return crearToken(TipoToken.OP_REL, "!" + avanzar(), lin, col);
            }
            // q136 se atora: '!' solo no existe en BDL → LEX-003
            reportarError("LEX-003", "operador incompleto '!'", lin, col);
            return null;   // recuperación: se descarta el '!'
        }
        if (c == '-') {                                // q0 → q137
            if (caracterActual() == '>') {             // q137 → q138
                return crearToken(TipoToken.OP_DIR, "-" + avanzar(), lin, col);
            }
            // El '-' también es signo negativo: eso lo decide el sintáctico.
            return crearToken(TipoToken.OP_ARIT, "-", lin, col);
        }
        // '+', '*' o '/'                              q0 → q139 o q140
        return crearToken(TipoToken.OP_ARIT, "" + c, lin, col);
    }

    // ════════════════════════════════════════════════════════════════════
    //  AUTÓMATA DE DELIMITADORES                     (docs/05 §5.7)
    // ════════════════════════════════════════════════════════════════════

    private Token leerDelimitador() {
        int lin = linea;
        int col = columna;
        char c = avanzar();

        TipoToken tipo;
        if (c == '{') {
            tipo = TipoToken.LLAVE_A;
        } else if (c == '}') {
            tipo = TipoToken.LLAVE_C;
        } else if (c == '(') {
            tipo = TipoToken.PAREN_A;
        } else if (c == ')') {
            tipo = TipoToken.PAREN_C;
        } else if (c == ';') {
            tipo = TipoToken.PUNTO_COMA;
        } else {
            tipo = TipoToken.COMA;
        }
        return crearToken(tipo, "" + c, lin, col);
    }

    // ════════════════════════════════════════════════════════════════════
    //  LO QUE SE DESCARTA: ESPACIOS Y COMENTARIOS    (docs/05 §5.2 y §5.6)
    // ════════════════════════════════════════════════════════════════════

    private void saltarEspaciosYComentarios() {
        while (!seAcabo()) {
            char c = caracterActual();

            if (esEspacio(c)) {                            // q148
                avanzar();
            } else if (c == '/' && mirar(1) == '/') {      // q140 → q141: comentario de línea
                while (!seAcabo() && caracterActual() != '\n') {
                    avanzar();
                }
            } else if (c == '/' && mirar(1) == '*') {      // q140 → q154: comentario de bloque
                saltarComentarioDeBloque();
            } else {
                return;   // aquí empieza un token
            }
        }
    }

    private void saltarComentarioDeBloque() {
        int lin = linea;
        int col = columna;
        avanzar();   // '/'
        avanzar();   // '*'

        // q154: dentro del comentario (puede haber saltos de línea)
        while (true) {
            if (seAcabo()) {
                // se acabó el archivo en q154 o q155 → LEX-007
                reportarError("LEX-007", "comentario sin cierre", lin, col);
                return;   // recuperación: se descarta hasta el fin del archivo (ya estamos ahí)
            }
            if (caracterActual() == '*' && mirar(1) == '/') {   // q155 → q156: "*/" cierra
                avanzar();
                avanzar();
                return;
            }
            avanzar();
        }
    }

    // ════════════════════════════════════════════════════════════════════
    //  CLASES DE CARACTERES
    // ════════════════════════════════════════════════════════════════════

    private static boolean esLetra(char c) {
        return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_';
    }

    private static boolean esMayuscula(char c) {
        return c >= 'A' && c <= 'Z';
    }

    private static boolean esDigito(char c) {
        return c >= '0' && c <= '9';
    }

    private static boolean esEspacio(char c) {
        return c == ' ' || c == '\t' || c == '\r' || c == '\n';
    }

    private static boolean esInicioDeOperador(char c) {
        return "<>=!-+*/".indexOf(c) >= 0;
    }

    private static boolean esDelimitador(char c) {
        return "{}();,".indexOf(c) >= 0;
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
        return mirar(0);
    }

    /**
     * Mira el carácter que está "adelante" posiciones más allá, SIN avanzar.
     * Si ya no hay texto devuelve '\0' (un carácter que nunca coincide con nada).
     */
    private char mirar(int adelante) {
        int i = posicion + adelante;
        if (i >= codigo.length()) {
            return '\0';
        }
        return codigo.charAt(i);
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

    // ════════════════════════════════════════════════════════════════════
    //  CREAR TOKENS Y ERRORES
    // ════════════════════════════════════════════════════════════════════

    private static Token crearToken(TipoToken tipo, String lexema, int linea, int columna) {
        return new Token(tipo, tipo.categoria(), lexema, linea, columna);
    }

    private void reportarError(String codigoError, String descripcion, int lin, int col) {
        errores.add(new ErrorLexico(codigoError, "Error léxico: " + descripcion, lin, col));
    }
}
