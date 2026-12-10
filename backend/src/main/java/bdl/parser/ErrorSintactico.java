package bdl.parser;

/**
 * Un ERROR SINTÁCTICO: los tokens están bien escritos, pero en un orden
 * que la gramática no permite.
 *
 *     sensor temperature temp @A1        ← falta el ';'
 *     → SIN-001  "Se esperaba ';' al final de la declaración y llegó 'sensor'"
 *
 * La línea y la columna son las del token donde se notó el error.
 *
 * Catálogo completo (docs/14-analizador-sintactico.md §5):
 *     SIN-001  falta un símbolo esperado       SIN-004  condición mal formada
 *     SIN-002  tipo de sensor/actuador inválido SIN-005  texto después del dome
 *     SIN-003  instrucción no válida           SIN-006  declaración después de every
 */
public record ErrorSintactico(
        String codigo,
        String mensaje,
        int linea,
        int columna
) {}
