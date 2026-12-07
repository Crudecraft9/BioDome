import os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
IMG = sys.argv[1]
SALIDA = sys.argv[2]

def svg(nombre):
    t = open(os.path.join(IMG, nombre + ".svg"), encoding="utf-8").read()
    t = t[t.index("<svg"):]
    if nombre == "afd-reservadas-completo":
        t = re.sub(r'width="[^"]*pt" height="[^"]*pt"', 'width="100%"', t, count=1)
    else:
        # misma escala para todas las ramas: tamaño natural, sin pasarse del ancho
        t = t.replace("<svg ", '<svg style="max-width:100%;height:auto" ', 1)
    return t

# tabla de transiciones
filas = [l for l in open(os.path.join(IMG, "afd-reservadas-tabla.md"), encoding="utf-8") if l.startswith("| q")]
celdas = []
for f in filas:
    p = [x.strip() for x in f.strip().strip("|").split("|")]
    acepta = p[3]
    clase = ' class="fin"' if acepta != "No" else ""
    celdas.append("<tr%s><td>%s</td><td><code>%s</code></td><td>%s</td><td>%s</td></tr>"
                  % (clase, p[0], p[1].strip("`"), p[2], acepta if acepta != "No" else "—"))
tercio = (len(celdas) + 2) // 3
cab = "<tr><th>Estado</th><th>Lee</th><th>Va a</th><th>Acepta</th></tr>"
tablas = "".join('<table class="tt">%s%s</table>' % (cab, "".join(celdas[i:i + tercio]))
                 for i in range(0, len(celdas), tercio))

grupos = [("a", "actuator · activate · alert · and"), ("c", "co2"), ("d", "deactivate · dome"),
          ("e", "else · every"), ("f", "false"), ("h", "humidity"), ("i", "if · irrigation"),
          ("l", "light · lighting · log"), ("n", "not"), ("o", "or"), ("s", "sensor · soil"),
          ("t", "temperature · true"), ("v", "ventilation")]
bloques = ""
for (letra, palabras) in grupos:
    bloques += '<div class="grupo"><h3>Rama <code>%s</code> <span>%s</span></h3>%s</div>' % (letra, palabras, svg("afd-reservadas-" + letra))

html = """<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<title>BioDome (BDL) · AFD de palabras reservadas</title>
<style>
@page { size: Letter; margin: 14mm 13mm; }
body { font-family: "Segoe UI", Arial, sans-serif; color: #1d2733; font-size: 10.5pt; line-height: 1.4; }
h1 { font-size: 21pt; margin: 0 0 2px; color: #14532d; }
h2 { font-size: 14pt; color: #14532d; border-bottom: 2px solid #b7dfc4; padding-bottom: 3px; margin-top: 0; }
h3 { font-size: 11pt; margin: 6px 0 2px; } h3 span { font-weight: normal; color: #5b6b7a; font-size: 9.5pt; margin-left: 6px; }
.sub { color: #5b6b7a; margin: 0 0 14px; }
.pag { page-break-after: always; }
table.def, table.ej { border-collapse: collapse; width: 100%; margin: 8px 0 12px; }
table.def td, table.def th, table.ej td, table.ej th { border: 1px solid #cfd8e0; padding: 4px 7px; text-align: left; vertical-align: top; }
th { background: #eef5f0; }
code { font-family: Consolas, monospace; background: #f1f4f7; padding: 0 3px; border-radius: 3px; }
.nota { background: #f6faf7; border-left: 4px solid #3f9e63; padding: 6px 10px; margin: 8px 0; }
.grupo { break-inside: avoid; margin-bottom: 8px; }
.grupo svg { max-height: 330px; }
.full svg { max-height: 640px; }
.ley { font-size: 9pt; color: #5b6b7a; }
.tablas { display: flex; gap: 8px; align-items: flex-start; }
table.tt { border-collapse: collapse; font-size: 7.6pt; flex: 1; }
table.tt td, table.tt th { border: 1px solid #d5dde4; padding: 1px 4px; }
table.tt tr.fin td { background: #e3f5ea; font-weight: 600; }
</style></head><body>

<div class="pag">
<h1>AFD de palabras reservadas</h1>
<p class="sub">BioDome (BDL) · Lenguajes y Autómatas I · Analizador léxico</p>
<h2>Definición formal</h2>
<p>Un solo autómata finito determinista reconoce las <b>23 palabras reservadas</b> de BDL. Todas parten del estado inicial <code>q0</code> y comparten camino mientras empiezan con las mismas letras (árbol de prefijos).</p>
<p style="text-align:center;font-size:13pt"><b>M = (Q, Σ, δ, q0, F)</b></p>
<table class="def">
<tr><th>Q</th><td><code>q0</code> inicial · <code>q1</code> identificador (ID) · <code>q2 … q117</code> estados del árbol → <b>118 estados</b></td></tr>
<tr><th>Σ</th><td><code>L</code> = letra <code>[A-Za-z]</code> o <code>_</code> · <code>D</code> = dígito <code>[0-9]</code></td></tr>
<tr><th>q0</th><td>Estado inicial</td></tr>
<tr><th>F</th><td>Los <b>23 estados</b> donde termina una palabra reservada (uno por token <code>PR_*</code>) y <code>q1</code> (ID)</td></tr>
<tr><th>δ</th><td>Las flechas del árbol (tabla completa en la última página) más la regla «otro»</td></tr>
</table>
<div class="nota"><b>Regla «otro»:</b> desde cualquier estado del árbol, una <code>L</code> o <code>D</code> que no tenga flecha lleva a <code>q1</code> (ID). En <code>q1</code> se queda con <code>L</code> o <code>D</code>.<br>
<b>Al llegar un delimitador</b> (espacio, <code>{</code>, <code>;</code>, <code>(</code>…): si el estado tiene token <code>PR_*</code> se devuelve ese token; en cualquier otro caso se devuelve <code>ID</code>.</div>
<h2>Ejemplos de recorrido</h2>
<table class="ej">
<tr><th>Entrada</th><th>Recorrido</th><th>Token</th></tr>
<tr><td><code>light</code></td><td>q0 → q69 → q70 → q71 → q72 → <b>q73</b></td><td><code>PR_LIGHT</code></td></tr>
<tr><td><code>lighting</code></td><td>… → q73 → q74 → q75 → <b>q76</b> (sigue después de un final)</td><td><code>PR_LIGHTING</code></td></tr>
<tr><td><code>log</code></td><td>q0 → q69 → q77 → <b>q78</b></td><td><code>PR_LOG</code></td></tr>
<tr><td><code>sensorAgua</code></td><td>q0 → q84 → … → <b>q89</b> (<code>sensor</code>) → con <code>A</code> pasa a <b>q1</b></td><td><code>ID</code></td></tr>
<tr><td><code>Dome</code></td><td>q0 → con <code>D</code> pasa a <b>q1</b> (distingue mayúsculas)</td><td><code>ID</code></td></tr>
<tr><td><code>co</code></td><td>q0 → q21 → q22 (no es final)</td><td><code>ID</code></td></tr>
</table>
<div class="nota"><b>En el código:</b> el lexer no programa los 118 estados. <code>Lexer.leerPalabra()</code> usa el AFD de identificador <code>L (L | D)*</code> (2 estados) y después <code>PalabrasReservadas.buscar()</code>. Reconoce exactamente el mismo lenguaje que este árbol.</div>
</div>

<div class="pag">
<h2>Diagrama completo</h2>
<p class="ley">Círculo doble = estado de aceptación (en verde, el token que devuelve). Por claridad no se dibujan las flechas «otro» hacia <code>q1</code>; se muestran en la página siguiente con la rama <code>l</code>.</p>
<div class="full">""" + svg("afd-reservadas-completo") + """</div>
</div>

<div class="pag">
<h2>Ejemplo completo: rama <code>l</code> con el estado ID</h2>
<p class="ley">Las flechas punteadas son la regla «otro»: cualquier letra, dígito o <code>_</code> sin flecha propia lleva a <code>q1</code>. Así <code>lights</code>, <code>logger</code> o <code>lo</code> terminan como <code>ID</code>.</p>
<div class="grupo">""" + svg("afd-reservadas-ejemplo-light") + """</div>
""" + bloques[:0] + """
</div>

<h2>Diagramas por rama</h2>
""" + bloques + """

<div style="page-break-before: always"></div>
<h2>Tabla de transiciones</h2>
<p class="ley">Sólo se listan las flechas del árbol; cualquier otra <code>L</code> o <code>D</code> va a <code>q1</code>. Las filas en verde son estados de aceptación.</p>
<div class="tablas">""" + tablas + """</div>
</body></html>"""
open(SALIDA, "w", encoding="utf-8").write(html)
print("ok", SALIDA)
