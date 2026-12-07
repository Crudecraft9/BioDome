package bdl.lexer;

/**
 * Un TOKEN es una "palabra" del programa ya clasificada.
 *
 * Ejemplo: en el código  "sensor temp"  el lexer produce dos tokens:
 *
 *     tipo            categoria           lexema    linea  columna
 *     PR_SENSOR       PALABRA_RESERVADA   "sensor"  1      1
 *     ID              IDENTIFICADOR       "temp"    1      8
 *
 * Es un "record": una clase de Java que solo guarda datos.
 * Java genera automáticamente el constructor y los métodos para leerlos:
 * token.tipo(), token.lexema(), token.linea(), ...
 *
 * Estos mismos campos son los que recibe el frontend en JSON
 * (ver la interfaz Token en frontend/src/api.ts).
 */
public record Token(
        TipoToken tipo,      // qué es (PR_SENSOR, ID, ...)
        String categoria,    // grupo al que pertenece (PALABRA_RESERVADA, IDENTIFICADOR, ...)
        String lexema,       // el texto tal cual aparece en el código
        int linea,           // línea donde empieza (la primera es 1)
        int columna          // columna donde empieza (la primera es 1)
) {}
