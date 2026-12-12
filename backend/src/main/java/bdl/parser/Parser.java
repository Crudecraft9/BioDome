package bdl.parser;

import bdl.lexer.TipoToken;
import bdl.lexer.Token;

import java.util.ArrayList;
import java.util.List;

/**
 * ANALIZADOR SINTÁCTICO de BioDome (BDL).
 *
 * Recibe la lista de tokens que hizo el lexer y revisa que vengan en el
 * ORDEN que permite la gramática. Si sí, construye el árbol sintáctico.
 *
 *     tokens:  PR_SENSOR  PR_TEMPERATURE  ID  LIT_UBICACION  PUNTO_COMA
 *     regla:   declaracion → sensor tipoSensor ID LIT_UBICACION ;      ✔
 *
 * LA GRAMÁTICA (docs/14-analizador-sintactico.md §2)
 *
 *     programa     → dome ID { declaracion* every* } EOF
 *     declaracion  → sensor tipoSensor ID LIT_UBICACION ;
 *                  | actuator tipoActuador ID LIT_UBICACION ;
 *     every        → every LIT_TIEMPO bloque
 *     bloque       → { instruccion* }
 *     instruccion  → if ( condicion ) bloque [ else bloque ]
 *                  | activate ID [ -> LIT_TIEMPO ] ;
 *                  | deactivate ID ;
 *                  | alert LIT_TEXTO ;
 *                  | log LIT_TEXTO ;
 *     condicion    → termino { or termino }
 *     termino      → factor { and factor }
 *     factor       → not factor | ( condicion ) | true | false | comparacion
 *     comparacion  → valor OP_REL valor
 *     valor        → ID | [ - ] numero
 *
 * CÓMO TRABAJA: DESCENSO RECURSIVO
 *   Cada regla de la gramática es UN método con el mismo nombre:
 *   programa(), declaracion(), every(), bloque(), instruccion(), condicion()...
 *   Un método "llama" a otro cuando la regla usa otra regla.
 *   Así, leer este código es leer la gramática.
 *
 *   Para decidir qué camino tomar, el parser solo mira el token ACTUAL
 *   (un token de anticipación, por eso la gramática es LL(1)).
 *   Ejemplo: en instruccion(), si el token es "if" va a si(); si es
 *   "activate" va a activar(); y así.
 *
 * LOS DOS ÁRBOLES QUE CONSTRUYE
 *   - AST (árbol sintáctico abstracto): solo lo importante. Sin ';', '{', '('.
 *     Es el que se ve en la pestaña "Árbol".
 *   - ÁRBOL DE DERIVACIÓN: muestra qué REGLA de la gramática se usó en cada
 *     parte. Los nodos de adentro son reglas (declaracion, bloque, factor...)
 *     y las hojas son TODOS los tokens, en orden. Pestaña "Derivación".
 *
 *   Cómo se arma el de derivación: con una PILA de reglas abiertas.
 *     abrir("regla")  al entrar a un método: crea el nodo y lo pone arriba de la pila
 *     avanzar()       cada token aceptado se cuelga como hoja de la regla de arriba
 *     cerrar()        al terminar el método: quita la regla de la pila
 *
 * ERRORES Y RECUPERACIÓN (MODO PÁNICO)
 *   Cuando algo no cuadra, el parser:
 *     1. Anota el error con su línea y columna.
 *     2. Abandona la instrucción que estaba leyendo (lanza ErrorDeSintaxis).
 *     3. Se salta tokens hasta un punto seguro (un ';', una '}' o el inicio
 *        de otra instrucción) y sigue. Así encuentra TODOS los errores
 *        en una pasada, uno por instrucción.
 */
public final class Parser {

    // ── Los tokens y el cursor ──────────────────────────────────────────

    private final List<Token> tokens;  // lo que entregó el lexer (termina en EOF)
    private int posicion = 0;          // índice del token que toca revisar

    // ── Lo que se va acumulando ─────────────────────────────────────────

    private final List<ErrorSintactico> errores = new ArrayList<>();
    private final List<Declaracion> declaraciones = new ArrayList<>();

    // ── El árbol de derivación ──────────────────────────────────────────

    // Reglas que se están leyendo ahora. La de hasta arriba (la última) es la
    // que recibe los tokens y las reglas nuevas como hijos.
    private final List<Nodo> pilaDeReglas = new ArrayList<>();

    /**
     * "Aviso" que se lanza cuando una regla falla, para salir de ella
     * de golpe y llegar al lugar donde se hace la recuperación.
     * El error ya se anotó ANTES de lanzarlo.
     */
    private static final class ErrorDeSintaxis extends RuntimeException {
    }

    public Parser(List<Token> tokens) {
        this.tokens = new ArrayList<>(tokens);
        // El parser necesita que la lista termine en EOF para saber cuándo parar.
        // El lexer siempre lo pone; esto es solo por seguridad.
        if (this.tokens.isEmpty() || this.tokens.get(this.tokens.size() - 1).tipo() != TipoToken.EOF) {
            this.tokens.add(new Token(TipoToken.EOF, TipoToken.EOF.categoria(), "", 1, 1));
        }
    }

    // ════════════════════════════════════════════════════════════════════
    //  PUNTO DE ENTRADA
    //  programa → dome ID { declaracion* every* } EOF
    // ════════════════════════════════════════════════════════════════════

    /** Revisa todos los tokens y devuelve el árbol, los errores y las declaraciones. */
    public ResultadoSintactico analizar() {
        Nodo programa = new Nodo("programa", "", tokens.get(0));

        // Raíz del árbol de derivación: la regla inicial. Se queda en la pila hasta el final.
        Nodo derivacion = new Nodo("programa", "", tokens.get(0));
        pilaDeReglas.add(derivacion);

        Nodo dome = dome();
        if (dome == null) {
            // Ni siquiera se encontró la '{' del dome: no hay nada más que revisar.
            return new ResultadoSintactico(programa, null, errores, declaraciones);
        }
        programa.agregar(dome);

        // Después de la '}' del dome ya no debe haber nada.
        if (es(TipoToken.EOF)) {
            derivacion.agregar(new Nodo("EOF", "", actual())); // la última hoja: programa → ... EOF
        } else {
            reportar("SIN-005", "Ya se cerró el dome: no debe haber nada después, y llegó " + describir(actual()));
        }

        // Con errores no se entrega el árbol de derivación: el programa NO se
        // pudo derivar con la gramática, y al saltar tokens el árbol queda a medias.
        if (!errores.isEmpty()) {
            derivacion = null;
        }
        return new ResultadoSintactico(programa, derivacion, errores, declaraciones);
    }

    // ════════════════════════════════════════════════════════════════════
    //  dome ID { declaracion* every* }
    // ════════════════════════════════════════════════════════════════════

    private Nodo dome() {
        Nodo dome = new Nodo("dome", "?", actual());

        // 1. La cabecera: dome Nombre {
        try {
            esperar(TipoToken.PR_DOME, "'dome' al inicio del programa");
            Token nombre = esperar(TipoToken.ID, "el nombre del dome");
            dome = new Nodo("dome", nombre.lexema(), nombre);
            declaraciones.add(new Declaracion(nombre.lexema(), "domo", "", "", nombre.linea()));
            esperar(TipoToken.LLAVE_A, "'{' después del nombre del dome");
        } catch (ErrorDeSintaxis e) {
            // La cabecera está mal: buscamos su '{' para poder revisar el resto.
            saltarHastaLlaveAbierta();
            if (!es(TipoToken.LLAVE_A)) {
                return null; // no hay cuerpo que revisar
            }
            avanzar(); // nos comemos la '{'
        }

        // 2. El cuerpo: primero declaraciones, luego bloques every.
        boolean yaHuboEvery = false;
        while (!es(TipoToken.LLAVE_C) && !es(TipoToken.EOF)) {
            int posicionAlEmpezar = posicion;
            try {
                if (es(TipoToken.PR_SENSOR) || es(TipoToken.PR_ACTUATOR)) {
                    if (yaHuboEvery) {
                        // Se reporta, pero la declaración sí se revisa (no se lanza el aviso).
                        reportar("SIN-006", "Las declaraciones de sensor y actuator van antes de los bloques every");
                    }
                    dome.agregar(declaracion());
                } else if (es(TipoToken.PR_EVERY)) {
                    yaHuboEvery = true;
                    dome.agregar(every());
                } else {
                    throw error("SIN-003", "sensor, actuator o every dentro del dome");
                }
            } catch (ErrorDeSintaxis e) {
                sincronizar(posicionAlEmpezar);
            }
        }

        // 3. La llave que cierra el dome.
        cerrarBloque("el dome");
        return dome;
    }

    // ════════════════════════════════════════════════════════════════════
    //  declaracion → sensor   tipoSensor   ID LIT_UBICACION ;
    //              | actuator tipoActuador ID LIT_UBICACION ;
    // ════════════════════════════════════════════════════════════════════

    private Nodo declaracion() {
        abrir("declaracion");
        Token palabra = avanzar(); // "sensor" o "actuator" (ya sabemos que es uno de los dos)
        boolean esSensor = palabra.tipo() == TipoToken.PR_SENSOR;

        // El tipo depende de si es sensor o actuador.
        if (esSensor && !esTipoDeSensor(actual().tipo())) {
            throw error("SIN-002", "un tipo de sensor (temperature, humidity, soil, light o co2)");
        }
        if (!esSensor && !esTipoDeActuador(actual().tipo())) {
            throw error("SIN-002", "un tipo de actuador (irrigation, ventilation o lighting)");
        }
        abrir(esSensor ? "tipoSensor" : "tipoActuador");
        Token tipo = avanzar();
        cerrar();

        Token nombre = esperar(TipoToken.ID, "el nombre del " + palabra.lexema());
        Token ubicacion = esperar(TipoToken.LIT_UBICACION, "la ubicación del " + palabra.lexema() + " (por ejemplo @A1)");

        // Se anota antes del ';' para no perderla si solo falta el punto y coma.
        String categoria = esSensor ? "sensor" : "actuador";
        declaraciones.add(new Declaracion(nombre.lexema(), categoria, tipo.lexema(), ubicacion.lexema(), nombre.linea()));

        esperar(TipoToken.PUNTO_COMA, "';' al final de la declaración");
        cerrar();

        Nodo nodo = new Nodo(palabra.lexema(), nombre.lexema(), palabra);
        nodo.agregar(new Nodo("tipo", tipo.lexema(), tipo));
        nodo.agregar(new Nodo("ubicación", ubicacion.lexema(), ubicacion));
        return nodo;
    }

    // ════════════════════════════════════════════════════════════════════
    //  every → every LIT_TIEMPO bloque
    // ════════════════════════════════════════════════════════════════════

    private Nodo every() {
        abrir("every");
        Token palabra = avanzar(); // "every"
        Nodo nodo = new Nodo("every", "?", palabra);

        try {
            Token tiempo = esperar(TipoToken.LIT_TIEMPO, "un tiempo después de every (por ejemplo 10min)");
            nodo = new Nodo("every", tiempo.lexema(), palabra);
        } catch (ErrorDeSintaxis e) {
            // Falta el tiempo: lo saltamos y aun así revisamos el bloque.
            saltarHastaLlaveAbierta();
        }

        bloque(nodo);
        cerrar();
        return nodo;
    }

    // ════════════════════════════════════════════════════════════════════
    //  bloque → { instruccion* }
    //  Las instrucciones que se encuentren se meten como hijos de "padre".
    // ════════════════════════════════════════════════════════════════════

    private void bloque(Nodo padre) {
        abrir("bloque");
        esperar(TipoToken.LLAVE_A, "'{' para abrir el bloque de " + padre.tipo());

        while (!es(TipoToken.LLAVE_C) && !es(TipoToken.EOF)) {
            int posicionAlEmpezar = posicion;
            try {
                padre.agregar(instruccion());
            } catch (ErrorDeSintaxis e) {
                sincronizar(posicionAlEmpezar);
            }
        }

        cerrarBloque(padre.tipo());
        cerrar();
    }

    // ════════════════════════════════════════════════════════════════════
    //  instruccion → if ... | activate ... | deactivate ... | alert ... | log ...
    //  El token actual decide cuál regla usar.
    // ════════════════════════════════════════════════════════════════════

    private Nodo instruccion() {
        abrir("instruccion");
        Nodo nodo;
        if (es(TipoToken.PR_IF)) {
            nodo = si();
        } else if (es(TipoToken.PR_ACTIVATE)) {
            nodo = activar();
        } else if (es(TipoToken.PR_DEACTIVATE)) {
            nodo = desactivar();
        } else if (es(TipoToken.PR_ALERT) || es(TipoToken.PR_LOG)) {
            nodo = mensaje();
        } else if (es(TipoToken.PR_ELSE)) {
            reportar("SIN-003", "Hay un 'else' sin su 'if': el else va justo después de la '}' del if");
            throw new ErrorDeSintaxis();
        } else {
            throw error("SIN-003", "una instrucción (if, activate, deactivate, alert o log)");
        }
        cerrar();
        return nodo;
    }

    /** if ( condicion ) bloque [ else bloque ]   — se llama si() porque "if" no se puede usar como nombre en Java. */
    private Nodo si() {
        Token palabraIf = avanzar(); // "if"
        Nodo nodoIf = new Nodo("if", "", palabraIf);
        Nodo nodoCondicion = new Nodo("condición", "", palabraIf);

        // 1. La condición entre paréntesis.
        try {
            esperar(TipoToken.PAREN_A, "'(' después de if");
            nodoCondicion.agregar(condicion());
            esperar(TipoToken.PAREN_C, "')' para cerrar la condición del if");
        } catch (ErrorDeSintaxis e) {
            // La condición está mal: la saltamos y aun así revisamos el bloque.
            saltarHastaLlaveAbierta();
        }
        nodoIf.agregar(nodoCondicion);

        // 2. Lo que se hace si se cumple.
        Nodo entonces = new Nodo("entonces", "", actual());
        bloque(entonces);
        nodoIf.agregar(entonces);

        // 3. El else es opcional: solo se revisa si viene.
        if (es(TipoToken.PR_ELSE)) {
            Token palabraElse = avanzar();
            Nodo sino = new Nodo("sino", "", palabraElse);
            bloque(sino);
            nodoIf.agregar(sino);
        }
        return nodoIf;
    }

    /** activate ID [ -> LIT_TIEMPO ] ; */
    private Nodo activar() {
        Token palabra = avanzar(); // "activate"
        Token actuador = esperar(TipoToken.ID, "el nombre del actuador después de activate");
        Nodo nodo = new Nodo("activate", actuador.lexema(), palabra);

        // La duración es opcional: solo se revisa si viene la flecha.
        if (es(TipoToken.OP_DIR)) {
            avanzar(); // "->"
            Token tiempo = esperar(TipoToken.LIT_TIEMPO, "un tiempo después de '->' (por ejemplo 5min)");
            nodo.agregar(new Nodo("duración", tiempo.lexema(), tiempo));
        }

        esperar(TipoToken.PUNTO_COMA, "';' al final de la instrucción");
        return nodo;
    }

    /** deactivate ID ; */
    private Nodo desactivar() {
        Token palabra = avanzar(); // "deactivate"
        Token actuador = esperar(TipoToken.ID, "el nombre del actuador después de deactivate");
        esperar(TipoToken.PUNTO_COMA, "';' al final de la instrucción");
        return new Nodo("deactivate", actuador.lexema(), palabra);
    }

    /** alert LIT_TEXTO ;   o   log LIT_TEXTO ; */
    private Nodo mensaje() {
        Token palabra = avanzar(); // "alert" o "log"
        Token texto = esperar(TipoToken.LIT_TEXTO, "un texto entre comillas después de " + palabra.lexema());
        esperar(TipoToken.PUNTO_COMA, "';' al final de la instrucción");
        return new Nodo(palabra.lexema(), texto.lexema(), palabra);
    }

    // ════════════════════════════════════════════════════════════════════
    //  CONDICIONES
    //  Tres niveles para respetar la PRECEDENCIA:  not  >  and  >  or
    //  La regla de más abajo (factor) se aplica primero.
    //
    //     a > 1 or b > 2 and c > 3     se lee como     a > 1 or (b > 2 and c > 3)
    // ════════════════════════════════════════════════════════════════════

    /** condicion → termino { or termino } */
    private Nodo condicion() {
        abrir("condicion");
        Nodo izquierda = termino();
        while (es(TipoToken.PR_OR)) {
            Token or = avanzar();
            Nodo derecha = termino();
            Nodo nodo = new Nodo("or", "", or);
            nodo.agregar(izquierda);
            nodo.agregar(derecha);
            izquierda = nodo; // así "a or b or c" queda como ((a or b) or c)
        }
        cerrar();
        return izquierda;
    }

    /** termino → factor { and factor } */
    private Nodo termino() {
        abrir("termino");
        Nodo izquierda = factor();
        while (es(TipoToken.PR_AND)) {
            Token and = avanzar();
            Nodo derecha = factor();
            Nodo nodo = new Nodo("and", "", and);
            nodo.agregar(izquierda);
            nodo.agregar(derecha);
            izquierda = nodo;
        }
        cerrar();
        return izquierda;
    }

    /** factor → not factor | ( condicion ) | true | false | comparacion */
    private Nodo factor() {
        abrir("factor");
        Nodo nodo;
        if (es(TipoToken.PR_NOT)) {
            Token not = avanzar();
            nodo = new Nodo("not", "", not);
            nodo.agregar(factor());
        } else if (es(TipoToken.PAREN_A)) {
            avanzar(); // "("
            nodo = condicion(); // los paréntesis no hacen falta en el AST: su forma ya dice el orden
            esperar(TipoToken.PAREN_C, "')' para cerrar el paréntesis");
        } else if (es(TipoToken.PR_TRUE) || es(TipoToken.PR_FALSE)) {
            Token booleano = avanzar();
            nodo = new Nodo("booleano", booleano.lexema(), booleano);
        } else {
            nodo = comparacion();
        }
        cerrar();
        return nodo;
    }

    /** comparacion → valor OP_REL valor */
    private Nodo comparacion() {
        abrir("comparacion");
        Nodo izquierda = valor();
        if (!es(TipoToken.OP_REL)) {
            throw error("SIN-004", "un operador de comparación (>, <, >=, <=, == o !=)");
        }
        Token operador = avanzar();
        Nodo derecha = valor();

        Nodo nodo = new Nodo("comparación", operador.lexema(), operador);
        nodo.agregar(izquierda);
        nodo.agregar(derecha);
        cerrar();
        return nodo;
    }

    /**
     * valor → ID | [ - ] numero
     * Aquí se resuelve el SIGNO NEGATIVO (decisión de docs/08): el lexer
     * entrega "-" y "5C" por separado, y el parser los junta en "-5C".
     */
    private Nodo valor() {
        abrir("valor");
        if (es(TipoToken.ID)) {
            Token id = avanzar();
            cerrar();
            return new Nodo("ID", id.lexema(), id);
        }

        Token signo = null;
        if (es(TipoToken.OP_ARIT) && actual().lexema().equals("-")) {
            signo = avanzar();
        }

        if (esNumero(actual().tipo())) {
            abrir("numero");
            Token numero = avanzar();
            cerrar(); // cierra "numero"
            cerrar(); // cierra "valor"
            if (signo == null) {
                return new Nodo(numero.tipo().name(), numero.lexema(), numero);
            }
            return new Nodo(numero.tipo().name(), "-" + numero.lexema(), signo);
        }

        if (signo != null) {
            throw error("SIN-004", "un número después de '-'");
        }
        throw error("SIN-004", "un sensor o un número en la comparación");
    }

    // ════════════════════════════════════════════════════════════════════
    //  RECUPERACIÓN DE ERRORES
    // ════════════════════════════════════════════════════════════════════

    /**
     * MODO PÁNICO: después de un error, se salta tokens hasta un punto seguro.
     *   - un ';'  → se lo come y para (la instrucción mala terminó ahí)
     *   - una '}' → para sin comerla (la cierra el bloque)
     *   - una palabra que empieza instrucción (sensor, if, activate...) → para
     */
    private void sincronizar(int posicionAlEmpezar) {
        // Si la regla falló sin avanzar nada, nos saltamos ese token;
        // si no, volveríamos a fallar en el mismo lugar para siempre.
        if (posicion == posicionAlEmpezar) {
            avanzar();
        }

        while (!es(TipoToken.EOF)) {
            if (es(TipoToken.PUNTO_COMA)) {
                avanzar();
                return;
            }
            if (es(TipoToken.LLAVE_C) || empiezaInstruccion(actual().tipo())) {
                return;
            }
            avanzar();
        }
    }

    /**
     * Cuando la cabecera de un dome, every o if está mal, se salta hasta su '{'
     * para no perder el bloque. También para en ';', '}' o fin de archivo,
     * por si ese bloque no existe.
     */
    private void saltarHastaLlaveAbierta() {
        while (!es(TipoToken.LLAVE_A) && !es(TipoToken.PUNTO_COMA)
                && !es(TipoToken.LLAVE_C) && !es(TipoToken.EOF)) {
            avanzar();
        }
    }

    /** Espera la '}' de un bloque. Si falta, se reporta pero el bloque se queda en el árbol. */
    private void cerrarBloque(String deQue) {
        if (es(TipoToken.LLAVE_C)) {
            avanzar();
        } else {
            anotarEsperado("SIN-001", "'}' para cerrar el bloque de " + deQue);
        }
    }

    // ════════════════════════════════════════════════════════════════════
    //  AYUDANTES
    // ════════════════════════════════════════════════════════════════════

    /** El token que toca revisar. */
    private Token actual() {
        return tokens.get(posicion);
    }

    /** ¿El token actual es de este tipo? */
    private boolean es(TipoToken tipo) {
        return actual().tipo() == tipo;
    }

    /**
     * Devuelve el token actual y pasa al siguiente (en EOF se queda quieto).
     * El token se cuelga como HOJA del árbol de derivación, en la regla que se está leyendo.
     */
    private Token avanzar() {
        Token token = actual();
        if (token.tipo() != TipoToken.EOF) {
            reglaActual().agregar(new Nodo(token.tipo().name(), token.lexema(), token));
            posicion++;
        }
        return token;
    }

    // ════════════════════════════════════════════════════════════════════
    //  ÁRBOL DE DERIVACIÓN
    //  Si hay un error, el "throw" se salta los cerrar() y la pila queda
    //  desordenada. No importa: con errores el árbol de derivación no se entrega.
    // ════════════════════════════════════════════════════════════════════

    /** Empieza una regla: su nodo se cuelga de la regla actual y queda arriba de la pila. */
    private void abrir(String regla) {
        Nodo nodo = new Nodo(regla, "", actual());
        reglaActual().agregar(nodo);
        pilaDeReglas.add(nodo);
    }

    /** Termina la regla de arriba: la quita de la pila. */
    private void cerrar() {
        pilaDeReglas.remove(pilaDeReglas.size() - 1);
    }

    /** La regla que se está leyendo ahora (la de arriba de la pila). */
    private Nodo reglaActual() {
        return pilaDeReglas.get(pilaDeReglas.size() - 1);
    }

    /**
     * Si el token actual es del tipo esperado, lo devuelve y avanza.
     * Si no, reporta SIN-001 y abandona la regla.
     */
    private Token esperar(TipoToken tipo, String queSeEsperaba) {
        if (es(tipo)) {
            return avanzar();
        }
        throw error("SIN-001", queSeEsperaba);
    }

    /** Anota "Se esperaba X y llegó Y" y devuelve el aviso para lanzarlo con throw. */
    private ErrorDeSintaxis error(String codigo, String queSeEsperaba) {
        anotarEsperado(codigo, queSeEsperaba);
        return new ErrorDeSintaxis();
    }

    /** Anota "Se esperaba X y llegó Y" en la posición del token actual. */
    private void anotarEsperado(String codigo, String queSeEsperaba) {
        reportar(codigo, "Se esperaba " + queSeEsperaba + " y llegó " + describir(actual()));
    }

    /** Agrega un error en la posición del token actual. */
    private void reportar(String codigo, String descripcion) {
        Token token = actual();
        errores.add(new ErrorSintactico(codigo, "Error sintáctico: " + descripcion, token.linea(), token.columna()));
    }

    /** Cómo se nombra un token en un mensaje: 'sensor', o "el fin del archivo". */
    private String describir(Token token) {
        if (token.tipo() == TipoToken.EOF) {
            return "el fin del archivo";
        }
        return "'" + token.lexema() + "'";
    }

    private boolean esTipoDeSensor(TipoToken tipo) {
        return tipo == TipoToken.PR_TEMPERATURE || tipo == TipoToken.PR_HUMIDITY
                || tipo == TipoToken.PR_SOIL || tipo == TipoToken.PR_LIGHT || tipo == TipoToken.PR_CO2;
    }

    private boolean esTipoDeActuador(TipoToken tipo) {
        return tipo == TipoToken.PR_IRRIGATION || tipo == TipoToken.PR_VENTILATION
                || tipo == TipoToken.PR_LIGHTING;
    }

    /** Números que se pueden comparar (LIT_TIEMPO no: el tiempo solo va en every y en ->). */
    private boolean esNumero(TipoToken tipo) {
        return tipo == TipoToken.LIT_ENTERO || tipo == TipoToken.LIT_REAL
                || tipo == TipoToken.LIT_TEMP || tipo == TipoToken.LIT_HUMEDAD
                || tipo == TipoToken.LIT_LUZ || tipo == TipoToken.LIT_CO2;
    }

    /** Palabras con las que empieza una declaración o una instrucción (puntos seguros del modo pánico). */
    private boolean empiezaInstruccion(TipoToken tipo) {
        return tipo == TipoToken.PR_SENSOR || tipo == TipoToken.PR_ACTUATOR || tipo == TipoToken.PR_EVERY
                || tipo == TipoToken.PR_IF || tipo == TipoToken.PR_ACTIVATE || tipo == TipoToken.PR_DEACTIVATE
                || tipo == TipoToken.PR_ALERT || tipo == TipoToken.PR_LOG;
    }
}
