import html as H, importlib.util, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
SCRIPT, SALIDA = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("gen", SCRIPT)
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
IMG = g.SALIDA_IMG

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

def svg(nombre, alto):
    t = open(os.path.join(IMG, nombre + ".svg"), encoding="utf-8").read()
    t = t[t.index("<svg"):]
    return t.replace("<svg ", '<svg style="max-width:100%%;height:auto;max-height:%dpx" ' % alto, 1)

def tabla(a):
    cols = g.columnas(a)
    h = ["<table class='tt'><tr><th>Estado</th>" + "".join("<th>%s</th>" % inline(g.mostrar_md(c)) for c in cols)
         + "<th>resto</th><th>Acepta</th><th>Negado</th></tr>"]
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
            neg, cls = "No", "neg-no"
        elif e != "E" and g.es_estado_de_error(a, e):
            neg, cls = "Sí → " + H.escape(g.etiqueta_error(a, e)), "neg-err"
        else:
            neg, cls = "Sí", ""
        nombre = "→ q0" if e == 0 else g.nombre_estado(e)
        resto = "—" if e in a.get("sin_sumidero", []) else "qE"
        h.append("<tr><td%s>%s</td>%s<td>%s</td><td%s>%s</td><td class='%s'>%s</td></tr>" % (
            " class='f'" if fin else "", nombre, "".join("<td>%s</td>" % c for c in celdas), resto,
            " class='f'" if fin else "", (("Sí (%s)" % a["token"]) if not a["token"].startswith("(") else "Sí " + a["token"]) if fin else "No", cls, neg))
    h.append("</table>")
    return "".join(h)

def ejemplos(a):
    h = ["<table class='ej'><tr><th>Entrada</th><th>Recorrido</th><th>Original</th><th>Negado</th></tr>"]
    for ej in a["ejemplos"]:
        ok = g.acepta(a, ej)
        neg = "rechaza" if ok else "acepta"
        cls = ""
        error = g.error_de_cadena(a, ej)
        if not ok and error:
            neg, cls = "acepta → " + error, "neg-err"
        vista = "".join(g.texto_caracter(c) for c in ej) if ej else "ε"
        h.append("<tr><td><code>%s</code></td><td class='rec'>%s</td><td class='%s'>%s</td><td class='%s'>%s</td></tr>" % (
            H.escape(vista), H.escape(g.recorrido_md(a, ej)), "si" if ok else "no",
            "✔ acepta" if ok else "✘ rechaza", cls, neg))
    h.append("</table>")
    return "".join(h)

CSS = """
@page { size: Letter; margin: 12mm 12mm; }
body { font-family: "Segoe UI", Arial, sans-serif; color: #1d2733; font-size: 9.6pt; line-height: 1.36; }
h1 { font-size: 21pt; margin: 0 0 2px; color: #14532d; }
h2.grupo { font-size: 16pt; color: #fff; background: #1f6b3d; padding: 6px 10px; border-radius: 4px; margin: 0 0 8px; page-break-before: always; }
h3 { font-size: 13pt; margin: 0 0 2px; color: #14532d; }
h3 .tok { font-size: 10pt; color: #5b6b7a; font-weight: normal; margin-left: 6px; }
.sub { color: #5b6b7a; margin: 0 0 10px; }
.ficha { border: 1px solid #d5dde4; border-radius: 6px; padding: 8px 10px; margin: 0 0 10px; break-inside: avoid; }
.meta { font-size: 9pt; background: #f6faf7; border-left: 4px solid #3f9e63; padding: 3px 8px; margin: 4px 0; }
.dias { display: flex; gap: 10px; align-items: center; margin: 4px 0; }
.dias.stack { flex-direction: column; align-items: stretch; }
.dias > div { flex: 1; text-align: center; }
.dias .cap { font-size: 8.5pt; color: #5b6b7a; text-align: left; }
.cols { display: flex; gap: 12px; } .cols > div { flex: 1; }
p { margin: 3px 0; } ul { margin: 3px 0 3px 16px; padding: 0; } li { margin: 1px 0; }
code { font-family: Consolas, monospace; background: #f1f4f7; padding: 0 3px; border-radius: 3px; }
table { border-collapse: collapse; width: 100%; margin: 4px 0; font-size: 8.4pt; }
td, th { border: 1px solid #d5dde4; padding: 2px 5px; text-align: left; }
th { background: #eef5f0; }
td.f { background: #e3f5ea; font-weight: 600; }
.neg-no { color: #b42318; } .neg-err { color: #a35a00; font-weight: 700; background: #fff3e2; }
.si { color: #1a7f45; } .no { color: #b42318; }
.rec { font-family: Consolas, monospace; font-size: 8pt; }
.neg { background: #fbf6f5; border-left: 4px solid #c0392b; padding: 3px 8px; margin: 4px 0; }
.intro table { font-size: 9pt; }
.ley span { display: inline-block; padding: 0 6px; border-radius: 9px; border: 1px solid; font-size: 8.5pt; margin-right: 4px; }
"""

partes = ["<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'><title>BioDome (BDL) · Un autómata por cada lexema</title><style>%s</style></head><body>" % CSS]
total = len(g.AUTOMATAS)
partes.append("""<div class='intro'>
<h1>Un autómata por cada lexema</h1>
<p class='sub'>BioDome (BDL) · %d autómatas con su negado · Lenguajes y Autómatas I</p>
<p>Cada palabra reservada, literal, operador y delimitador tiene <b>su propio AFD</b>, con estados propios <code>q0, q1, …</code>, y al lado su <b>negado</b> (complemento).</p>
<h3>Cómo se niega cada uno</h3>
<ol><li><b>Completar:</b> todo carácter sin flecha va al sumidero <code>qE</code>, del que ya no se sale.</li>
<li><b>Intercambiar</b> finales y no finales: <b>F' = Q − F</b>. El negado acepta todo lo que <b>no</b> es ese token.</li></ol>
<p class='ley'><span style='color:#1a7f45;background:#d9f2e3'>verde doble</span>acepta (original)
<span style='color:#b42318;background:#fde2e2'>rojo</span>antes aceptaba, ahora rechaza
<span style='color:#a35a00;background:#fde7c8'>naranja</span>estado de error léxico
<span style='color:#1d2733'>círculo doble</span>acepta en el negado</p>
<p><b>Etiquetas:</b> <code>D</code> dígito · <code>M</code> mayúscula · <code>L</code> letra o <code>_</code> · <code>otro</code> cualquier carácter sin flecha propia (menos salto de línea) · <code>≠ x</code> cualquier carácter distinto de x · <code>␣</code> espacio.</p>
<h3>Rechazar no siempre es error</h3>
<p>Que el negado acepte una cadena solo dice que <b>no es ese token</b>; puede ser otro. Solo los estados en <b>naranja</b> son error, porque ahí ningún otro autómata puede aceptar lo leído:</p>
<table><tr><th>Error</th><th>Autómata</th><th>Estado</th><th>Ejemplo</th></tr>
<tr><td>LEX-001 carácter no reconocido</td><td>ninguno</td><td>ningún q0 acepta el carácter</td><td><code>#</code> <code>$</code></td></tr>
<tr><td>LEX-002 cadena sin cierre</td><td>LIT_TEXTO</td><td>q1, q2 al llegar <code>\\n</code> o fin</td><td><code>"Alerta</code></td></tr>
<tr><td>LEX-003 operador incompleto</td><td><code>!=</code></td><td>q1</td><td><code>!</code></td></tr>
<tr><td>LEX-004 ubicación mal formada</td><td>LIT_UBICACION</td><td>q1, q2</td><td><code>@</code> <code>@A</code></td></tr>
<tr><td>LEX-005 literal real incompleto</td><td>LIT_REAL, LIT_TEMP, LIT_HUMEDAD, LIT_LUZ</td><td>q2</td><td><code>25.</code></td></tr>
<tr><td>LEX-006 escape inválido</td><td>LIT_TEXTO</td><td>q2 + carácter que no es <code>" \\ n t</code></td><td><code>"a\\x"</code></td></tr>
<tr><td>LEX-007 comentario sin cierre</td><td>COMENTARIO_BLOQUE</td><td>q2, q3 al fin del archivo</td><td><code>/* nota</code></td></tr>
</table>
<p><b>Verificación:</b> cada autómata se comparó con su ER usando miles de cadenas al azar (%s en total) y todos coinciden.</p>
<h3>Índice</h3>""" % (total, "{:,}".format(g.verificar())))
grupos = []
for a in g.AUTOMATAS:
    if a["grupo"] not in grupos:
        grupos.append(a["grupo"])
for gr in grupos:
    partes.append("<p><b>%s:</b> %s</p>" % (gr, " · ".join("<code>%s</code>" % H.escape(a["titulo"]) for a in g.AUTOMATAS if a["grupo"] == gr)))
partes.append("</div>")

for gr in grupos:
    partes.append("<h2 class='grupo'>%s</h2>" % gr)
    for a in g.AUTOMATAS:
        if a["grupo"] != gr:
            continue
        n_est = len(g.estados_de(a))
        largo = n_est >= 6 or a["grupo"] != "Palabras reservadas" and n_est >= 4
        partes.append("<div class='ficha'>")
        partes.append("<h3><code>%s</code><span class='tok'>→ %s · %s</span></h3>" % (H.escape(a["titulo"]), a["token"], inline(a["descripcion"])))
        partes.append("<div class='meta'><b>ER:</b> <code>%s</code> &nbsp;·&nbsp; <b>Q</b> = {%s, qE} &nbsp;·&nbsp; <b>F</b> = {%s} &nbsp;·&nbsp; <b>F'</b> = {%s}</div>" % (
            H.escape(a["er"]), ", ".join(g.nombre_estado(e) for e in g.estados_de(a)),
            ", ".join(g.nombre_estado(e) for e in a["finales"]), ", ".join(g.finales_negado(a))))
        alto_o = 150 if largo else 110
        alto_n = 260 if largo else 190
        if n_est >= 8:
            alto_n = 175  # palabras largas: el diagrama ya es muy ancho
        if n_est >= 10:
            alto_o, alto_n = 95, 140
        if a["id"] == "lit-texto":
            alto_n = 205  # su negado tiene 3 sumideros: más alto que los demás
        partes.append("<div class='dias %s'><div><div class='cap'>Original</div>%s</div><div><div class='cap'>Negado</div>%s</div></div>" % (
            "stack" if largo else "", svg(a["id"], alto_o), svg(a["id"] + "-neg", alto_n)))
        partes.append("<div class='cols'><div><b>Cómo funciona</b>%s</div><div><div class='neg'><b>Negado.</b> %s</div></div></div>" % (
            md(a["explicacion"]), md(a["negado"])))
        if n_est >= 8:
            # palabras largas: tabla y ejemplos uno debajo del otro, a todo el ancho
            partes.append("<div>%s</div><div>%s</div>" % (tabla(a), ejemplos(a)))
        else:
            partes.append("<div class='cols'><div>%s</div><div>%s</div></div>" % (tabla(a), ejemplos(a)))
        partes.append("</div>")
partes.append("</body></html>")
open(SALIDA, "w", encoding="utf-8").write("".join(partes))
print("ok", total)
