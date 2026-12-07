# Genera los diagramas de los AFD de los demás tokens de BDL
# (números y unidades, ubicación, texto, operadores, delimitadores, espacios)
# y el AFD principal combinado.
#
# Uso (desde la carpeta BioDome):   python docs/img/generar_afd_tokens.py
# Necesita Graphviz instalado (comando "dot").
#
# Numeración global (sigue después de las palabras reservadas):
#   q0 inicial · q1 ID · q2…q117 reservadas · q118 error · q119…q148 este archivo
#   q149…q153 LIT_LUZ y LIT_CO2 · q154…q156 comentario de bloque (agregados el 2026-12-04)
import os
import subprocess

CARPETA = os.path.dirname(os.path.abspath(__file__))

ESTILO = (
    '  rankdir=LR; nodesep=0.25; ranksep=0.45;\n'
    '  node [shape=circle, fontname="Arial", fontsize=11, width=0.5, fixedsize=true];\n'
    '  edge [fontname="Arial", fontsize=13, fontcolor="#1d4ed8", arrowsize=0.7];\n'
    '  inicio [shape=point, width=0.08];\n'
    '  inicio -> q0;\n'
    '  q0 [style=filled, fillcolor="#dde8f7"];\n'
)

# ---------- Cada autómata: (transiciones, estados finales) ----------
# transiciones = lista de (desde, hacia, etiqueta)
# finales      = {estado: token que devuelve}

NUMEROS = (
    [(0, 119, "D"), (119, 119, "D"),
     (119, 120, "."), (120, 121, "D"), (121, 121, "D"),
     (119, 122, "C"), (121, 122, "C"),
     (119, 123, "%"), (121, 123, "%"),
     (119, 124, "s, h"), (119, 125, "m"), (125, 124, "s"),
     (125, 126, "i"), (126, 124, "n"),
     (119, 149, "l"), (121, 149, "l"), (149, 150, "x"),
     (119, 151, "p"), (151, 152, "p"), (152, 153, "m")],
    {119: "LIT_ENTERO", 121: "LIT_REAL", 122: "LIT_TEMP",
     123: "LIT_HUMEDAD", 124: "LIT_TIEMPO", 150: "LIT_LUZ", 153: "LIT_CO2"},
)

UBICACION = (
    [(0, 127, "@"), (127, 128, "M"), (128, 128, "M"),
     (128, 129, "D"), (129, 129, "D")],
    {129: "LIT_UBICACION"},
)

TEXTO = (
    [(0, 130, '\\"'), (130, 130, 'otro'), (130, 131, '\\\\'),
     (131, 130, '\\", \\\\, n, t'), (130, 132, '\\"')],
    {132: "LIT_TEXTO"},
)

OPERADORES = (
    [(0, 133, "<, >"), (133, 134, "="),
     (0, 135, "="), (135, 134, "="),
     (0, 136, "!"), (136, 134, "="),
     (0, 137, "-"), (137, 138, ">"),
     (0, 139, "+, *"),
     (0, 140, "/"), (140, 141, "/"), (141, 141, "otro"),
     (140, 154, "*"), (154, 154, "≠ *"), (154, 155, "*"), (155, 155, "*"),
     (155, 154, "≠ * ni /"), (155, 156, "/")],
    {133: "OP_REL", 134: "OP_REL", 135: "OP_ASIG", 137: "OP_ARIT",
     138: "OP_DIR", 139: "OP_ARIT", 140: "OP_ARIT", 141: "COMENTARIO (se descarta)",
     156: "COMENTARIO_BLOQUE (se descarta)"},
)

DELIMITADORES = (
    [(0, 142, "{"), (0, 143, "}"), (0, 144, "("), (0, 145, ")"),
     (0, 146, ";"), (0, 147, ",")],
    {142: "LLAVE_A", 143: "LLAVE_C", 144: "PAREN_A", 145: "PAREN_C",
     146: "PUNTO_COMA", 147: "COMA"},
)

ESPACIOS = (
    [(0, 148, "espacio, \\\\t,\\n\\\\r, \\\\n"), (148, 148, "espacio, \\\\t,\\n\\\\r, \\\\n")],
    {148: "ESPACIO (se descarta)"},
)

# Leyenda de etiquetas que se usan arriba:
#   D = dígito · M = mayúscula · otro (texto) = cualquiera menos " \ y salto de línea
#   otro (comentario) = cualquiera menos salto de línea


def dot_de(transiciones, finales, extra=""):
    lineas = ['digraph AFD {\n', ESTILO, extra]
    estados = set()
    for (a, b, _) in transiciones:
        estados.add(a)
        estados.add(b)
    for e in sorted(estados):
        if e == 0:
            continue
        if e in finales:
            lineas.append('  q%d [shape=doublecircle, style=filled, fillcolor="#d9f2e3"];\n' % e)
            lineas.append('  t%d [shape=plaintext, fixedsize=false, fontsize=11, '
                          'fontcolor="#1a7f45", label="%s"];\n' % (e, finales[e]))
            lineas.append('  q%d -> t%d [style=dotted, arrowhead=none, color="#1a7f45"];\n' % (e, e))
        else:
            lineas.append('  q%d;\n' % e)
    for (a, b, etiqueta) in transiciones:
        lineas.append('  q%d -> q%d [label="%s"];\n' % (a, b, etiqueta))
    lineas.append('}\n')
    return "".join(lineas)


def dot_principal():
    # Cada sub-autómata se resume en una "caja" con sus estados
    lineas = ['digraph AFD {\n', ESTILO.replace("rankdir=LR", "rankdir=LR; ranksep=1.2"),
              '  node [shape=box, style="rounded,filled", fillcolor="#f4f7f5", '
              'fixedsize=false, fontsize=11, margin="0.15,0.06"];\n']
    cajas = [
        ("pal", "5.1 / 5.1.1  Palabras\\nq1 (ID), q2…q117 (PR_*)", "L"),
        ("num", "5.3  Números y unidades\\nq119…q126, q149…q153", "D"),
        ("ubi", "5.4  Ubicación\\nq127…q129", "@"),
        ("tex", "5.5  Texto\\nq130…q132", '\\"'),
        ("ope", "5.6  Operadores y comentarios\\nq133…q141, q154…q156", "< > = ! - + * /"),
        ("del", "5.7  Delimitadores\\nq142…q147", "{ } ( ) ; ,"),
        ("esp", "5.2  Espacios\\nq148", "espacio \\\\t \\\\r \\\\n"),
    ]
    for (nombre, texto, etiqueta) in cajas:
        lineas.append('  %s [label="%s"];\n' % (nombre, texto))
        lineas.append('  q0 -> %s [label="%s"];\n' % (nombre, etiqueta))
    lineas.append('  q118 [shape=circle, fillcolor="#fde7c8", label="q118\\nerror", '
                  'fixedsize=true, width=0.75, style=filled];\n')
    lineas.append('  q0 -> q118 [label="carácter fuera de Σ,\\n. % \\\\ sueltos", '
                  'color="#c47a1a", fontcolor="#c47a1a"];\n')
    lineas.append('}\n')
    return "".join(lineas)


def generar_svg(nombre, dot):
    salida = os.path.join(CARPETA, nombre + ".svg")
    subprocess.run(["dot", "-Tsvg", "-o", salida], input=dot.encode("utf-8"), check=True)
    print("generado:", salida)


generar_svg("afd-numeros", dot_de(*NUMEROS))
generar_svg("afd-ubicacion", dot_de(*UBICACION))
generar_svg("afd-texto", dot_de(*TEXTO))
generar_svg("afd-operadores", dot_de(*OPERADORES))
# Delimitadores de arriba hacia abajo para que quede compacto
generar_svg("afd-delimitadores", dot_de(*DELIMITADORES).replace("rankdir=LR", "rankdir=TB"))
generar_svg("afd-espacios", dot_de(*ESPACIOS))
generar_svg("afd-principal", dot_principal())


# ---------- AUTÓMATAS NEGADOS (complemento) de cada clase ----------
# 1) Se completa: lo que falta va al sumidero q118.
# 2) Se intercambian finales:  F' = Q - F   (q118 también acepta).
# En naranja: estados donde el lexer reporta un ERROR (catálogo de docs/06).
ROJO = "#b42318"
NARANJA = "#c47a1a"

# estado -> qué pasa si el lexer se atora ahí
ERRORES = {
    120: "LEX-005 real incompleto",
    127: "LEX-004 ubicación", 128: "LEX-004 ubicación",
    130: "LEX-002 sin cierre", 131: "LEX-006 escape\\n(LEX-002 si \\\\n o fin)",
    136: "LEX-003 operador",
    154: "LEX-007 sin cierre\\n(fin de archivo)", 155: "LEX-007 sin cierre\\n(fin de archivo)",
}
RETROCESO = {125: "retrocede", 126: "retrocede", 149: "retrocede",
             151: "retrocede", 152: "retrocede"}

# Etiqueta de la flecha al sumidero cuando no es simplemente "otro"
FALTANTES = {130: "\\\\n o fin", 131: "otro, \\\\n o fin"}
# Estados con flecha para TODOS los caracteres (dentro del comentario de bloque):
# no van al sumidero; su único error es que se acabe el archivo
SIN_SUMIDERO = {154, 155}


def dot_negado(transiciones, finales):
    lineas = ['digraph AFD {\n', ESTILO.replace('  q0 [style=filled, fillcolor="#dde8f7"];\n', '')]
    estados = set()
    salidas = {}
    for (a, b, _) in transiciones:
        estados.add(a)
        estados.add(b)
        salidas[a] = salidas.get(a, 0) + 1
    for e in sorted(estados):
        if e in finales:
            # Antes aceptaba: ahora RECHAZA
            lineas.append('  q%d [style=filled, fillcolor="#fde2e2", color="%s"];\n' % (e, ROJO))
            lineas.append('  t%d [shape=plaintext, fixedsize=false, fontsize=10, fontcolor="%s", '
                          'label="rechaza\\n(%s)"];\n' % (e, ROJO, finales[e]))
            lineas.append('  q%d -> t%d [style=dotted, arrowhead=none, color="%s"];\n' % (e, e, ROJO))
        elif e in ERRORES:
            lineas.append('  q%d [shape=doublecircle, style=filled, fillcolor="#fde7c8", color="%s"];\n'
                          % (e, NARANJA))
            lineas.append('  t%d [shape=plaintext, fixedsize=false, fontsize=10, fontcolor="%s", '
                          'label="%s"];\n' % (e, NARANJA, ERRORES[e]))
            lineas.append('  q%d -> t%d [style=dotted, arrowhead=none, color="%s"];\n' % (e, e, NARANJA))
        elif e == 0:
            lineas.append('  q0 [shape=doublecircle, style=filled, fillcolor="#dde8f7"];\n')
        else:
            lineas.append('  q%d [shape=doublecircle];\n' % e)
            if e in RETROCESO:
                lineas.append('  t%d [shape=plaintext, fixedsize=false, fontsize=10, fontcolor="#5b6b7a", '
                              'label="%s"];\n' % (e, RETROCESO[e]))
                lineas.append('  q%d -> t%d [style=dotted, arrowhead=none];\n' % (e, e))
    for (a, b, etiqueta) in transiciones:
        lineas.append('  q%d -> q%d [label="%s"];\n' % (a, b, etiqueta))
    # Completar: cada estado manda lo que le falta al sumidero q118.
    # q118 se dibuja repetido junto a cada estado para que no se crucen las flechas
    # (es el MISMO estado: acepta y se queda ahí con cualquier carácter).
    for e in sorted(estados):
        if e in SIN_SUMIDERO:
            continue
        if e in FALTANTES:
            texto = FALTANTES[e]
        elif salidas.get(e, 0) == 0:
            texto = "cualquiera"
        else:
            texto = "otro"
        lineas.append('  s%d [shape=doublecircle, style="dashed,filled", fillcolor="#f1f1f1", '
                      'color="#9aa5b1", fontcolor="#5b6b7a", fontsize=8, width=0.38, label="q118"];\n' % e)
        lineas.append('  q%d -> s%d [style=dashed, color="#9aa5b1", fontcolor="#7b8794", '
                      'fontsize=9, label="%s"];\n' % (e, e, texto))
    lineas.append('}\n')
    return "".join(lineas)


generar_svg("afd-neg-numeros", dot_negado(*NUMEROS))
generar_svg("afd-neg-ubicacion", dot_negado(*UBICACION))
generar_svg("afd-neg-texto", dot_negado(*TEXTO))
generar_svg("afd-neg-operadores", dot_negado(*OPERADORES))
generar_svg("afd-neg-delimitadores",
            dot_negado(*DELIMITADORES).replace("rankdir=LR", "rankdir=TB"))
