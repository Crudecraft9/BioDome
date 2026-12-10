# Arma el HTML del PDF de AVANCE: solo los autómatas más importantes, explicados a detalle
# para exponerlos en clase. Los diagramas, tablas y recorridos salen del generador
# (generar_afd_por_lexema.py), así que siempre coinciden con los autómatas verificados.
#
# Uso (desde la carpeta BioDome):
#   python docs/img/pdf/pdf_avance.py docs/img/generar_afd_por_lexema.py salida.html
import html as H
import importlib.util
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
SCRIPT, SALIDA = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("gen", SCRIPT)
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)

# ============================================================
# 1. Qué autómatas se muestran y lo que se explica de cada uno
#    (lo demás —diagramas, tablas, recorridos— se calcula)
# ============================================================
ELEGIDOS = [
    dict(id="pr-dome",
         porque="Representa a las 23 palabras reservadas: todas se construyen igual, un estado por cada letra.",
         para="Es la primera palabra de todo programa: abre la declaración del domo (el ecosistema).",
         bdl="dome Tropical01 {",
         leer_er="La ER es la palabra misma: `d` seguida de `o`, `m` y `e`. Solo **una** cadena la cumple: `dome`.",
         clave="Cada estado recuerda cuántas letras de la palabra lleva bien. En cuanto una letra no coincide, "
               "la cadena ya no puede ser `dome`.",
         ejemplos=["dome", "domo", "Dome"]),
    dict(id="id",
         porque="Lo usa todo programa (nombres de domo, sensores y actuadores) y es lo que llena la tabla de símbolos.",
         para="Son los nombres que inventa el usuario: el domo, los sensores y los actuadores.",
         bdl="sensor temperature temp @A1;      ← temp es un ID",
         leer_er="`L` = letra o `_`. `D` = dígito. `L (L | D)*` = empieza con letra o `_`, y después puede seguir "
                 "**cualquier cantidad** (incluso cero) de letras, dígitos o `_`. El `*` significa \"cero o más veces\".",
         clave="Un nombre no puede empezar con dígito. Si el nombre aceptado es una palabra reservada "
               "(`sensor`), el lexer devuelve la reservada: en un empate gana la reservada.",
         ejemplos=["temp1", "_x", "1abc"]),
    dict(id="lit-temp",
         porque="Muestra un literal con unidad, una parte opcional y el error LEX-005.",
         para="Temperaturas en grados Celsius, para comparar con un sensor `temperature`.",
         bdl="if (temp > 30C and humedad >= 80.5%) {",
         leer_er="`D+` = uno o más dígitos (la parte entera). `(\\. D+)?` = un punto con decimales que **puede estar "
                 "o no** (eso significa el `?`). `C` = la unidad, siempre en mayúscula.",
         clave="Un solo autómata acepta `30C` y `25.5C` gracias a la parte opcional. "
               "Un punto sin decimales (`25.C`) es error **LEX-005**.",
         ejemplos=["25.5C", "30C", "25.C"]),
    dict(id="lit-tiempo",
         porque="Explica el **retroceso**: no todo estado no final es error.",
         para="Duraciones: cada cuánto se repite un bloque y cuánto tiempo se enciende un actuador.",
         bdl="every 10min {   …   activate ventilador -> 5min;",
         leer_er="`D+` = el número. Después **una** de las unidades: `ms` (milisegundos), `s` (segundos), "
                 "`min` (minutos) o `h` (horas). La barra `|` significa \"o\".",
         clave="Con `10m` el autómata se queda en un estado no final, pero **no** es error: el lexer retrocede al "
               "último estado final (`10`, un `LIT_ENTERO`) y la `m` se analiza aparte como `ID`.",
         ejemplos=["10min", "500ms", "10m"]),
    dict(id="lit-ubicacion",
         porque="Es un token propio de BDL y produce el error LEX-004.",
         para="El lugar físico donde está conectado un sensor o actuador: letras de la fila y número del puerto.",
         bdl="sensor humidity humedad @A2;",
         leer_er="`@` es literal. `M+` = una o más letras mayúsculas. `D+` = uno o más dígitos. "
                 "El `+` significa \"una o más veces\".",
         clave="Si falta la letra o el número (`@`, `@A`) es error **LEX-004**: ningún otro token empieza con `@`.",
         ejemplos=["@A1", "@AB12", "@A", "@a1"]),
    dict(id="lit-texto",
         porque="Un solo autómata con **dos** errores (LEX-002 y LEX-006) y las secuencias de escape.",
         para="Los mensajes de `alert` y `log`.",
         bdl='alert "Temperatura elevada";',
         leer_er='Entre dos comillas va cualquier cantidad de: un carácter normal (que no sea comilla, `\\` ni salto '
                 'de línea) **o** una secuencia de escape: `\\` seguida de `"`, `\\`, `n` o `t`.',
         clave='Si la línea se acaba sin la comilla de cierre → **LEX-002**. Si después de `\\` viene algo que no '
               'es `" \\ n t` → **LEX-006**. Gracias al escape, `\\"` no cierra el texto.',
         ejemplos=['"a\\tb"', '"Alerta', '"a\\x"'],
         alto_neg=145),  # su negado tiene 3 sumideros: es más alto
    dict(id="op-213d",
         porque="Operador de dos caracteres que produce el error LEX-003.",
         para="Operador relacional \"distinto de\" en las condiciones.",
         bdl="if (dioxido != 400ppm) {",
         leer_er="Exactamente dos caracteres: `!` y luego `=`.",
         clave="En BDL el `!` solo no existe (la negación se escribe `not`). Por eso un `!` sin `=` es error **LEX-003**.",
         ejemplos=["!=", "!", "!x"]),
    dict(id="comentario",
         porque="Un token que se **descarta** y que comparte inicio con la división `/`.",
         para="Notas para quien lee el programa. El lexer las lee y las tira: no generan token.",
         bdl="// Domo tropical con monitoreo cada 10 minutos",
         leer_er="`//` y después cualquier cantidad de caracteres que **no** sean salto de línea (`[^\\n]*`).",
         clave="Empieza igual que la división `/`. El lexer siempre toma lo más largo posible, así que `//` es "
               "comentario y no dos divisiones.",
         ejemplos=["// nota", "//", "/ nota"]),
]

POR_ID = {a["id"]: a for a in g.AUTOMATAS}
for e in ELEGIDOS:
    if e["id"] not in POR_ID:
        raise Exception("No existe el autómata " + e["id"])


# ============================================================
# 2. Texto en palabras (para los recorridos paso a paso)
# ============================================================
def inline(t):
    t = H.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    return t


def md(t):
    out = []
    for bloque in t.split("\n\n"):
        lineas = bloque.split("\n")
        if all(l.startswith("- ") for l in lineas):
            out.append("<ul>" + "".join("<li>%s</li>" % inline(l[2:]) for l in lineas) + "</ul>")
        else:
            out.append("<p>%s</p>" % inline(" ".join(lineas)))
    return "".join(out)


def car(c):
    """Un carácter como se ve en el PDF."""
    return "<code>%s</code>" % H.escape(g.texto_caracter(c))


def etiqueta_en_palabras(et):
    nombres = {
        "D": "un dígito (D)",
        "L": "una letra o _ (L)",
        "M": "una mayúscula (M)",
        "L, D": "letra, dígito o _ (L, D)",
        "otro": "un carácter cualquiera sin flecha propia (otro)",
    }
    if et in nombres:
        return nombres[et]
    partes = et.split("|")
    return " o ".join("<code>%s</code>" % H.escape(p) for p in partes)


def recorrido_explicado(a, cadena):
    """Lista de pasos en español, simulando el autómata carácter por carácter."""
    movimientos = []   # (caracteres, desde, hacia, etiqueta)
    estado = 0
    atorado = None
    for c in cadena:
        usada = None
        etiquetas = [et for (_, et) in g.salidas_de(a, estado)]
        for (b, et) in g.salidas_de(a, estado):
            if g.coincide(et, c, etiquetas):
                usada = (b, et)
        if usada is None:
            atorado = c
            break
        b, et = usada
        # Si se repite la misma flecha (por ejemplo "otro" en un ciclo), se junta en un solo paso
        if movimientos and movimientos[-1][1:] == (estado, b, et):
            movimientos[-1][0].append(c)
        else:
            movimientos.append(([c], estado, b, et))
        estado = b
    pasos = []
    for (cars, x, b, et) in movimientos:
        if len(cars) == 1:
            pasos.append("Lee %s: es %s → de <code>q%d</code> pasa a <code>q%d</code>." % (
                car(cars[0]), etiqueta_en_palabras(et), x, b))
        else:
            pasos.append("Lee %s: cada uno es %s → %s en <code>q%d</code>." % (
                ", ".join(car(c) for c in cars), etiqueta_en_palabras(et),
                "se queda" if x == b else "va", b))
    if atorado is not None:
        pasos.append("Lee %s: <b>q%d no tiene flecha</b> para ese carácter → se va al sumidero <code>qE</code>. "
                     "El lexer se detiene aquí." % (car(atorado), estado))
        final_txt = "Se quedó en <code>q%d</code>, que <b>no</b> es final" % estado
        return pasos, cierre(a, cadena, estado, final_txt, atorado=True)
    if estado in a["finales"]:
        return pasos, "<span class='si'>✔ Terminó en <code>q%d</code>, que es <b>final</b> → acepta: <b>%s</b>.</span>" % (
            estado, H.escape(nombre_token(a)))
    final_txt = "Terminó la cadena en <code>q%d</code>, que <b>no</b> es final" % estado
    return pasos, cierre(a, cadena, estado, final_txt, atorado=False)


def nombre_token(a):
    if a["token"].startswith("("):
        return "%s %s" % (a["titulo"], a["token"])   # COMENTARIO (se descarta)
    return a["token"]


def cierre(a, cadena, estado, final_txt, atorado):
    error = g.error_de_cadena(a, cadena)
    nota = a["notas_estado"].get(estado, "")
    if error:
        return "<span class='err'>✘ %s → rechaza. Es estado de error: <b>%s</b>.</span>" % (final_txt, error)
    if "retrocede" in nota:
        return ("<span class='no'>✘ %s → rechaza.</span> <b>No es error:</b> el lexer <b>retrocede</b> al último "
                "estado final que pasó y lo demás se analiza como otro token." % final_txt)
    if nota.startswith("es "):
        return ("<span class='no'>✘ %s → rechaza como %s.</span> Pero <code>q%d</code> sí es final en otro "
                "autómata (%s), así que el lexer entrega ese token." % (final_txt, H.escape(a["titulo"]), estado,
                                                                         H.escape(nota[3:])))
    return ("<span class='no'>✘ %s → rechaza.</span> No es error léxico: lo que leyó será otro token "
            "(por ejemplo un <code>ID</code>)." % final_txt)


def faltantes_en_palabras(a, e):
    """Qué caracteres mandan el estado e al sumidero al completar el autómata."""
    if e in a.get("sin_sumidero", []):
        return None
    salidas = g.salidas_de(a, e)
    if not salidas:
        return "cualquier carácter"
    if any(et == "otro" for (_, et) in salidas):
        return "el salto de línea"
    return "cualquier carácter que no sea " + ", ".join(etiqueta_en_palabras(et) for (_, et) in salidas)


def svg(nombre, alto):
    t = open(os.path.join(g.SALIDA_IMG, nombre + ".svg"), encoding="utf-8").read()
    t = t[t.index("<svg"):]
    return t.replace("<svg ", '<svg style="max-width:100%%;height:auto;max-height:%dpx" ' % alto, 1)


def tabla(a):
    cols = g.columnas(a)
    h = ["<table class='tt'><tr><th>Estado</th>" + "".join("<th>%s</th>" % inline(g.mostrar_md(c)) for c in cols)
         + "<th>resto</th><th>¿Acepta?</th><th>En el negado</th></tr>"]
    for e in g.estados_de(a) + ["E"]:
        celdas = []
        for c in cols:
            d = ""
            if e != "E":
                for (x, b, et) in a["trans"]:
                    if x == e and et == c:
                        d = "q%d" % b
            celdas.append(d)
        fin = e in a["finales"]
        if fin:
            neg, cls = "rechaza", "neg-no"
        elif e != "E" and g.es_estado_de_error(a, e):
            neg, cls = "acepta → " + H.escape(g.etiqueta_error(a, e)), "neg-err"
        else:
            neg, cls = "acepta", ""
        nombre = "→ q0" if e == 0 else g.nombre_estado(e)
        resto = "—" if e in a.get("sin_sumidero", []) else "qE"
        h.append("<tr><td%s>%s</td>%s<td>%s</td><td%s>%s</td><td class='%s'>%s</td></tr>" % (
            " class='f'" if fin else "", nombre, "".join("<td>%s</td>" % c for c in celdas), resto,
            " class='f'" if fin else "", ("Sí (%s)" % a["token"]) if fin else "No", cls, neg))
    h.append("</table>")
    return "".join(h)


# ============================================================
# 3. HTML
# ============================================================
CSS = """
@page { size: Letter; margin: 13mm 14mm; }
body { font-family: "Segoe UI", Arial, sans-serif; color: #1d2733; font-size: 10pt; line-height: 1.42; }
h1 { font-size: 23pt; margin: 0 0 2px; color: #14532d; }
h2 { font-size: 14pt; color: #14532d; border-bottom: 2px solid #b7dfc4; padding-bottom: 3px; margin: 14px 0 6px; }
h2.top { margin-top: 0; }
h3 { font-size: 11pt; color: #14532d; margin: 10px 0 3px; }
.sub { color: #5b6b7a; margin: 0 0 12px; }
.pag { page-break-before: always; }
p { margin: 4px 0; } ul, ol { margin: 4px 0 4px 18px; padding: 0; } li { margin: 2px 0; }
code { font-family: Consolas, monospace; background: #f1f4f7; padding: 0 3px; border-radius: 3px; }
pre { font-family: Consolas, monospace; background: #f6f8fa; border: 1px solid #e3e8ee; padding: 6px 10px; margin: 4px 0; font-size: 9.5pt; }
table { border-collapse: collapse; width: 100%; margin: 5px 0 8px; font-size: 9pt; }
td, th { border: 1px solid #d5dde4; padding: 3px 6px; text-align: left; vertical-align: top; }
th { background: #eef5f0; }
td.f { background: #e3f5ea; font-weight: 600; }
.neg-no { color: #b42318; } .neg-err { color: #a35a00; font-weight: 700; background: #fff3e2; }
.si { color: #1a7f45; } .no { color: #b42318; } .err { color: #a35a00; font-weight: 600; }
.cab { background: #1f6b3d; color: #fff; padding: 7px 12px; border-radius: 5px; margin: 0 0 8px; }
.cab h2 { color: #fff; border: none; margin: 0; padding: 0; font-size: 16pt; }
.cab .tok { font-size: 10pt; opacity: .9; }
.caja { border-left: 4px solid #3f9e63; background: #f6faf7; padding: 5px 10px; margin: 6px 0; }
.clave { border-left: 4px solid #1d4ed8; background: #eef3fd; padding: 6px 10px; margin: 8px 0; }
.neg { border-left: 4px solid #c0392b; background: #fbf6f5; padding: 5px 10px; margin: 6px 0; }
.dia { text-align: center; margin: 6px 0; }
.cap { font-size: 9pt; color: #5b6b7a; font-weight: 600; }
.paso { margin: 3px 0 8px; }
.paso ol { font-size: 9pt; } .paso p { font-size: 9pt; }
.rec2 { display: grid; grid-template-columns: 1fr 1fr; gap: 2px 16px; }
h3.pag { font-size: 13pt; border-bottom: 2px solid #b7dfc4; padding-bottom: 3px; margin-top: 0; }
.paso .ent { font-family: Consolas, monospace; font-weight: 700; background: #f1f4f7; padding: 1px 6px; border-radius: 3px; }
.ley span { display: inline-block; padding: 0 7px; border-radius: 9px; border: 1px solid; font-size: 9pt; margin-right: 4px; }
.dos { display: flex; gap: 14px; } .dos > div { flex: 1; }
"""

partes = ["<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'>"
          "<title>BioDome (BDL) · Avance: autómatas del analizador léxico</title><style>%s</style></head><body>" % CSS]

# ---------- Introducción ----------
partes.append("""
<h1>Avance: autómatas del analizador léxico</h1>
<p class="sub">BioDome (BDL) · Lenguajes y Autómatas I · Tema 4 · selección de los %d autómatas más importantes</p>

<h2 class="top">1. ¿Qué es un autómata finito determinista (AFD)?</h2>
<p>Es una máquina que lee una cadena <b>carácter por carácter</b> y, al terminar, dice si la cadena <b>pertenece</b>
o no a un lenguaje. En el analizador léxico cada autómata reconoce <b>un tipo de lexema</b> (una palabra reservada,
un número con unidad, una ubicación…).</p>
<p>Formalmente es una 5-tupla <b>M = (Q, Σ, δ, q0, F)</b>:</p>
<table>
<tr><th>Símbolo</th><th>Qué es</th><th>Ejemplo con el autómata de <code>dome</code></th></tr>
<tr><td><b>Q</b></td><td>Conjunto de estados</td><td>{q0, q1, q2, q3, q4, qE}</td></tr>
<tr><td><b>Σ</b></td><td>Alfabeto: los caracteres que puede leer</td><td>letras, dígitos, símbolos de BDL (ver doc 04)</td></tr>
<tr><td><b>δ</b></td><td>Función de transición: desde un estado, con un carácter, a qué estado pasa</td><td>δ(q0, d) = q1, δ(q1, o) = q2…</td></tr>
<tr><td><b>q0</b></td><td>Estado inicial</td><td>q0</td></tr>
<tr><td><b>F</b></td><td>Estados finales (de aceptación)</td><td>{q4}</td></tr>
</table>
<p><b>Determinista</b> significa que desde cada estado, con cada carácter, hay <b>a lo más un</b> camino. Por eso el
lexer nunca tiene que adivinar.</p>

<h2>2. Cómo leer los diagramas</h2>
<ul>
<li>La <b>flecha sin origen</b> marca el estado inicial <code>q0</code> (azul).</li>
<li>El <b>círculo doble verde</b> es un estado final: si la cadena termina ahí, se acepta.</li>
<li>Cada flecha lleva el carácter (o la clase de caracteres) que la activa:
<code>D</code> dígito · <code>M</code> mayúscula · <code>L</code> letra o <code>_</code> ·
<code>otro</code> cualquier carácter que no tenga flecha propia (menos el salto de línea).</li>
<li><code>qE</code> es el <b>sumidero</b> (estado de error/muerte): si un carácter no tiene flecha, se va ahí y ya no sale.
En el diagrama original no se dibuja para no llenarlo de flechas; en el negado sí.</li>
</ul>

<h2>3. Cómo se niega un autómata (complemento)</h2>
<ol>
<li><b>Completar:</b> a cada estado se le agrega la flecha que le falta hacia <code>qE</code>. Así, con cualquier carácter, siempre hay a dónde ir.</li>
<li><b>Intercambiar</b> finales y no finales: <b>F' = Q − F</b>. Lo que antes aceptaba ahora rechaza y al revés.</li>
</ol>
<p>El negado acepta <b>todo lo que no es</b> ese token. <b>Teorema de De Morgan:</b> si el lexer reconoce
A ∪ B ∪ C…, lo que <b>no</b> reconoce es ¬(A ∪ B ∪ C) = ¬A ∩ ¬B ∩ ¬C: un carácter es error cuando lo rechazan
<b>todos</b> los autómatas a la vez.</p>
<p class="ley"><span style="color:#b42318;background:#fde2e2">rojo</span>antes aceptaba, ahora rechaza
<span style="color:#a35a00;background:#fde7c8">naranja</span>estado de error léxico
<span style="color:#1d2733">círculo doble</span>acepta en el negado</p>

<h2>4. Rechazar no siempre es error</h2>
<p>Que el negado acepte una cadena solo dice que <b>no es ese token</b>; puede ser otro. Cuando el lexer ya no puede avanzar:</p>
<table>
<tr><th>Se detiene en…</th><th>Qué hace</th><th>Ejemplo</th></tr>
<tr><td>un estado <b>final</b></td><td>entrega ese token</td><td><code>30C</code> → LIT_TEMP</td></tr>
<tr><td>un no final, pero antes pasó por uno final</td><td><b>retrocede</b> al último final</td><td><code>10m</code> → <code>10</code> + <code>m</code></td></tr>
<tr><td>un <b>estado de error</b> (naranja)</td><td>reporta el <b>error léxico</b></td><td><code>25.C</code> → LEX-005</td></tr>
</table>
""" % len(ELEGIDOS))

partes.append("<h2>5. Autómatas de este avance</h2><table><tr><th>#</th><th>Autómata</th><th>Token</th><th>Por qué es importante</th></tr>")
for i, e in enumerate(ELEGIDOS, 1):
    a = POR_ID[e["id"]]
    partes.append("<tr><td>%d</td><td><code>%s</code></td><td>%s</td><td>%s</td></tr>" % (
        i, H.escape(a["titulo"]), H.escape(a["token"]), inline(e["porque"])))
partes.append("</table><p>El catálogo completo (54 autómatas: las 23 palabras reservadas, todos los literales, "
              "operadores, delimitadores y comentarios) está en <code>automatas-por-lexema.pdf</code>.</p>")

# ---------- Un autómata por sección ----------
for i, e in enumerate(ELEGIDOS, 1):
    a = POR_ID[e["id"]]
    est = g.estados_de(a)
    partes.append("<div class='pag'>")
    partes.append("<div class='cab'><h2>%d. <code style='background:none;color:#fff'>%s</code></h2>"
                  "<span class='tok'>Token que devuelve: %s</span></div>" % (i, H.escape(a["titulo"]), H.escape(a["token"])))
    partes.append("<h3>¿Para qué sirve?</h3><p>%s</p><pre>%s</pre>" % (inline(e["para"]), H.escape(e["bdl"])))
    partes.append("<h3>Expresión regular</h3><div class='caja'><code>%s</code><p>%s</p></div>" % (
        H.escape(a["er"]), inline(e["leer_er"])))
    partes.append("<p><b>Q</b> = {%s, qE} &nbsp;·&nbsp; <b>q0</b> = q0 &nbsp;·&nbsp; <b>F</b> = {%s}</p>" % (
        ", ".join(g.nombre_estado(x) for x in est), ", ".join(g.nombre_estado(x) for x in a["finales"])))
    partes.append("<div class='dia'><div class='cap'>Diagrama del autómata</div>%s</div>" % svg(a["id"], 170))
    partes.append("<h3>Qué significa cada estado</h3>%s" % md(a["explicacion"]))
    partes.append("<h3>Tabla de transiciones</h3>%s" % tabla(a))
    partes.append("<p class='cap'>«resto» = cualquier carácter que no tiene columna propia: va al sumidero qE.</p>")
    partes.append("<div class='clave'><b>Idea clave para exponer:</b> %s</div>" % inline(e["clave"]))

    partes.append("<h3 class='pag'>%d. %s · recorrido paso a paso</h3>" % (i, H.escape(a["titulo"])))
    partes.append("<div class='rec2'>")
    for ej in e["ejemplos"]:
        pasos, fin = recorrido_explicado(a, ej)
        partes.append("<div class='paso'>Entrada <span class='ent'>%s</span><ol>%s</ol><p>%s</p></div>" % (
            H.escape("".join(g.texto_caracter(c) for c in ej)), "".join("<li>%s</li>" % p for p in pasos), fin))
    partes.append("</div>")

    # Negado
    partes.append("<h3>El autómata negado</h3>")
    completar = []
    for x in est:
        f = faltantes_en_palabras(a, x)
        if f:
            completar.append("<li><code>q%d</code> → <code>qE</code> con %s</li>" % (x, f))
    completar.append("<li><code>qE</code> → <code>qE</code> con cualquier carácter (del sumidero no se sale)</li>")
    partes.append("<div class='neg'><p><b>Paso 1 · Completar</b> (las flechas que faltaban):</p><ul>%s</ul>"
                  "<p><b>Paso 2 · Intercambiar finales:</b> F = {%s} &nbsp;→&nbsp; <b>F' = {%s}</b></p></div>" % (
                      "".join(completar), ", ".join(g.nombre_estado(x) for x in a["finales"]),
                      ", ".join(g.finales_negado(a))))
    partes.append("<div class='dia'><div class='cap'>Diagrama del negado</div>%s</div>" % svg(a["id"] + "-neg", e.get("alto_neg", 190)))
    partes.append("<div class='neg'><b>Qué significa.</b> %s</div>" % md(a["negado"]))
    partes.append("</div>")

partes.append("</body></html>")
open(SALIDA, "w", encoding="utf-8").write("".join(partes))
print("ok", len(ELEGIDOS))
