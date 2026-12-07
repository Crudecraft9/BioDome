package bdl.lexer;

import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;

/**
 * PRUEBAS AUTOMÁTICAS del analizador léxico.
 *
 * Cada método @Test le da un código al lexer y revisa que los tokens
 * sean los esperados. assertEquals(esperado, obtenido) falla si no son iguales.
 *
 * Correr:  cd backend  →  mvn test
 */
class LexerTest {

    /** Atajo: analiza el código y devuelve solo la lista de tokens. */
    private List<Token> tokensDe(String codigo) {
        return new Lexer(codigo).analizar().tokens();
    }

    @Test
    void reconoceTodasLasPalabrasReservadas() {
        for (TipoToken reservada : PalabrasReservadas.todas()) {
            List<Token> tokens = tokensDe(reservada.palabra());
            assertEquals(reservada, tokens.get(0).tipo(), "Falló con: " + reservada.palabra());
            assertEquals(TipoToken.EOF, tokens.get(1).tipo());
        }
    }

    @Test
    void hayVeintitresPalabrasReservadas() {
        assertEquals(23, PalabrasReservadas.todas().size());
    }

    @Test
    void palabraMasLargaQueReservadaEsIdentificador() {
        // "sensorAgua" NO debe partirse en "sensor" + "Agua"
        List<Token> tokens = tokensDe("sensorAgua");
        assertEquals(TipoToken.ID, tokens.get(0).tipo());
        assertEquals("sensorAgua", tokens.get(0).lexema());
    }

    @Test
    void distingueMayusculas() {
        assertEquals(TipoToken.PR_DOME, tokensDe("dome").get(0).tipo());
        assertEquals(TipoToken.ID, tokensDe("Dome").get(0).tipo());
    }

    @Test
    void declaracionDeSensor() {
        List<Token> tokens = tokensDe("sensor temperature temp");
        assertEquals(TipoToken.PR_SENSOR, tokens.get(0).tipo());
        assertEquals(TipoToken.PR_TEMPERATURE, tokens.get(1).tipo());
        assertEquals(TipoToken.ID, tokens.get(2).tipo());
    }

    @Test
    void llevaLineaYColumna() {
        // "sensor" está en la línea 2, después de 4 espacios → columna 5
        List<Token> tokens = tokensDe("dome X {\n    sensor");
        Token sensor = tokens.get(3);
        assertEquals(TipoToken.PR_SENSOR, sensor.tipo());
        assertEquals(2, sensor.linea());
        assertEquals(5, sensor.columna());
    }

    @Test
    void caracteresSinEspecificarQuedanNoClasificados() {
        assertEquals(TipoToken.NO_CLASIFICADO, tokensDe("{").get(0).tipo());
    }

    @Test
    void tablaDeSimbolosCuentaApariciones() {
        ResultadoLexico resultado = new Lexer("riego riego\nluz").analizar();
        List<Simbolo> simbolos = resultado.simbolos();

        assertEquals(2, simbolos.size());
        assertEquals(new Simbolo("riego", 1, 2), simbolos.get(0));
        assertEquals(new Simbolo("luz", 2, 1), simbolos.get(1));
    }
}
