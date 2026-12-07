package bdl.lexer;

/**
 * Una fila de la TABLA DE SÍMBOLOS.
 *
 * Cada identificador distinto que escribe el usuario (nombre del domo,
 * de un sensor o de un actuador) aparece una sola vez en la tabla.
 *
 * Ejemplo:  "riego riego luz"  produce:
 *     nombre   primeraLinea   apariciones
 *     riego    1              2
 *     luz      1              1
 */
public record Simbolo(
        String nombre,       // el identificador
        int primeraLinea,    // línea donde apareció por primera vez
        int apariciones      // cuántas veces aparece en todo el programa
) {}
