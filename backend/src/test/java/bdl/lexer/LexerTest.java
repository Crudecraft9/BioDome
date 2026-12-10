package bdl.lexer;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * PRUEBAS AUTOMÁTICAS del analizador léxico.
 *
 * Cada método @Test le da un código al lexer y revisa que los tokens
 * (o los errores) sean los esperados. assertEquals(esperado, obtenido)
 * falla si no son iguales.
 *
 * Los ejemplos salen de la documentación: docs/04 (ER), docs/05 (autómatas)
 * y docs/06 (errores). Si una prueba falla, el código ya no hace lo que
 * dice el autómata.
 *
 * Correr:  cd backend  →  mvn test
 * Guía:    docs/13-como-probar.md
 */
class LexerTest {

    // ════════════════════════════════════════════════════════════════════
    //  Atajos
    // ════════════════════════════════════════════════════════════════════

    /** Analiza el código y devuelve los tipos de token, SIN el EOF del final. */
    private List<TipoToken> tipos(String codigo) {
        List<TipoToken> lista = new ArrayList<>();
        for (Token t : new Lexer(codigo).analizar().tokens()) {
            if (t.tipo() != TipoToken.EOF) {
                lista.add(t.tipo());
            }
        }
        return lista;
    }

    /** Analiza el código y devuelve los lexemas, SIN el EOF del final. */
    private List<String> lexemas(String codigo) {
        List<String> lista = new ArrayList<>();
        for (Token t : new Lexer(codigo).analizar().tokens()) {
            if (t.tipo() != TipoToken.EOF) {
                lista.add(t.lexema());
            }
        }
        return lista;
    }

    /** Analiza el código y devuelve solo los códigos de error ("LEX-001", ...). */
    private List<String> errores(String codigo) {
        List<String> lista = new ArrayList<>();
        for (ErrorLexico e : new Lexer(codigo).analizar().errores()) {
            lista.add(e.codigo());
        }
        return lista;
    }

    /** Revisa que el código produzca UN solo token, de ese tipo, y ningún error. */
    private void esUnSoloToken(String codigo, TipoToken esperado) {
        assertEquals(List.of(esperado), tipos(codigo), "tipos de: " + codigo);
        assertEquals(List.of(codigo), lexemas(codigo), "lexema de: " + codigo);
        assertEquals(List.of(), errores(codigo), "errores de: " + codigo);
    }

    // ════════════════════════════════════════════════════════════════════
    //  Palabras reservadas e identificadores (docs/05 §5.1)
    // ════════════════════════════════════════════════════════════════════

    @Test
    void reconoceTodasLasPalabrasReservadas() {
        for (TipoToken reservada : PalabrasReservadas.todas()) {
            esUnSoloToken(reservada.palabra(), reservada);
        }
    }

    @Test
    void hayVeintitresPalabrasReservadas() {
        assertEquals(23, PalabrasReservadas.todas().size());
    }

    @Test
    void identificadores() {
        esUnSoloToken("temp", TipoToken.ID);
        esUnSoloToken("Tropical01", TipoToken.ID);
        esUnSoloToken("_tmp", TipoToken.ID);
    }

    @Test
    void palabraMasLargaQueReservadaEsIdentificador() {
        // "sensorAgua" NO debe partirse en "sensor" + "Agua" (coincidencia más larga)
        esUnSoloToken("sensorAgua", TipoToken.ID);
    }

    @Test
    void distingueMayusculas() {
        esUnSoloToken("dome", TipoToken.PR_DOME);
        esUnSoloToken("Dome", TipoToken.ID);
    }

    @Test
    void identificadorNoEmpiezaConDigito() {
        // "1abc" → LIT_ENTERO 1 + ID abc
        assertEquals(List.of(TipoToken.LIT_ENTERO, TipoToken.ID), tipos("1abc"));
    }

    // ════════════════════════════════════════════════════════════════════
    //  Números y unidades (docs/05 §5.3)
    // ════════════════════════════════════════════════════════════════════

    @Test
    void literalesNumericosConUnidad() {
        esUnSoloToken("25", TipoToken.LIT_ENTERO);
        esUnSoloToken("25.5", TipoToken.LIT_REAL);
        esUnSoloToken("30C", TipoToken.LIT_TEMP);
        esUnSoloToken("25.5C", TipoToken.LIT_TEMP);
        esUnSoloToken("40%", TipoToken.LIT_HUMEDAD);
        esUnSoloToken("80.5%", TipoToken.LIT_HUMEDAD);
        esUnSoloToken("500ms", TipoToken.LIT_TIEMPO);
        esUnSoloToken("5s", TipoToken.LIT_TIEMPO);
        esUnSoloToken("10min", TipoToken.LIT_TIEMPO);
        esUnSoloToken("2h", TipoToken.LIT_TIEMPO);
        esUnSoloToken("500lx", TipoToken.LIT_LUZ);
        esUnSoloToken("250.5lx", TipoToken.LIT_LUZ);
        esUnSoloToken("800ppm", TipoToken.LIT_CO2);
    }

    @Test
    void retrocesoCuandoLaUnidadQuedaAMedias() {
        // "10m": q125 se atora → retrocede a "10" y la m es un ID (diapositiva 12)
        assertEquals(List.of(TipoToken.LIT_ENTERO, TipoToken.ID), tipos("10m"));
        assertEquals(List.of("10", "m"), lexemas("10m"));
        assertEquals(List.of("10", "mi"), lexemas("10mi"));
        assertEquals(List.of("500", "l"), lexemas("500l"));
        assertEquals(List.of("800", "pp"), lexemas("800pp"));
        assertEquals(List.of(), errores("10m"));
    }

    @Test
    void casosLimiteConfirmados() {
        // docs/04: se quedan así y los detecta el sintáctico
        assertEquals(List.of("10s", "ensor"), lexemas("10sensor"));
        assertEquals(List.of("30C", "elsius"), lexemas("30Celsius"));
        assertEquals(List.of("30", "c"), lexemas("30c"));
        assertEquals(List.of("1.5", "h"), lexemas("1.5h"));            // tiempo solo con enteros
        assertEquals(List.of("800.5", "ppm"), lexemas("800.5ppm"));    // CO2 solo con enteros
    }

    @Test
    void signoNegativoLoResuelveElSintactico() {
        // "-5C" → OP_ARIT - + LIT_TEMP 5C
        assertEquals(List.of(TipoToken.ID, TipoToken.OP_REL, TipoToken.OP_ARIT, TipoToken.LIT_TEMP),
                tipos("temp < -5C"));
    }

    // ════════════════════════════════════════════════════════════════════
    //  Ubicación y texto (docs/05 §5.4 y §5.5)
    // ════════════════════════════════════════════════════════════════════

    @Test
    void ubicaciones() {
        esUnSoloToken("@A1", TipoToken.LIT_UBICACION);
        esUnSoloToken("@AA10", TipoToken.LIT_UBICACION);
    }

    @Test
    void textos() {
        esUnSoloToken("\"Alerta\"", TipoToken.LIT_TEXTO);
        esUnSoloToken("\"\"", TipoToken.LIT_TEXTO);
        // los 4 escapes válidos: \"  \\  \n  \t
        esUnSoloToken("\"dijo \\\"hola\\\"\"", TipoToken.LIT_TEXTO);
        esUnSoloToken("\"a\\\\b\\nc\\td\"", TipoToken.LIT_TEXTO);
    }

    // ════════════════════════════════════════════════════════════════════
    //  Operadores y delimitadores (docs/05 §5.6 y §5.7)
    // ════════════════════════════════════════════════════════════════════

    @Test
    void operadores() {
        for (String op : List.of("<", ">", "<=", ">=", "==", "!=")) {
            esUnSoloToken(op, TipoToken.OP_REL);
        }
        esUnSoloToken("=", TipoToken.OP_ASIG);
        esUnSoloToken("->", TipoToken.OP_DIR);
        for (String op : List.of("+", "-", "*", "/")) {
            esUnSoloToken(op, TipoToken.OP_ARIT);
        }
    }

    @Test
    void delimitadores() {
        esUnSoloToken("{", TipoToken.LLAVE_A);
        esUnSoloToken("}", TipoToken.LLAVE_C);
        esUnSoloToken("(", TipoToken.PAREN_A);
        esUnSoloToken(")", TipoToken.PAREN_C);
        esUnSoloToken(";", TipoToken.PUNTO_COMA);
        esUnSoloToken(",", TipoToken.COMA);
    }

    @Test
    void coincidenciaMasLargaEnOperadores() {
        // "->" gana sobre "-" + ">"; ">=" gana sobre ">" + "="
        assertEquals(List.of("x", "->", "5min"), lexemas("x->5min"));
        assertEquals(List.of("a", ">=", "b"), lexemas("a>=b"));
    }

    // ════════════════════════════════════════════════════════════════════
    //  Comentarios y espacios: se descartan
    // ════════════════════════════════════════════════════════════════════

    @Test
    void comentariosNoGeneranTokens() {
        assertEquals(List.of("x"), lexemas("// nota\nx"));
        assertEquals(List.of("x", "y"), lexemas("x /* a\nb */ y"));
        assertEquals(List.of("x"), lexemas("x /** varios ** asteriscos **/"));
        assertEquals(List.of(), lexemas("   \t\r\n  "));
    }

    @Test
    void comentariosDeBloqueNoSeAnidan() {
        // termina en el primer */  →  quedan "c", "*", "/"
        assertEquals(List.of("c", "*", "/"), lexemas("/* a /* b */ c */"));
    }

    // ════════════════════════════════════════════════════════════════════
    //  ERRORES LÉXICOS (docs/06): uno por código
    // ════════════════════════════════════════════════════════════════════

    @Test
    void lex001CaracterNoReconocido() {
        assertEquals(List.of("LEX-001"), errores("#"));
        assertEquals(List.of("LEX-001"), errores("$"));
        assertEquals(List.of("LEX-001"), errores(".5"));        // '.' suelto
        assertEquals(List.of("LEX-001"), errores("40 %"));      // '%' suelto
        // recuperación: se descarta solo ese carácter y se sigue
        assertEquals(List.of("x", "y"), lexemas("x # y"));
    }

    @Test
    void lex002CadenaSinCierre() {
        assertEquals(List.of("LEX-002"), errores("\"Alerta"));
        assertEquals(List.of("LEX-002"), errores("\"fin\\"));
        // recuperación: se descarta hasta el fin de la línea y sigue en la siguiente
        assertEquals(List.of("}"), lexemas("\"Calor;\n}"));
    }

    @Test
    void lex003OperadorIncompleto() {
        assertEquals(List.of("LEX-003"), errores("!"));
        assertEquals(List.of("LEX-003"), errores("! ="));
        assertEquals(List.of("="), lexemas("! ="));   // se descarta solo el '!'
    }

    @Test
    void lex004UbicacionMalFormada() {
        assertEquals(List.of("LEX-004"), errores("@"));
        assertEquals(List.of("LEX-004"), errores("@A"));
        assertEquals(List.of("LEX-004"), errores("@1"));
        assertEquals(List.of("LEX-004"), errores("@a1"));
    }

    @Test
    void lex005LiteralRealIncompleto() {
        assertEquals(List.of("LEX-005"), errores("25."));
        assertEquals(List.of("LEX-005"), errores("25.C"));
        assertEquals(List.of("C"), lexemas("25.C"));   // se descarta "25." y la C es ID
    }

    @Test
    void lex006EscapeInvalido() {
        assertEquals(List.of("LEX-006"), errores("\"a\\x\""));
        // recuperación: se ignora el escape y el texto sí se entrega
        assertEquals(List.of(TipoToken.LIT_TEXTO), tipos("\"a\\x\""));
    }

    @Test
    void lex007ComentarioSinCierre() {
        assertEquals(List.of("LEX-007"), errores("/* nota"));
        assertEquals(List.of("LEX-007"), errores("/* casi *"));
        assertEquals(List.of("x"), lexemas("x /* nota"));
    }

    @Test
    void programaSinErroresNoReportaNada() {
        String programa = "dome Tropical01 {\n"
                + "    sensor temperature temp @A1;\n"
                + "    every 10min {\n"
                + "        if (temp > 30C and humedad >= 80.5%) {\n"
                + "            activate ventilador -> 5min;\n"
                + "            alert \"Temperatura elevada\";\n"
                + "        }\n"
                + "    }\n"
                + "}\n";
        assertEquals(List.of(), errores(programa));
    }

    /** El ejemplo completo de docs/06: un error de cada tipo, con su línea y columna. */
    @Test
    void ejemploCompletoDelDoc06() {
        String programa = "sensor temperature temp @A;\n"
                + "if (temp > 25. and humedad ! 40%) {\n"
                + "    alert \"Calor;\n"
                + "}\n"
                + "x = 5 # comentario\n"
                + "log \"a\\x b\";\n"
                + "/* falta cerrar";
        List<ErrorLexico> errores = new Lexer(programa).analizar().errores();

        assertEquals(7, errores.size());
        revisarError(errores.get(0), "LEX-004", 1, 25);
        revisarError(errores.get(1), "LEX-005", 2, 12);
        revisarError(errores.get(2), "LEX-003", 2, 28);
        revisarError(errores.get(3), "LEX-002", 3, 11);
        revisarError(errores.get(4), "LEX-001", 5, 7);
        revisarError(errores.get(5), "LEX-006", 6, 7);
        revisarError(errores.get(6), "LEX-007", 7, 1);
    }

    private void revisarError(ErrorLexico error, String codigo, int linea, int columna) {
        assertEquals(codigo, error.codigo());
        assertEquals(linea, error.linea(), codigo + " línea");
        assertEquals(columna, error.columna(), codigo + " columna");
        assertTrue(error.mensaje().startsWith("Error léxico: "));
    }

    // ════════════════════════════════════════════════════════════════════
    //  Posición y tabla de símbolos
    // ════════════════════════════════════════════════════════════════════

    @Test
    void llevaLineaYColumna() {
        // "sensor" está en la línea 2, después de 4 espacios → columna 5
        List<Token> tokens = new Lexer("dome X {\n    sensor").analizar().tokens();
        Token sensor = tokens.get(3);
        assertEquals(TipoToken.PR_SENSOR, sensor.tipo());
        assertEquals(2, sensor.linea());
        assertEquals(5, sensor.columna());
    }

    @Test
    void tablaDeSimbolos() {
        ResultadoLexico resultado = new Lexer("riego riego\nluz riego").analizar();
        List<Simbolo> simbolos = resultado.simbolos();

        assertEquals(2, simbolos.size());
        assertEquals(new Simbolo("riego", "ID", 1, List.of(1, 2), 3), simbolos.get(0));
        assertEquals(new Simbolo("luz", "ID", 2, List.of(2), 1), simbolos.get(1));
    }

    @Test
    void reservadasNoEntranALaTablaDeSimbolos() {
        assertEquals(0, new Lexer("dome sensor if").analizar().simbolos().size());
    }
}
