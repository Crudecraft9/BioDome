package bdl.lexer;

import java.util.ArrayList;
import java.util.List;

/**
 * Tabla de PALABRAS RESERVADAS.
 *
 * Responde una sola pregunta: "¿este texto es una palabra reservada?"
 *
 *     PalabrasReservadas.buscar("dome")   →  TipoToken.PR_DOME
 *     PalabrasReservadas.buscar("riego")  →  null   (no es reservada)
 *
 * No hace falta escribir aquí las 23 palabras: ya están en TipoToken,
 * así que simplemente las recorremos.
 */
public class PalabrasReservadas {

    /**
     * Busca el texto entre las palabras reservadas.
     * Devuelve su tipo de token, o null si no es reservada.
     *
     * Distingue mayúsculas: "dome" es reservada, "Dome" no.
     */
    public static TipoToken buscar(String texto) {
        for (TipoToken tipo : TipoToken.values()) {
            if (tipo.esReservada() && tipo.palabra().equals(texto)) {
                return tipo;
            }
        }
        return null;
    }

    /** Devuelve la lista de todas las palabras reservadas (para mostrarlas en el IDE). */
    public static List<TipoToken> todas() {
        List<TipoToken> lista = new ArrayList<>();
        for (TipoToken tipo : TipoToken.values()) {
            if (tipo.esReservada()) {
                lista.add(tipo);
            }
        }
        return lista;
    }
}
