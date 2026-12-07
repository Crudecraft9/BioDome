package bdl.lexer;

import java.util.List;

/**
 * Todo lo que devuelve el analizador léxico en una sola caja:
 * la lista de tokens, la lista de errores y la tabla de símbolos.
 *
 * Es exactamente lo que la API manda al frontend como JSON:
 *     { "tokens": [...], "errores": [...], "simbolos": [...] }
 */
public record ResultadoLexico(
        List<Token> tokens,
        List<ErrorLexico> errores,
        List<Simbolo> simbolos
) {}
