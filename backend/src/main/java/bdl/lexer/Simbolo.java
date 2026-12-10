package bdl.lexer;

import java.util.List;

/**
 * Una fila de la TABLA DE SÍMBOLOS (docs/12-tabla-de-simbolos.md).
 *
 * Cada identificador distinto que escribe el usuario (nombre del domo,
 * de un sensor o de un actuador) aparece una sola vez en la tabla.
 *
 * Ejemplo:  "riego riego\nluz riego"  produce:
 *     nombre   token   primeraLinea   lineas   apariciones
 *     riego    ID      1              [1, 2]   3
 *     luz      ID      2              [2]      1
 *
 * Las columnas categoria, tipo, unidad y ubicacion las llenará el
 * analizador sintáctico (siguiente etapa), no el léxico.
 */
public record Simbolo(
        String nombre,         // el identificador
        String token,          // siempre "ID" en esta etapa
        int primeraLinea,      // línea donde apareció por primera vez
        List<Integer> lineas,  // todas las líneas donde aparece (sin repetir)
        int apariciones        // cuántas veces aparece en todo el programa
) {}
