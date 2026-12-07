package bdl.lexer;

/**
 * Un error encontrado durante el análisis léxico.
 *
 * Ejemplo (cuando se especifique el catálogo de errores):
 *     codigo     mensaje                          linea  columna
 *     LEX-001    Carácter no reconocido '#'       3      10
 *
 * Por ahora el lexer todavía no genera errores (ver docs/06-errores-lexicos.md).
 */
public record ErrorLexico(
        String codigo,
        String mensaje,
        int linea,
        int columna
) {}
