package bdl.parser;

import java.util.List;

/**
 * Todo lo que devuelve el analizador sintáctico en una sola caja:
 * el árbol, los errores sintácticos y las declaraciones encontradas.
 *
 * La API lo manda al frontend como JSON:
 *     { "arbol": {...}, "errores": [...], "declaraciones": [...] }
 */
public record ResultadoSintactico(
        Nodo arbol,
        List<ErrorSintactico> errores,
        List<Declaracion> declaraciones
) {}
