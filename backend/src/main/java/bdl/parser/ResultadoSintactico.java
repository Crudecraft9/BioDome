package bdl.parser;

import java.util.List;

/**
 * Todo lo que devuelve el analizador sintáctico en una sola caja:
 * los dos árboles, los errores sintácticos y las declaraciones encontradas.
 *
 *   arbol       el AST: solo lo importante (pestaña "Árbol")
 *   derivacion  el árbol de derivación: reglas y todos los tokens (pestaña "Derivación").
 *               Es null si hubo errores sintácticos.
 *
 * La API lo manda al frontend como JSON:
 *     { "arbol": {...}, "derivacion": {...}, "errores": [...], "declaraciones": [...] }
 */
public record ResultadoSintactico(
        Nodo arbol,
        Nodo derivacion,
        List<ErrorSintactico> errores,
        List<Declaracion> declaraciones
) {}
