package bdl.lexer;

/**
 * Un error encontrado durante el análisis léxico.
 *
 * Ejemplo:
 *     codigo     mensaje                                      linea  columna
 *     LEX-001    Error léxico: carácter no reconocido '#'     5      7
 *
 * La línea y la columna son las del PRIMER carácter del lexema con error.
 *
 * Catálogo completo (docs/06-errores-lexicos.md):
 *     LEX-001  carácter no reconocido      LEX-005  literal real incompleto
 *     LEX-002  cadena sin cierre           LEX-006  escape inválido
 *     LEX-003  operador incompleto         LEX-007  comentario sin cierre
 *     LEX-004  ubicación mal formada
 */
public record ErrorLexico(
        String codigo,
        String mensaje,
        int linea,
        int columna
) {}
