package bdl.parser;

/**
 * Lo que el parser aprende de cada DECLARACIÓN.
 * Completa la tabla de símbolos con las columnas que el léxico no puede saber
 * (docs/12-tabla-de-simbolos.md §3):
 *
 *     sensor temperature temp @A1;
 *     → nombre "temp", categoria "sensor", tipo "temperature", ubicacion "@A1", linea 3
 *
 * El nombre del dome también se anota, con categoria "domo" (sin tipo ni ubicación).
 */
public record Declaracion(
        String nombre,
        String categoria,   // "domo", "sensor" o "actuador"
        String tipo,        // temperature, humidity, ... irrigation, ... ("" para el domo)
        String ubicacion,   // @A1 ("" para el domo)
        int linea           // línea de la declaración
) {}
