package bdl.parser;

import bdl.lexer.Token;

import java.util.ArrayList;
import java.util.List;

/**
 * Un NODO del árbol sintáctico.
 *
 * El parser no devuelve una lista plana como el lexer: devuelve un ÁRBOL,
 * porque un programa tiene partes dentro de otras partes.
 *
 *     dome Tropical01 { sensor temperature temp @A1; }
 *
 *     programa
 *     └─ dome  Tropical01
 *        └─ sensor  temp
 *           ├─ tipo  temperature
 *           └─ ubicación  @A1
 *
 * Cada nodo guarda:
 *   tipo     qué es: "dome", "sensor", "if", "comparación", "ID", ...
 *   valor    el dato importante: el nombre, el operador o el número ("" si no tiene)
 *   linea    dónde está en el código (para ir ahí al darle clic en el IDE)
 *   columna
 *   hijos    los nodos que están DENTRO de este
 */
public record Nodo(
        String tipo,
        String valor,
        int linea,
        int columna,
        List<Nodo> hijos
) {

    /** Crea un nodo sin hijos, en la posición de un token. */
    public Nodo(String tipo, String valor, Token token) {
        this(tipo, valor, token.linea(), token.columna(), new ArrayList<>());
    }

    /** Mete un nodo dentro de este (lo agrega al final de sus hijos). */
    public void agregar(Nodo hijo) {
        hijos.add(hijo);
    }
}
