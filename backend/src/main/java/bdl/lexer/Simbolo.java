package bdl.lexer;

/**
 * Una fila de la TABLA DE SÍMBOLOS (docs/12-tabla-de-simbolos.md).
 *
 * La tabla guarda TODO lo que lee el analizador léxico, en orden:
 * cada token es una fila (si "temp" aparece 3 veces, son 3 filas),
 * y también los lexemas que dieron error léxico, con existe = false.
 *
 * Ejemplo:  "riego = 5;\nriego #"  produce:
 *     lexema   token        categoria       linea  columna  existe
 *     riego    ID           IDENTIFICADOR   1      1        sí
 *     =        OP_ASIG      OPERADOR        1      7        sí
 *     5        LIT_ENTERO   LITERAL         1      9        sí
 *     ;        PUNTO_COMA   DELIMITADOR     1      10       sí
 *     riego    ID           IDENTIFICADOR   2      1        sí
 *     #        ERROR        ERROR           2      7        no
 *
 * Para los identificadores, el sintáctico agrega después categoría
 * (domo/sensor/actuador), tipo y ubicación (ver Declaracion.java).
 */
public record Simbolo(
        String lexema,      // el texto tal cual: "temp", "sensor", "30C", ";", "#"
        String token,       // el tipo de token: "ID", "PR_SENSOR", "LIT_TEMP", ... o "ERROR"
        String categoria,   // "PALABRA_RESERVADA", "IDENTIFICADOR", "LITERAL", "OPERADOR", "DELIMITADOR" o "ERROR"
        int linea,          // línea donde está
        int columna,        // columna donde empieza
        boolean existe      // true si es un símbolo válido de BDL; false si dio error léxico
) {}
