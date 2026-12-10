# Genera UN AUTÓMATA POR CADA LEXEMA / TOKEN de BioDome (BDL) y su NEGADO.
#
#   - 23 palabras reservadas (una por palabra)
#   - ID y los 7 literales
#   - cada operador por separado (<, >, <=, >=, ==, !=, =, ->, +, -, *, /)
#   - cada delimitador ({ } ( ) ; ,), el comentario y los espacios
#
# Para cada uno: diagrama original, diagrama negado, tabla de transiciones,
# explicación y ejemplos con su recorrido. Además COMPRUEBA que cada autómata
# acepta exactamente lo mismo que su expresión regular.
#
# Uso (desde la carpeta BioDome):   python docs/img/generar_afd_por_lexema.py
# Necesita Graphviz (comando "dot").
#
# Cada autómata tiene sus PROPIOS estados (q0, q1, ...) y un sumidero qE.
import os
import random
import re
import subprocess

CARPETA = os.path.dirname(os.path.abspath(__file__))
SALIDA_IMG = os.path.join(CARPETA, "lexema")
DOC = os.path.join(CARPETA, "..", "11-automatas-por-lexema.md")


# ============================================================
# 1. Clases de caracteres que se usan en las etiquetas
# ============================================================
def es_digito(c):
    return "0" <= c <= "9"


def es_mayuscula(c):
    return "A" <= c <= "Z"


def es_letra(c):
    return ("a" <= c <= "z") or ("A" <= c <= "Z") or c == "_"


CLASES = {
    "D": es_digito,
    "M": es_mayuscula,
    "L": es_letra,
    "L, D": lambda c: es_letra(c) or es_digito(c),
    "esp": lambda c: c in " \t\r\n",
    # Para el comentario de bloque: aquí SÍ cuenta el salto de línea
    "≠ *": lambda c: c != "*",
    "≠ * /": lambda c: c not in "*/",
}


def coincide(etiqueta, c, otras):
    """¿El carácter c sigue la flecha con esta etiqueta?"""
    if etiqueta == "otro":
        # cualquier carácter que no use otra flecha del mismo estado, excepto salto de línea
        if c == "\n":
            return False
        for o in otras:
            if o != "otro" and coincide(o, c, []):
                return False
        return True
    if etiqueta in CLASES:
        return CLASES[etiqueta](c)
    # etiqueta literal: "s|h" = s o h
    return c in etiqueta.split("|")


def mostrar(etiqueta):
    # Cómo se ve la etiqueta en el diagrama
    if etiqueta == "esp":
        return "espacio, \\\\t, \\\\r, \\\\n"
    if etiqueta in CLASES:
        return etiqueta
    texto = etiqueta.replace("|", ", ")
    # Graphviz necesita escapar la diagonal invertida y la comilla
    return texto.replace("\\", "\\\\").replace('"', '\\"')


def mostrar_md(etiqueta):
    if etiqueta == "esp":
        return "espacio `\\t` `\\r` `\\n`"
    if etiqueta == "otro":
        return "otro"
    if etiqueta in CLASES:
        return "`%s`" % etiqueta
    partes = etiqueta.split("|")
    return " ".join("`%s`" % p for p in partes)


# ============================================================
# 2. Definición de los autómatas
# ============================================================
AUTOMATAS = []


def agregar(**datos):
    AUTOMATAS.append(datos)


# ---- 2.1 Palabras reservadas: una cadena lineal por palabra ----
RESERVADAS = [
    ("dome", "Declara un ecosistema artificial."),
    ("sensor", "Declara un sensor."),
    ("actuator", "Declara un actuador."),
    ("temperature", "Tipo de sensor de temperatura."),
    ("humidity", "Tipo de sensor de humedad ambiental."),
    ("soil", "Tipo de sensor de humedad del suelo."),
    ("light", "Tipo de sensor de iluminación."),
    ("co2", "Tipo de sensor de CO2."),
    ("irrigation", "Tipo de actuador de riego."),
    ("ventilation", "Tipo de actuador de ventilación."),
    ("lighting", "Tipo de actuador de iluminación."),
    ("activate", "Enciende un actuador."),
    ("deactivate", "Apaga un actuador."),
    ("alert", "Genera una alerta."),
    ("log", "Registra un evento."),
    ("every", "Define un intervalo de monitoreo."),
    ("if", "Inicia una condición."),
    ("else", "Rama alternativa."),
    ("and", "Conjunción lógica."),
    ("or", "Disyunción lógica."),
    ("not", "Negación lógica."),
    ("true", "Literal booleano verdadero."),
    ("false", "Literal booleano falso."),
]


def automata_de_palabra(palabra):
    # q0 -p-> q1 -a-> q2 ... -> qn (final)
    trans = []
    for i in range(len(palabra)):
        trans.append((i, i + 1, palabra[i]))
    return trans, len(palabra)


def explicar_palabra(palabra, token, tipo):
    n = len(palabra)
    if n <= 5:
        pasos = []
        for i in range(n):
            if i == 0:
                pasos.append("`q0`: todavía no lee nada.")
            else:
                pasos.append("`q%d`: ya leyó `%s`." % (i, palabra[:i]))
        pasos.append("`q%d`: leyó `%s` completa → **acepta** y devuelve `%s`." % (n, palabra, token))
        lista = "\n\n- " + "\n- ".join(pasos)
    else:
        # Palabras largas: la misma idea en una sola línea
        partes = []
        for i in range(1, n):
            partes.append("`q%d` = `%s`" % (i, palabra[:i]))
        lista = (" `q0` = nada leído · " + " · ".join(partes) +
                 " · `q%d` = `%s` completa → **acepta** y devuelve `%s`." % (n, palabra, token))
    texto = ("Lee la %s **carácter por carácter**. Cada estado recuerda **cuánto lleva leído bien**:"
             % (tipo,) + lista +
             "\n\nSi en cualquier estado llega un carácter distinto del esperado, la cadena ya no puede ser `%s` "
             "y se va al sumidero `qE` (en el diagrama original no se dibuja; en el negado sí)." % palabra)
    return texto


for (palabra, desc) in RESERVADAS:
    trans, final = automata_de_palabra(palabra)
    token = "PR_" + palabra.upper()
    agregar(
        grupo="Palabras reservadas",
        id="pr-" + palabra,
        titulo="%s" % palabra,
        token=token,
        er=palabra,
        regex=re.escape(palabra),
        descripcion=desc,
        trans=trans,
        finales=[final],
        errores={},
        notas_estado={},
        explicacion=explicar_palabra(palabra, token, "palabra"),
        negado=("Acepta **todo lo que no es `%s`**: la cadena vacía (`q0`), las palabras a medias (`%s`…) "
                "y cualquier cadena que se desvía (`qE`). Solo **rechaza** `%s`.\n\n"
                "**No produce error léxico:** lo que no es `%s` puede ser otra palabra reservada o un `ID`."
                % (palabra, "`, `".join(palabra[:i] for i in range(1, len(palabra))) or palabra[:1],
                   palabra, palabra)),
        ejemplos=[palabra, palabra[:-1], palabra.capitalize(), palabra + "X", palabra[0] + "x"],
        alfabeto_prueba=sorted(set(palabra)) + ["x", "A", "1", "_"],
    )

# ---- 2.2 Identificador ----
agregar(
    grupo="Identificador",
    id="id", titulo="ID", token="ID",
    er="L (L | D)*",
    regex=r"[A-Za-z_][A-Za-z0-9_]*",
    descripcion="Nombre definido por el usuario (domo, sensor, actuador).",
    trans=[(0, 1, "L"), (1, 1, "L, D")],
    finales=[1], errores={}, notas_estado={},
    explicacion=("- `q0`: espera el **primer** carácter; tiene que ser letra o `_` (`L`).\n"
                 "- `q1`: ya hay un nombre válido → **acepta**. Se queda en `q1` con más letras, dígitos o `_`.\n\n"
                 "Un dígito al inicio manda a `qE`: por eso `1abc` no es `ID`.\n\n"
                 "**En el lexer:** si el lexema aceptado está en la tabla de reservadas, se devuelve `PR_*` en vez de `ID`."),
    negado=("Acepta la cadena vacía (`q0`) y todo lo que cae en `qE`: lo que empieza con dígito o símbolo, "
            "o lo que tiene un símbolo en medio (`temp-1`). Rechaza todo nombre válido.\n\n"
            "**No produce error por sí solo:** `1abc` lo toma el autómata de `LIT_ENTERO` y `-` el de `OP_ARIT`."),
    ejemplos=["Tropical01", "_tmp", "x", "1abc", "temp-1", ""],
    alfabeto_prueba=list("aZ_19-x"),
)

# ---- 2.3 Literales ----
agregar(
    grupo="Literales", id="lit-entero", titulo="LIT_ENTERO", token="LIT_ENTERO",
    er="D+", regex=r"[0-9]+",
    descripcion="Número entero sin signo.",
    trans=[(0, 1, "D"), (1, 1, "D")], finales=[1], errores={}, notas_estado={},
    explicacion=("- `q0`: espera un dígito.\n"
                 "- `q1`: ya leyó al menos un dígito → **acepta**. Sigue en `q1` con más dígitos.\n\n"
                 "No hay signo: `-5` son dos tokens (`OP_ARIT -` y `LIT_ENTERO 5`)."),
    negado=("Acepta la cadena vacía y todo lo que tiene algo que no es dígito. No produce error: "
            "`25.`, `30C`, `10min` los resuelven los autómatas de real y de unidades."),
    ejemplos=["25", "400", "0", "2a", "-5", ""],
    alfabeto_prueba=list("019a.-C"),
)
agregar(
    grupo="Literales", id="lit-real", titulo="LIT_REAL", token="LIT_REAL",
    er="D+ \\. D+", regex=r"[0-9]+\.[0-9]+",
    descripcion="Número con parte decimal.",
    trans=[(0, 1, "D"), (1, 1, "D"), (1, 2, "."), (2, 3, "D"), (3, 3, "D")],
    finales=[3], errores={2: "LEX-005"}, notas_estado={1: "es LIT_ENTERO"},
    explicacion=("- `q0`: espera un dígito.\n"
                 "- `q1`: parte entera (`25`). **No acepta** aquí: falta el punto.\n"
                 "- `q2`: ya leyó el punto (`25.`). **No acepta**: falta al menos un decimal.\n"
                 "- `q3`: hay al menos un decimal (`25.5`) → **acepta**. Sigue con más dígitos."),
    negado=("Acepta `q0`, `q1`, `q2` y `qE`.\n\n"
            "- **`q2` es error `LEX-005` (literal real incompleto):** un punto sin decimales, como `25.`.\n"
            "- `q1` no es error: `25` ya lo acepta el autómata de `LIT_ENTERO`."),
    ejemplos=["25.5", "0.75", "25", "25.", ".5", "1.2.3"],
    alfabeto_prueba=list("019.aC"),
)
agregar(
    grupo="Literales", id="lit-temp", titulo="LIT_TEMP", token="LIT_TEMP",
    er="D+ (\\. D+)? C", regex=r"[0-9]+(\.[0-9]+)?C",
    descripcion="Temperatura en grados Celsius.",
    trans=[(0, 1, "D"), (1, 1, "D"), (1, 2, "."), (2, 3, "D"), (3, 3, "D"),
           (1, 4, "C"), (3, 4, "C")],
    finales=[4], errores={2: "LEX-005"}, notas_estado={1: "es LIT_ENTERO", 3: "es LIT_REAL"},
    explicacion=("- `q0`: espera un dígito.\n"
                 "- `q1`: parte entera (`30`). Puede venir `C` o un punto.\n"
                 "- `q2`: leyó el punto (`25.`). Necesita un decimal.\n"
                 "- `q3`: parte decimal (`25.5`). Puede venir `C`.\n"
                 "- `q4`: leyó la unidad `C` → **acepta** (`30C`, `25.5C`).\n\n"
                 "Hay **dos caminos** a `q4`: sin decimales (`q1 → q4`) y con decimales (`q3 → q4`). Eso es el `?` de la ER."),
    negado=("Acepta `q0`, `q1`, `q2`, `q3` y `qE`.\n\n"
            "- **`q2` es error `LEX-005`:** `25.C` (punto sin decimales).\n"
            "- `q1` (`30`) y `q3` (`25.5`) no son error: los aceptan `LIT_ENTERO` y `LIT_REAL`.\n"
            "- `30c` va a `qE` y no es error: el lexer da `30` + `ID c`."),
    ejemplos=["30C", "25.5C", "30", "30c", "25.C", "C30"],
    alfabeto_prueba=list("019.Cc%"),
)
agregar(
    grupo="Literales", id="lit-humedad", titulo="LIT_HUMEDAD", token="LIT_HUMEDAD",
    er="D+ (\\. D+)? %", regex=r"[0-9]+(\.[0-9]+)?%",
    descripcion="Porcentaje de humedad.",
    trans=[(0, 1, "D"), (1, 1, "D"), (1, 2, "."), (2, 3, "D"), (3, 3, "D"),
           (1, 4, "%"), (3, 4, "%")],
    finales=[4], errores={2: "LEX-005"}, notas_estado={1: "es LIT_ENTERO", 3: "es LIT_REAL"},
    explicacion=("Igual que `LIT_TEMP`, pero la unidad es `%`:\n\n"
                 "- `q1`: parte entera (`40`).\n"
                 "- `q2`: punto (`80.`).\n"
                 "- `q3`: decimales (`80.5`).\n"
                 "- `q4`: leyó `%` → **acepta** (`40%`, `80.5%`)."),
    negado=("Acepta `q0`, `q1`, `q2`, `q3` y `qE`.\n\n"
            "- **`q2` es error `LEX-005`:** `80.%`.\n"
            "- `40 %` con espacio: el autómata se detiene en `q1` (`40` es `LIT_ENTERO`) y el `%` suelto es `LEX-001`."),
    ejemplos=["40%", "80.5%", "40", "80.%", "%40"],
    alfabeto_prueba=list("019.%C"),
)
agregar(
    grupo="Literales", id="lit-tiempo", titulo="LIT_TIEMPO", token="LIT_TIEMPO",
    er="D+ (ms | s | min | h)", regex=r"[0-9]+(ms|s|min|h)",
    descripcion="Duración: milisegundos, segundos, minutos u horas.",
    trans=[(0, 1, "D"), (1, 1, "D"), (1, 2, "s|h"), (1, 3, "m"), (3, 2, "s"),
           (3, 4, "i"), (4, 2, "n")],
    finales=[2], errores={}, notas_estado={1: "es LIT_ENTERO", 3: "retrocede", 4: "retrocede"},
    explicacion=("- `q0`: espera un dígito.\n"
                 "- `q1`: número (`10`). Ahora necesita la unidad.\n"
                 "- `q3`: leyó `m`. Puede ser `ms` o `min`: todavía no se sabe.\n"
                 "- `q4`: leyó `mi`. Solo falta la `n`.\n"
                 "- `q2`: unidad completa → **acepta** (`5s`, `2h`, `500ms`, `10min`).\n\n"
                 "`ms` y `min` **comparten la `m`**; por eso hay un solo estado `q3` para los dos."),
    negado=("Acepta `q0`, `q1`, `q3`, `q4` y `qE`.\n\n"
            "**No produce error:** en `q3` (`10m`) y `q4` (`10mi`) el lexer **retrocede** al número: "
            "`10m` → `LIT_ENTERO 10` + `ID m` (diapositiva 12). `1.5h` → `LIT_REAL 1.5` + `ID h`."),
    ejemplos=["10min", "500ms", "5s", "2h", "10m", "10mi", "1.5h"],
    alfabeto_prueba=list("01smhin.x"),
)
agregar(
    grupo="Literales", id="lit-luz", titulo="LIT_LUZ", token="LIT_LUZ",
    er="D+ (\\. D+)? lx", regex=r"[0-9]+(\.[0-9]+)?lx",
    descripcion="Intensidad luminosa en lux (sensor light).",
    trans=[(0, 1, "D"), (1, 1, "D"), (1, 2, "."), (2, 3, "D"), (3, 3, "D"),
           (1, 4, "l"), (3, 4, "l"), (4, 5, "x")],
    finales=[5], errores={2: "LEX-005"}, notas_estado={1: "es LIT_ENTERO", 3: "es LIT_REAL", 4: "retrocede"},
    explicacion=("Igual que `LIT_TEMP`, pero la unidad tiene **dos letras**:\n\n"
                 "- `q1`: parte entera (`500`).\n"
                 "- `q2`: punto (`500.`).\n"
                 "- `q3`: decimales (`500.5`).\n"
                 "- `q4`: leyó la `l`. Falta la `x`.\n"
                 "- `q5`: leyó `lx` → **acepta** (`500lx`, `250.5lx`)."),
    negado=("Acepta `q0`, `q1`, `q2`, `q3`, `q4` y `qE`.\n\n"
            "- **`q2` es error `LEX-005`:** `500.lx`.\n"
            "- `q4` (`500l`) **no es error**: el lexer retrocede a `500` y la `l` es un `ID`."),
    ejemplos=["500lx", "250.5lx", "500", "500l", "500.lx", "500LX"],
    alfabeto_prueba=list("05.lxL"),
)
agregar(
    grupo="Literales", id="lit-co2", titulo="LIT_CO2", token="LIT_CO2",
    er="D+ ppm", regex=r"[0-9]+ppm",
    descripcion="Concentración de CO2 en partes por millón (sensor co2). Solo enteros.",
    trans=[(0, 1, "D"), (1, 1, "D"), (1, 2, "p"), (2, 3, "p"), (3, 4, "m")],
    finales=[4], errores={}, notas_estado={1: "es LIT_ENTERO", 2: "retrocede", 3: "retrocede"},
    explicacion=("- `q0`: espera un dígito.\n"
                 "- `q1`: número (`800`).\n"
                 "- `q2`: leyó `p`.\n"
                 "- `q3`: leyó `pp`.\n"
                 "- `q4`: leyó `ppm` → **acepta** (`800ppm`).\n\n"
                 "Solo enteros: las concentraciones de CO₂ no se expresan con decimales."),
    negado=("Acepta `q0`, `q1`, `q2`, `q3` y `qE`.\n\n"
            "**No produce error:** en `q2` (`800p`) y `q3` (`800pp`) el lexer **retrocede** a `800` y lo demás es un `ID`. "
            "`800.5ppm` → `LIT_REAL 800.5` + `ID ppm`."),
    ejemplos=["800ppm", "400ppm", "800p", "800pp", "800.5ppm", "800PPM"],
    alfabeto_prueba=list("08pm.P"),
)
agregar(
    grupo="Literales", id="lit-ubicacion", titulo="LIT_UBICACION", token="LIT_UBICACION",
    er="@ M+ D+", regex=r"@[A-Z]+[0-9]+",
    descripcion="Posición física del dispositivo (columna en letras + fila en número).",
    trans=[(0, 1, "@"), (1, 2, "M"), (2, 2, "M"), (2, 3, "D"), (3, 3, "D")],
    finales=[3], errores={1: "LEX-004", 2: "LEX-004"}, notas_estado={},
    explicacion=("- `q0`: espera `@`.\n"
                 "- `q1`: leyó `@`. Necesita al menos una **mayúscula**.\n"
                 "- `q2`: leyó letras (`@A`, `@AA`). Necesita al menos un **dígito**.\n"
                 "- `q3`: leyó dígitos → **acepta** (`@A1`, `@AA10`). Sigue con más dígitos."),
    negado=("Acepta `q0`, `q1`, `q2` y `qE`.\n\n"
            "- **`q1` y `q2` son error `LEX-004` (ubicación mal formada):** `@`, `@A`, `@1`, `@a1`.\n"
            "- A diferencia de los números, aquí **no hay otro token** que acepte `@` o `@A`, así que el lexer no puede retroceder."),
    ejemplos=["@A1", "@AA10", "@", "@A", "@1", "@a1"],
    alfabeto_prueba=list("@AZa19"),
)
agregar(
    grupo="Literales", id="lit-texto", titulo="LIT_TEXTO", token="LIT_TEXTO",
    er='" ( [^"\\\\\\n] | \\\\ ["\\\\nt] )* "', regex=r'"([^"\\\n]|\\["\\nt])*"',
    descripcion="Cadena de texto entre comillas (para alert y log). Escapes válidos: \\\" \\\\ \\n \\t.",
    trans=[(0, 1, '"'), (1, 1, "otro"), (1, 2, "\\"), (2, 1, '"|\\|n|t'), (1, 3, '"')],
    finales=[3], errores={2: "LEX-006"}, errores_fin={1: "LEX-002", 2: "LEX-002"}, cuando_fin="\\n o fin",
    notas_estado={}, sumideros_separados=True,
    explicacion=("- `q0`: espera la comilla de apertura `\"`.\n"
                 "- `q1`: **dentro** del texto. Se queda en `q1` con cualquier carácter menos `\"`, `\\` y salto de línea.\n"
                 "- `q2`: leyó `\\` (inicio de una **secuencia de escape**). Solo valen `\\\"` (comilla), `\\\\` (diagonal), "
                 "`\\n` (salto de línea) y `\\t` (tabulador); con cualquiera de ellos regresa a `q1`. "
                 "Así `\\\"` **no cierra** el texto.\n"
                 "- `q3`: leyó la comilla de cierre → **acepta**."),
    negado=("Acepta `q0`, `q1`, `q2` y `qE`.\n\n"
            "- **`q1` es error `LEX-002` (cadena sin cierre)** si llega el salto de línea o el fin del archivo: `\"Alerta`.\n"
            "- **`q2` es error `LEX-006` (escape inválido)** si después de `\\` viene otro carácter: `\"a\\x\"`. "
            "Si lo que llega es el fin de línea, es `LEX-002`."),
    ejemplos=['"Alerta"', '"dijo \\"hola\\""', '"linea\\n"', '"Alerta', '"a\\x"'],
    alfabeto_prueba=list('"\\antx \n'),
)

# ---- 2.4 Operadores: uno por lexema ----
OPERADORES = [
    ("<", "OP_REL", "Menor que.", "Si después viene `=`, el lexer prefiere `<=` (coincidencia más larga)."),
    (">", "OP_REL", "Mayor que.", "Si después viene `=`, el lexer prefiere `>=`."),
    ("<=", "OP_REL", "Menor o igual.", ""),
    (">=", "OP_REL", "Mayor o igual.", ""),
    ("==", "OP_REL", "Igual a.", ""),
    ("!=", "OP_REL", "Distinto de.", ""),
    ("=", "OP_ASIG", "Asignación.", "Si después viene otro `=`, el lexer prefiere `==`."),
    ("->", "OP_DIR", "Asocia una duración: `activate x -> 5min`.", ""),
    ("+", "OP_ARIT", "Suma.", ""),
    ("-", "OP_ARIT", "Resta (y signo negativo).",
     "Si después viene `>`, el lexer prefiere `->`. En `-5C` el léxico entrega `-` y `5C` por separado; "
     "el **sintáctico** decide si es signo (`temp < -5C`) o resta (`temp - 5C`)."),
    ("*", "OP_ARIT", "Multiplicación.", ""),
    ("/", "OP_ARIT", "División.", "Si después viene otra `/` es comentario de línea; si viene `*`, comentario de bloque."),
]
for (lex, token, desc, nota) in OPERADORES:
    trans, final = automata_de_palabra(lex)
    errores = {}
    negado = ("Acepta todo lo que **no** es `%s`. Solo rechaza `%s`. **No produce error.**" % (lex, lex))
    if lex == "!=":
        errores = {1: "LEX-003"}
        negado = ("Acepta `q0`, `q1` y `qE`. **`q1` es error `LEX-003` (operador incompleto):** "
                  "`!` sin `=`. En BDL ningún token es solo `!`, así que no se puede retroceder.")
    elif len(lex) == 2:
        negado = ("Acepta `q0`, `q1` y `qE`. `q1` (`%s` solo) **no es error**: lo acepta el autómata de `%s`."
                  % (lex[0], lex[0]))
    explic = explicar_palabra(lex, token, "secuencia")
    if nota:
        explic += "\n\n**En el lexer:** " + nota
    agregar(
        grupo="Operadores", id="op-" + "".join("%02x" % ord(ch) for ch in lex),
        titulo=lex, token=token, er=re.escape(lex).replace("\\-", "-").replace("\\=", "=").replace("\\<", "<").replace("\\>", ">").replace("\\!", "!"),
        regex=re.escape(lex), descripcion=desc,
        trans=trans, finales=[final], errores=errores, notas_estado={},
        explicacion=explic, negado=negado,
        ejemplos=[lex, lex + lex[-1], " " + lex] + ([lex[0]] if len(lex) == 2 else []),
        alfabeto_prueba=sorted(set(lex)) + ["x", " "],
    )

# ---- 2.5 Delimitadores ----
DELIMITADORES = [("{", "LLAVE_A", "Abre un bloque."), ("}", "LLAVE_C", "Cierra un bloque."),
                 ("(", "PAREN_A", "Abre una condición."), (")", "PAREN_C", "Cierra una condición."),
                 (";", "PUNTO_COMA", "Termina una instrucción."), (",", "COMA", "Separa elementos.")]
for (lex, token, desc) in DELIMITADORES:
    agregar(
        grupo="Delimitadores", id="del-%02x" % ord(lex), titulo=lex, token=token,
        er=re.escape(lex), regex=re.escape(lex), descripcion=desc,
        trans=[(0, 1, lex)], finales=[1], errores={}, notas_estado={},
        explicacion="- `q0`: espera `%s`.\n- `q1`: lo leyó → **acepta** y devuelve `%s`.\n\nUn solo carácter: nunca se queda a medias." % (lex, token),
        negado="Acepta la cadena vacía y todo lo que no es exactamente `%s`. **No produce error.**" % lex,
        ejemplos=[lex, lex + lex, "x"],
        alfabeto_prueba=[lex, "x", " "],
    )

# ---- 2.6 Comentario y espacios (se descartan) ----
agregar(
    grupo="Se descartan", id="comentario", titulo="COMENTARIO", token="(se descarta)",
    er="// [^\\n]*", regex=r"//[^\n]*",
    descripcion="Comentario de una línea: el lexer lo lee y lo ignora.",
    trans=[(0, 1, "/"), (1, 2, "/"), (2, 2, "otro")],
    finales=[2], errores={}, notas_estado={1: "es OP_ARIT /"},
    explicacion=("- `q0`: espera `/`.\n"
                 "- `q1`: leyó una `/`. Necesita la segunda.\n"
                 "- `q2`: leyó `//` → **acepta**. Se queda en `q2` con todo hasta el salto de línea (que **no** forma parte del comentario)."),
    negado=("Acepta `q0`, `q1` y `qE`. `q1` (`/` sola) **no es error**: es `OP_ARIT /`. "
            "`#` no es comentario en BDL: en el autómata principal es `LEX-001`."),
    ejemplos=["// nota", "//", "/ nota", "# nota", "// a\nb"],
    alfabeto_prueba=list("/a #\n"),
)
agregar(
    grupo="Se descartan", id="comentario-bloque", titulo="COMENTARIO_BLOQUE", token="(se descarta)",
    er="/\\* ( [^*] | \\*+ [^*/] )* \\*+ /", regex=r"/\*([^*]|\*+[^*/])*\*+/",
    descripcion="Comentario de bloque: puede ocupar varias líneas. No se anida.",
    trans=[(0, 1, "/"), (1, 2, "*"), (2, 2, "≠ *"), (2, 3, "*"), (3, 3, "*"),
           (3, 2, "≠ * /"), (3, 4, "/")],
    finales=[4], errores={}, errores_fin={2: "LEX-007", 3: "LEX-007"}, cuando_fin="fin de archivo",
    sin_sumidero=[2, 3],
    notas_estado={1: "es OP_ARIT /"},
    explicacion=("- `q0`: espera `/`.\n"
                 "- `q1`: leyó `/`. Necesita `*`.\n"
                 "- `q2`: **dentro** del comentario. Se queda aquí con cualquier carácter que no sea `*`, "
                 "**incluido el salto de línea** (por eso puede ocupar varias líneas).\n"
                 "- `q3`: leyó `*`. Si viene `/` termina; si viene otro `*` sigue en `q3` (`**/`); "
                 "con cualquier otro carácter regresa a `q2`.\n"
                 "- `q4`: leyó `*/` → **acepta** y el lexer lo descarta.\n\n"
                 "**No se anida:** en `/* a /* b */ c */` el comentario termina en el primer `*/`."),
    negado=("Acepta `q0`, `q1`, `q2`, `q3` y `qE`.\n\n"
            "- **`q2` y `q3` son error `LEX-007` (comentario sin cierre)** si se acaba el archivo antes del `*/`.\n"
            "- `q1` (`/` sola) no es error: es `OP_ARIT /`."),
    ejemplos=["/* nota */", "/* a\nb */","/* a ** b */", "/* sin cierre", "/* casi *"],
    alfabeto_prueba=list("/*a \n"),
)
agregar(
    grupo="Se descartan", id="espacio", titulo="ESPACIO", token="(se descarta)",
    er="[ \\t\\r\\n]+", regex=r"[ \t\r\n]+",
    descripcion="Espacios, tabuladores y saltos de línea entre tokens.",
    trans=[(0, 1, "esp"), (1, 1, "esp")],
    finales=[1], errores={}, notas_estado={},
    explicacion=("- `q0`: espera un espacio, tabulador o salto de línea.\n"
                 "- `q1`: **acepta** y se queda con más espacios. El lexer los descarta; cada `\\n` suma una línea."),
    negado="Acepta la cadena vacía y todo lo que tenga algo que no sea espacio. **No produce error.**",
    ejemplos=["   ", "\t\n", "a", " a"],
    alfabeto_prueba=[" ", "\t", "\n", "a"],
)


# ============================================================
# 3. Simulación (para recorridos y para verificar contra la ER)
# ============================================================
def salidas_de(a, estado):
    return [(b, et) for (x, b, et) in a["trans"] if x == estado]


def paso(a, estado, c):
    if estado == "E":
        return "E"
    salidas = salidas_de(a, estado)
    etiquetas = [et for (_, et) in salidas]
    destinos = []
    for (b, et) in salidas:
        if coincide(et, c, etiquetas):
            destinos.append(b)
    if len(destinos) > 1:
        raise Exception("No determinista en %s, estado q%s, carácter %r" % (a["id"], estado, c))
    if not destinos:
        return "E"
    return destinos[0]


def recorrer(a, cadena):
    estado = 0
    camino = [estado]
    for c in cadena:
        estado = paso(a, estado, c)
        camino.append(estado)
    return camino


def acepta(a, cadena):
    return recorrer(a, cadena)[-1] in a["finales"]


def nombre_estado(e):
    return "qE" if e == "E" else "q%d" % e


# ------------------------------------------------------------
# Errores léxicos de cada estado
#   errores     = error si el autómata se TRABA en ese estado (llega un carácter sin flecha)
#   errores_fin = error si en ese estado se ACABA la entrada (fin de línea o de archivo)
# ------------------------------------------------------------
def es_estado_de_error(a, e):
    return e in a["errores"] or e in a.get("errores_fin", {})


def etiqueta_error(a, e):
    """Texto corto del error de un estado, por ejemplo 'LEX-006 · LEX-002 (\\n o fin)'."""
    partes = []
    if e in a["errores"]:
        partes.append(a["errores"][e])
    fin = a.get("errores_fin", {})
    if e in fin:
        if fin[e] in partes:
            return " · ".join(partes)
        partes.append("%s (%s)" % (fin[e], a.get("cuando_fin", "fin")))
    return " · ".join(partes)


def error_de_cadena(a, cadena):
    """Simula el autómata y dice qué error léxico produce la cadena ('' si ninguno)."""
    estado = 0
    for c in cadena:
        siguiente = paso(a, estado, c)
        if siguiente == "E":
            # se trabó en 'estado' con el carácter c
            if c == "\n" and estado in a.get("errores_fin", {}):
                return a["errores_fin"][estado]
            return a["errores"].get(estado, "")
        estado = siguiente
    # se acabó la entrada en 'estado'
    if estado in a["finales"]:
        return ""
    if estado in a.get("errores_fin", {}):
        return a["errores_fin"][estado]
    return a["errores"].get(estado, "")


def texto_caracter(c):
    especiales = {"\n": "\\n", "\t": "\\t", " ": "␣", "`": "\\`"}
    return especiales.get(c, c)


def recorrido_md(a, cadena):
    camino = recorrer(a, cadena)
    partes = ["q0"]
    for i in range(len(cadena)):
        partes.append("–%s→ %s" % (texto_caracter(cadena[i]), nombre_estado(camino[i + 1])))
    if len(partes) > 9:
        partes = partes[:4] + ["…"] + partes[-3:]
    return " ".join(partes)


def verificar():
    random.seed(7)
    total = 0
    for a in AUTOMATAS:
        patron = re.compile(a["regex"])
        pruebas = set(a["ejemplos"])
        for _ in range(4000):
            largo = random.randint(0, 9)
            pruebas.add("".join(random.choice(a["alfabeto_prueba"]) for _ in range(largo)))
        for p in pruebas:
            esperado = patron.fullmatch(p) is not None
            if acepta(a, p) != esperado:
                raise Exception("%s: el autómata y la ER no coinciden con %r" % (a["id"], p))
            total += 1
    print("verificación OK: %d autómatas, %d cadenas comparadas contra su ER" % (len(AUTOMATAS), total))
    return total


# ============================================================
# 4. Diagramas (Graphviz)
# ============================================================
ESTILO = (
    '  rankdir=LR; nodesep=0.3; ranksep=0.42;\n'
    '  node [shape=circle, fontname="Arial", fontsize=12, width=0.5, fixedsize=true];\n'
    '  edge [fontname="Arial", fontsize=13, fontcolor="#1d4ed8", arrowsize=0.7];\n'
    '  inicio [shape=point, width=0.08];\n'
    '  inicio -> q0;\n'
)
ROJO = "#b42318"
NARANJA = "#c47a1a"


def estados_de(a):
    estados = set([0])
    for (x, b, _) in a["trans"]:
        estados.add(x)
        estados.add(b)
    return sorted(estados)


def dot_original(a):
    lineas = ['digraph A {\n', ESTILO]
    for e in estados_de(a):
        if e in a["finales"]:
            lineas.append('  q%d [shape=doublecircle, style=filled, fillcolor="#d9f2e3"];\n' % e)
        elif e == 0:
            lineas.append('  q0 [style=filled, fillcolor="#dde8f7"];\n')
        else:
            lineas.append('  q%d;\n' % e)
    for (x, b, et) in a["trans"]:
        lineas.append('  q%d -> q%d [label="%s"];\n' % (x, b, mostrar(et)))
    lineas.append('}\n')
    return "".join(lineas)


def etiqueta_al_sumidero(a, e):
    salidas = salidas_de(a, e)
    if a["id"] == "lit-texto" and e == 1:
        return "\\\\n o fin"
    if not salidas:
        return "cualquiera"
    if any(et == "otro" for (_, et) in salidas):
        return "\\\\n"  # "otro" ya cubre todo menos el salto de línea
    if len(salidas) == 1 and salidas[0][1] not in ("otro",):
        return "≠ " + mostrar(salidas[0][1])
    return "otro"


def dot_negado(a):
    estados = estados_de(a)
    lineas = ['digraph A {\n', ESTILO]
    for e in estados:
        if e in a["finales"]:
            lineas.append('  q%d [style=filled, fillcolor="#fde2e2", color="%s"];\n' % (e, ROJO))
        elif es_estado_de_error(a, e):
            lineas.append('  q%d [shape=doublecircle, style=filled, fillcolor="#fde7c8", color="%s"];\n'
                          % (e, NARANJA))
            lineas.append('  n%d [shape=plaintext, fixedsize=false, fontsize=11, fontcolor="%s", label="%s"];\n'
                          % (e, NARANJA, etiqueta_error(a, e).replace("\\", "\\\\")))
            lineas.append('  q%d -> n%d [style=dotted, arrowhead=none, color="%s"];\n' % (e, e, NARANJA))
        elif e == 0:
            lineas.append('  q0 [shape=doublecircle, style=filled, fillcolor="#dde8f7"];\n')
        else:
            lineas.append('  q%d [shape=doublecircle];\n' % e)
    for (x, b, et) in a["trans"]:
        lineas.append('  q%d -> q%d [label="%s"];\n' % (x, b, mostrar(et)))
    if a.get("sumideros_separados"):
        # qE repetido junto a cada estado (es el MISMO estado) para que no se crucen las flechas
        for e in estados:
            lineas.append('  s%d [shape=doublecircle, style="dashed,filled", fillcolor="#f1f1f1", '
                          'color="#9aa5b1", fontsize=10, width=0.42, label="qE"];\n' % e)
            lineas.append('  q%d -> s%d [style=dashed, color="#9aa5b1", fontcolor="#7b8794", fontsize=10, '
                          'label="%s"];\n' % (e, e, etiqueta_al_sumidero(a, e)))
    else:
        lineas.append('  qE [shape=doublecircle, style=filled, fillcolor="#eeeeee", fontsize=11];\n')
        lineas.append('  qE -> qE [label="cualquiera", fontsize=10, fontcolor="#5b6b7a"];\n')
        # qE en la misma columna que el estado del medio, para que las flechas no se crucen tanto
        medio = estados[len(estados) // 2]
        lineas.append('  {rank=same; qE; q%d;}\n' % medio)
        for e in estados:
            if e in a.get("sin_sumidero", []):
                continue  # este estado tiene flecha para TODOS los caracteres
            lineas.append('  q%d -> qE [style=dashed, color="#9aa5b1", fontcolor="#7b8794", fontsize=10, '
                          'label="%s", constraint=false];\n' % (e, etiqueta_al_sumidero(a, e)))
    lineas.append('}\n')
    return "".join(lineas)


def generar_svg(nombre, dot):
    salida = os.path.join(SALIDA_IMG, nombre + ".svg")
    subprocess.run(["dot", "-Tsvg", "-o", salida], input=dot.encode("utf-8"), check=True,
                   stderr=subprocess.DEVNULL)


# ============================================================
# 5. Tabla de transiciones y documento Markdown
# ============================================================
def columnas(a):
    cols = []
    for (_, _, et) in a["trans"]:
        if et not in cols:
            cols.append(et)
    return cols


def tabla_md(a):
    cols = columnas(a)
    cab = "| Estado | " + " | ".join(mostrar_md(c) for c in cols) + " | resto | Acepta | Negado |"
    sep = "|---" * (len(cols) + 4) + "|"
    filas = [cab, sep]
    for e in estados_de(a) + ["E"]:
        celdas = []
        for c in cols:
            destino = ""
            if e != "E":
                for (x, b, et) in a["trans"]:
                    if x == e and et == c:
                        destino = "q%d" % b
            celdas.append(destino)
        resto = "—" if e in a.get("sin_sumidero", []) else "qE"
        es_final = e in a["finales"]
        acepta_txt = "**Sí** (`%s`)" % a["token"] if es_final else "No"
        if es_final:
            negado_txt = "No"
        elif e != "E" and es_estado_de_error(a, e):
            negado_txt = "Sí → **%s**" % etiqueta_error(a, e)
        else:
            negado_txt = "Sí"
        nombre = "→ q0" if e == 0 else nombre_estado(e)
        filas.append("| %s | %s | %s | %s | %s |" % (nombre, " | ".join(celdas), resto, acepta_txt, negado_txt))
    return "\n".join(filas)


def ejemplos_md(a):
    filas = ["| Entrada | Recorrido | Original | Negado |", "|---|---|---|---|"]
    for ej in a["ejemplos"]:
        ok = acepta(a, ej)
        neg = "rechaza" if ok else "acepta"
        error = error_de_cadena(a, ej)
        if not ok and error:
            neg = "acepta → **%s**" % error
        vista = "".join(texto_caracter(c) for c in ej) if ej else "ε (vacía)"
        filas.append("| `%s` | %s | %s | %s |" % (vista, recorrido_md(a, ej),
                                                 "✅ acepta" if ok else "❌ rechaza", neg))
    return "\n".join(filas)


def finales_negado(a):
    return [nombre_estado(e) for e in estados_de(a) + ["E"] if e not in a["finales"]]


def escribir_doc():
    grupos = []
    for a in AUTOMATAS:
        if a["grupo"] not in grupos:
            grupos.append(a["grupo"])
    out = []
    out.append("# 11 · Un autómata por cada lexema\n")
    out.append("> Generado con `python docs/img/generar_afd_por_lexema.py` (no editar a mano). "
               "PDF: [automatas-por-lexema.pdf](automatas-por-lexema.pdf).\n")
    out.append("Aquí cada palabra reservada, cada literal, cada operador y cada delimitador tiene **su propio autómata** "
               "con **su negado** (complemento). Cada uno usa sus propios estados `q0, q1, …` y un **sumidero** `qE`.\n")
    out.append("## Cómo leer cada ficha\n")
    out.append("- **Diagrama original:** círculo azul = inicio (`q0`), círculo doble verde = acepta. Las transiciones que faltan van a `qE` (no se dibuja).\n"
               "- **Diagrama negado:** el mismo autómata **completado** con `qE` y con los finales **intercambiados** (`F' = Q − F`). "
               "Rojo = antes aceptaba y ahora rechaza. Naranja = estado de **error léxico**. Círculo doble = ahora acepta.\n"
               "- **Tabla:** `resto` = cualquier carácter sin columna propia (va a `qE`). La columna *Negado* dice si ese estado acepta en el complemento.\n"
               "- **Ejemplos:** el recorrido se calculó simulando el autómata. `␣` = espacio.\n"
               "- **Etiquetas:** `D` = dígito · `M` = mayúscula · `L` = letra o `_` · `otro` = cualquier carácter sin flecha propia, menos salto de línea.\n")
    out.append("**Verificación:** el script compara cada autómata contra su ER con miles de cadenas al azar; todos coinciden.\n")
    out.append("### Índice\n")
    for g in grupos:
        enlaces = []
        for a in AUTOMATAS:
            if a["grupo"] == g:
                enlaces.append("[`%s`](#%s)" % (a["titulo"], a["id"]))
        out.append("- **%s:** %s" % (g, " · ".join(enlaces)))
    out.append("\n### De dónde salen los errores léxicos\n")
    out.append("| Error | Autómata | Estado del negado |\n|---|---|---|")
    for a in AUTOMATAS:
        for e in estados_de(a):
            if es_estado_de_error(a, e):
                out.append("| `%s` | `%s` | `q%d` |" % (etiqueta_error(a, e), a["titulo"], e))
    out.append("| `LEX-001` | ninguno | el primer carácter no lo acepta el `q0` de **ningún** autómata (`#`, `$`) |\n")
    for g in grupos:
        out.append("\n---\n\n## %s\n" % g)
        for a in AUTOMATAS:
            if a["grupo"] != g:
                continue
            out.append('<a id="%s"></a>\n' % a["id"])
            out.append("### `%s` → %s\n" % (a["titulo"], "`%s`" % a["token"]))
            out.append("%s\n" % a["descripcion"])
            out.append("**ER:** `%s` · **Estados:** %s + `qE` · **F** = {%s} · **F'** (negado) = {%s}\n"
                       % (a["er"], ", ".join(nombre_estado(e) for e in estados_de(a)),
                          ", ".join(nombre_estado(e) for e in a["finales"]), ", ".join(finales_negado(a))))
            out.append("| Original | Negado |\n|---|---|\n| ![%s](img/lexema/%s.svg) | ![¬%s](img/lexema/%s-neg.svg) |\n"
                       % (a["titulo"], a["id"], a["titulo"], a["id"]))
            out.append("**Cómo funciona:**\n\n%s\n" % a["explicacion"])
            out.append("**Negado:** %s\n" % a["negado"])
            out.append(tabla_md(a) + "\n")
            out.append(ejemplos_md(a) + "\n")
    with open(DOC, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("documento:", os.path.normpath(DOC))


def generar_todo():
    os.makedirs(SALIDA_IMG, exist_ok=True)
    verificar()
    for a in AUTOMATAS:
        generar_svg(a["id"], dot_original(a))
        generar_svg(a["id"] + "-neg", dot_negado(a))
    print("diagramas:", 2 * len(AUTOMATAS), "en", SALIDA_IMG)
    escribir_doc()


if __name__ == "__main__":
    generar_todo()
