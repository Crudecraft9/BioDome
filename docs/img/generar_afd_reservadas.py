# Genera los diagramas del AFD de PALABRAS RESERVADAS (árbol de prefijos).
#
# Uso (desde la carpeta BioDome):   python docs/img/generar_afd_reservadas.py
# Necesita Graphviz instalado (comando "dot").
#
# Numeración global de estados (convención de docs/README.md):
#   q0  = estado inicial
#   q1  = estado de ID  (autómata 5.1)
#   q2… = estados del árbol de palabras reservadas
import os
import subprocess

# Las 23 palabras reservadas (mismo contenido que TipoToken.java)
PALABRAS = [
    "dome", "sensor", "actuator",
    "temperature", "humidity", "soil", "light", "co2",
    "irrigation", "ventilation", "lighting",
    "activate", "deactivate", "alert", "log",
    "every", "if", "else",
    "and", "or", "not", "true", "false",
]

CARPETA = os.path.dirname(os.path.abspath(__file__))


def token_de(palabra):
    return "PR_" + palabra.upper()


# ---------- 1. Construir el árbol ----------
# hijos[estado] = lista de (letra, estado_destino)
# finales[estado] = token que se acepta en ese estado
hijos = {0: []}
finales = {}
siguiente = 2  # q1 está reservado para ID


def destino(estado, letra):
    for (l, d) in hijos[estado]:
        if l == letra:
            return d
    return None


# Se insertan en orden alfabético para que los números queden ordenados
for palabra in sorted(PALABRAS):
    estado = 0
    for letra in palabra:
        d = destino(estado, letra)
        if d is None:
            d = siguiente
            siguiente += 1
            hijos[estado].append((letra, d))
            hijos[d] = []
        estado = d
    finales[estado] = token_de(palabra)

TOTAL_ARBOL = siguiente - 2


# ---------- 2. Escribir DOT ----------
ESTILO = (
    '  rankdir=LR; nodesep=0.10; ranksep=0.22;\n'
    '  node [shape=circle, fontname="Arial", fontsize=10, width=0.42, fixedsize=true];\n'
    '  edge [fontname="Arial", fontsize=13, fontcolor="#1d4ed8", arrowsize=0.6];\n'
    '  inicio [shape=point, width=0.08];\n'
)


def nodo(estado):
    if estado in finales:
        # Estado final + una etiqueta aparte con el token que devuelve
        return ('  q%d [shape=doublecircle, style=filled, fillcolor="#d9f2e3"];\n'
                '  t%d [shape=plaintext, fixedsize=false, fontsize=10, fontcolor="#1a7f45", '
                'fontname="Arial", label="%s"];\n'
                '  q%d -> t%d [style=dotted, arrowhead=none, color="#1a7f45"];\n'
                % (estado, estado, finales[estado], estado, estado))
    if estado == 0:
        return '  q0 [style=filled, fillcolor="#dde8f7"];\n'
    return '  q%d;\n' % estado


def recorrer(estado, lineas):
    # Agrega el nodo y sus transiciones, y sigue con los hijos
    lineas.append(nodo(estado))
    for (letra, d) in hijos[estado]:
        lineas.append('  q%d -> q%d [label="%s"];\n' % (estado, d, letra))
        recorrer(d, lineas)


def dot_completo():
    lineas = ['digraph AFD {\n', ESTILO, '  size="7.3,9.6";\n']
    lineas.append('  inicio -> q0;\n')
    recorrer(0, lineas)
    lineas.append('}\n')
    return "".join(lineas)


def dot_grupo(letra_inicial):
    # Solo la rama que empieza con letra_inicial
    lineas = ['digraph AFD {\n', ESTILO]
    lineas.append('  inicio -> q0;\n')
    lineas.append(nodo(0))
    for (letra, d) in hijos[0]:
        if letra == letra_inicial:
            lineas.append('  q0 -> q%d [label="%s"];\n' % (d, letra))
            recorrer(d, lineas)
    lineas.append('}\n')
    return "".join(lineas)


def dot_ejemplo_light():
    # Rama "l" completa con el estado q1 (ID) y las transiciones "otro"
    lineas = ['digraph AFD {\n', ESTILO]
    lineas.append('  q1 [shape=doublecircle, style=filled, fillcolor="#fde7c8", '
                  'label="q1\\nID", fontcolor="#a35a00"];\n')
    # q1 va en la misma columna que q72 para que las flechas "otro" queden ordenadas
    lineas.append('  {rank=same; q1; q72;}\n')
    lineas.append('  q1 -> q1 [label="L, D", fontsize=9];\n')
    lineas.append('  inicio -> q0;\n')
    lineas.append(nodo(0))
    rama = []
    for (letra, d) in hijos[0]:
        if letra == "l":
            lineas.append('  q0 -> q%d [label="l"];\n' % d)
            recorrer(d, lineas)
            # estados de la rama para dibujar "otro"
            pila = [d]
            while pila:
                e = pila.pop()
                rama.append(e)
                for (_, h) in hijos[e]:
                    pila.append(h)
    # Desde q0, una letra que no inicia ninguna reservada también va a ID
    lineas.append('  q0 -> q1 [style=dashed, color="#c47a1a", fontcolor="#c47a1a", '
                  'label="otra L", fontsize=8];\n')
    for e in sorted(rama):
        lineas.append('  q%d -> q1 [style=dashed, color="#c47a1a", fontcolor="#c47a1a", '
                      'label="otro", fontsize=8, constraint=false];\n' % e)
    lineas.append('}\n')
    return "".join(lineas)


def generar_svg(nombre, dot):
    salida = os.path.join(CARPETA, nombre + ".svg")
    subprocess.run(["dot", "-Tsvg", "-o", salida], input=dot.encode("utf-8"), check=True)
    print("generado:", salida)


generar_svg("afd-reservadas-completo", dot_completo())
generar_svg("afd-reservadas-ejemplo-light", dot_ejemplo_light())
for (letra, _) in hijos[0]:
    generar_svg("afd-reservadas-" + letra, dot_grupo(letra))


# ---------- 3. Tabla de transiciones (Markdown) ----------
def tabla_markdown():
    filas = ["| Estado | Lee | Va a | ¿Acepta? |", "|---|---|---|---|"]
    pendientes = [0]
    orden = []
    while pendientes:
        e = pendientes.pop(0)
        orden.append(e)
        for (_, d) in hijos[e]:
            pendientes.append(d)
    for e in sorted(orden):
        acepta = finales.get(e, "No")
        if not hijos[e]:
            filas.append("| q%d | — | — | %s |" % (e, acepta))
        for (letra, d) in hijos[e]:
            filas.append("| q%d | `%s` | q%d | %s |" % (e, letra, d, acepta))
    return "\n".join(filas)


with open(os.path.join(CARPETA, "afd-reservadas-tabla.md"), "w", encoding="utf-8") as f:
    f.write(tabla_markdown() + "\n")

# ---------- 4. Autómatas NEGADOS (complemento) ----------
# Para negar un AFD:  1) se completa (toda transición faltante va a un sumidero)
#                     2) se intercambian finales y no finales:  F' = Q - F
ROJO = "#b42318"
NARANJA = "#c47a1a"


def nodo_negado(estado):
    # Los 23 finales de PR dejan de aceptar; todos los demás pasan a aceptar
    if estado in finales:
        return ('  q%d [style=filled, fillcolor="#fde2e2", color="%s"];\n'
                '  t%d [shape=plaintext, fixedsize=false, fontsize=10, fontcolor="%s", '
                'fontname="Arial", label="rechaza %s"];\n'
                '  q%d -> t%d [style=dotted, arrowhead=none, color="%s"];\n'
                % (estado, ROJO, estado, ROJO, finales[estado], estado, estado, ROJO))
    if estado == 0:
        return '  q0 [shape=doublecircle, style=filled, fillcolor="#dde8f7"];\n'
    return '  q%d [shape=doublecircle];\n' % estado


def recorrer_negado(estado, lineas):
    lineas.append(nodo_negado(estado))
    for (letra, d) in hijos[estado]:
        lineas.append('  q%d -> q%d [label="%s"];\n' % (estado, d, letra))
        recorrer_negado(d, lineas)


def dot_negado_completo():
    lineas = ['digraph AFD {\n', ESTILO, '  size="7.3,9.6";\n']
    lineas.append('  inicio -> q0;\n')
    recorrer_negado(0, lineas)
    lineas.append('}\n')
    return "".join(lineas)


def dot_negado_light():
    # Rama "l" negada; q1 = sumidero "no es reservada" (acepta)
    lineas = ['digraph AFD {\n', ESTILO]
    lineas.append('  q1 [shape=doublecircle, style=filled, fillcolor="#fde7c8", '
                  'label="q1\\nno PR", fontcolor="#a35a00"];\n')
    lineas.append('  {rank=same; q1; q72;}\n')
    lineas.append('  q1 -> q1 [label="cualquier\\ncarácter", fontsize=9];\n')
    lineas.append('  inicio -> q0;\n')
    lineas.append(nodo_negado(0))
    rama = []
    for (letra, d) in hijos[0]:
        if letra == "l":
            lineas.append('  q0 -> q%d [label="l"];\n' % d)
            recorrer_negado(d, lineas)
            pila = [d]
            while pila:
                e = pila.pop()
                rama.append(e)
                for (_, h) in hijos[e]:
                    pila.append(h)
    lineas.append('  q0 -> q1 [style=dashed, color="%s", fontcolor="%s", '
                  'label="otro", fontsize=8];\n' % (NARANJA, NARANJA))
    for e in sorted(rama):
        lineas.append('  q%d -> q1 [style=dashed, color="%s", fontcolor="%s", '
                      'label="otro", fontsize=8, constraint=false];\n' % (e, NARANJA, NARANJA))
    lineas.append('}\n')
    return "".join(lineas)


def dot_una_palabra(negado):
    # AFD completo de una sola palabra: {if}  (y su complemento)
    lineas = ['digraph AFD {\n', ESTILO]
    lineas.append('  inicio -> p0;\n')
    if negado:
        lineas.append('  p0 [shape=doublecircle, style=filled, fillcolor="#dde8f7"];\n')
        lineas.append('  p1 [shape=doublecircle];\n')
        lineas.append('  p2 [style=filled, fillcolor="#fde2e2", color="%s"];\n' % ROJO)
        lineas.append('  pM [shape=doublecircle, style=filled, fillcolor="#fde7c8", label="pM"];\n')
    else:
        lineas.append('  p0 [style=filled, fillcolor="#dde8f7"];\n')
        lineas.append('  p1;\n')
        lineas.append('  p2 [shape=doublecircle, style=filled, fillcolor="#d9f2e3"];\n')
        lineas.append('  pM [style=filled, fillcolor="#eeeeee", label="pM"];\n')
    lineas.append('  p0 -> p1 [label="i"];\n')
    lineas.append('  p1 -> p2 [label="f"];\n')
    lineas.append('  p0 -> pM [label="≠ i", fontsize=10, color="%s", fontcolor="%s"];\n' % (NARANJA, NARANJA))
    lineas.append('  p1 -> pM [label="≠ f", fontsize=10, color="%s", fontcolor="%s"];\n' % (NARANJA, NARANJA))
    lineas.append('  p2 -> pM [label="cualquiera", fontsize=10, color="%s", fontcolor="%s"];\n' % (NARANJA, NARANJA))
    lineas.append('  pM -> pM [label="cualquiera", fontsize=10];\n')
    lineas.append('}\n')
    return "".join(lineas)


def dot_palabra(negado):
    # AFD mínimo de PALABRA = L (L|D)*  completado con el estado de error q118
    lineas = ['digraph AFD {\n', ESTILO, '  ranksep=0.9; nodesep=0.5;\n']
    lineas.append('  inicio -> q0;\n')
    if negado:
        lineas.append('  q0 [shape=doublecircle, style=filled, fillcolor="#dde8f7"];\n')
        lineas.append('  qP [width=0.95, style=filled, fillcolor="#fde2e2", color="%s", '
                      'label="q1…q117\\npalabra"];\n' % ROJO)
        lineas.append('  q118 [shape=doublecircle, width=0.6, style=filled, fillcolor="#fde7c8", '
                      'label="q118\\nerror"];\n')
    else:
        lineas.append('  q0 [style=filled, fillcolor="#dde8f7"];\n')
        lineas.append('  qP [shape=doublecircle, width=0.95, style=filled, fillcolor="#d9f2e3", '
                      'label="q1…q117\\npalabra"];\n')
        lineas.append('  q118 [width=0.6, style=filled, fillcolor="#eeeeee", label="q118\\nerror"];\n')
    lineas.append('  q0 -> qP [label="L"];\n')
    lineas.append('  qP -> qP [label="L, D"];\n')
    lineas.append('  q0 -> q118 [label="D, símbolo", color="%s", fontcolor="%s"];\n' % (NARANJA, NARANJA))
    lineas.append('  qP -> q118 [label="símbolo", color="%s", fontcolor="%s"];\n' % (NARANJA, NARANJA))
    lineas.append('  q118 -> q118 [label="cualquiera"];\n')
    lineas.append('}\n')
    return "".join(lineas)


generar_svg("afd-neg-reservadas-completo", dot_negado_completo())
generar_svg("afd-neg-reservadas-light", dot_negado_light())
generar_svg("afd-neg-if-original", dot_una_palabra(False))
generar_svg("afd-neg-if", dot_una_palabra(True))
generar_svg("afd-neg-palabra-original", dot_palabra(False))
generar_svg("afd-neg-palabra", dot_palabra(True))

print("estados del árbol:", TOTAL_ARBOL, "(q2 a q%d)" % (siguiente - 1))
print("estados finales:", len(finales))
