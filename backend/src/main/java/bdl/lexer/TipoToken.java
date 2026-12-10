package bdl.lexer;

/**
 * Lista de TODOS los tipos de token que existen en BioDome (BDL).
 *
 * Es un "enum": un tipo con un número fijo de valores posibles.
 *
 * Cada palabra reservada se escribe así:
 *
 *     PR_DOME("dome", "Declara un ecosistema artificial."),
 *     ───┬───  ──┬──   ─────────────┬──────────────────
 *        │       │                  └─ descripción (se muestra en el IDE)
 *        │       └─ cómo se escribe en el código .bdl
 *        └─ nombre del token
 *
 * Los tokens que NO son palabras reservadas (ID, literales, operadores,
 * delimitadores y EOF) llevan null en lugar del texto, porque no tienen
 * un texto fijo ("25", "30C" y "@A1" son lexemas distintos del mismo tipo).
 *
 * ► Para agregar una palabra reservada nueva solo hay que añadir una línea aquí.
 *   La tabla de reservadas (PalabrasReservadas) se arma sola a partir de esta lista.
 */
public enum TipoToken {

    // ── Estructura ──────────────────────────────────────────────
    PR_DOME("dome", "Declara un ecosistema artificial."),
    PR_SENSOR("sensor", "Declara un sensor."),
    PR_ACTUATOR("actuator", "Declara un actuador."),

    // ── Tipos de sensor ─────────────────────────────────────────
    PR_TEMPERATURE("temperature", "Tipo de sensor de temperatura."),
    PR_HUMIDITY("humidity", "Tipo de sensor de humedad ambiental."),
    PR_SOIL("soil", "Tipo de sensor de humedad del suelo."),
    PR_LIGHT("light", "Tipo de sensor de iluminación."),
    PR_CO2("co2", "Tipo de sensor de CO2."),

    // ── Tipos de actuador ───────────────────────────────────────
    PR_IRRIGATION("irrigation", "Tipo de actuador de riego."),
    PR_VENTILATION("ventilation", "Tipo de actuador de ventilación."),
    PR_LIGHTING("lighting", "Tipo de actuador de iluminación."),

    // ── Acciones ────────────────────────────────────────────────
    PR_ACTIVATE("activate", "Enciende un actuador."),
    PR_DEACTIVATE("deactivate", "Apaga un actuador."),
    PR_ALERT("alert", "Genera una alerta."),
    PR_LOG("log", "Registra un evento."),

    // ── Control ─────────────────────────────────────────────────
    PR_EVERY("every", "Define un intervalo de monitoreo."),
    PR_IF("if", "Inicia una condición."),
    PR_ELSE("else", "Rama alternativa."),

    // ── Lógicos y booleanos ─────────────────────────────────────
    PR_AND("and", "Conjunción lógica."),
    PR_OR("or", "Disyunción lógica."),
    PR_NOT("not", "Negación lógica."),
    PR_TRUE("true", "Literal booleano verdadero."),
    PR_FALSE("false", "Literal booleano falso."),

    // ── Tokens que NO son palabras reservadas ───────────────────
    //    (llevan null porque no tienen un texto fijo)
    ID(null, "Identificador definido por el usuario."),

    // Literales (docs/03 y docs/05 §5.3–5.5)
    LIT_ENTERO(null, "Número entero: 25"),
    LIT_REAL(null, "Número con decimales: 25.5"),
    LIT_TEMP(null, "Temperatura en grados Celsius: 30C, 25.5C"),
    LIT_HUMEDAD(null, "Porcentaje de humedad: 40%, 80.5%"),
    LIT_TIEMPO(null, "Duración: 500ms, 5s, 10min, 2h"),
    LIT_LUZ(null, "Intensidad luminosa en lux: 500lx"),
    LIT_CO2(null, "Concentración de CO2 en ppm: 800ppm"),
    LIT_UBICACION(null, "Posición física: @A1"),
    LIT_TEXTO(null, "Texto entre comillas: \"Alerta\""),

    // Operadores (docs/05 §5.6)
    OP_REL(null, "Operador relacional: < > <= >= == !="),
    OP_ASIG(null, "Asignación: ="),
    OP_DIR(null, "Duración de una acción: ->"),
    OP_ARIT(null, "Operador aritmético: + - * /"),

    // Delimitadores (docs/05 §5.7)
    LLAVE_A(null, "Abre bloque: {"),
    LLAVE_C(null, "Cierra bloque: }"),
    PAREN_A(null, "Abre paréntesis: ("),
    PAREN_C(null, "Cierra paréntesis: )"),
    PUNTO_COMA(null, "Fin de instrucción: ;"),
    COMA(null, "Separador: ,"),

    EOF(null, "Fin de archivo.");

    // ── Datos que guarda cada valor del enum ────────────────────

    private final String palabra;      // texto en el código ("dome"), o null
    private final String descripcion;  // explicación para el IDE

    TipoToken(String palabra, String descripcion) {
        this.palabra = palabra;
        this.descripcion = descripcion;
    }

    public String palabra() {
        return palabra;
    }

    public String descripcion() {
        return descripcion;
    }

    /** true si este token es una palabra reservada (tiene texto propio). */
    public boolean esReservada() {
        return palabra != null;
    }

    /**
     * Grupo al que pertenece el token. El IDE lo usa para dar color.
     * Se deduce del nombre: LIT_… es literal, OP_… es operador.
     */
    public String categoria() {
        if (esReservada()) {
            return "PALABRA_RESERVADA";
        }
        if (this == ID) {
            return "IDENTIFICADOR";
        }
        if (this == EOF) {
            return "FIN";
        }
        if (name().startsWith("LIT_")) {
            return "LITERAL";
        }
        if (name().startsWith("OP_")) {
            return "OPERADOR";
        }
        return "DELIMITADOR";
    }
}
