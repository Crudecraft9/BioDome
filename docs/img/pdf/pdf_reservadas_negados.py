import os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
IMG = sys.argv[1]
SALIDA = sys.argv[2]

def svg(nombre, completo=False):
    t = open(os.path.join(IMG, nombre + ".svg"), encoding="utf-8").read()
    t = t[t.index("<svg"):]
    if completo:
        t = re.sub(r'width="[^"]*pt" height="[^"]*pt"', 'width="100%"', t, count=1)
    else:
        t = t.replace("<svg ", '<svg style="max-width:100%;height:auto" ', 1)
    return t

CSS = """
@page { size: Letter; margin: 14mm 13mm; }
body { font-family: "Segoe UI", Arial, sans-serif; color: #1d2733; font-size: 10.5pt; line-height: 1.4; }
h1 { font-size: 21pt; margin: 0 0 2px; color: #7a1d14; }
h2 { font-size: 14pt; color: #7a1d14; border-bottom: 2px solid #f2c4bf; padding-bottom: 3px; margin: 14px 0 6px; }
h2.top { margin-top: 0; }
h3 { font-size: 11pt; margin: 8px 0 2px; }
.sub { color: #5b6b7a; margin: 0 0 12px; }
.pag { page-break-after: always; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 10px; }
td, th { border: 1px solid #d8d2cf; padding: 4px 7px; text-align: left; vertical-align: top; }
th { background: #fbefed; }
code { font-family: Consolas, monospace; background: #f3f1f0; padding: 0 3px; border-radius: 3px; }
.f { text-align: center; font-size: 12.5pt; margin: 6px 0; }
.nota { background: #fbf6f5; border-left: 4px solid #c0392b; padding: 6px 10px; margin: 8px 0; }
.ok { background: #f3faf5; border-left: 4px solid #3f9e63; padding: 6px 10px; margin: 8px 0; }
.ley { font-size: 9pt; color: #5b6b7a; }
.par { display: flex; gap: 14px; } .par > div { flex: 1; }
.full svg { max-height: 640px; }
.si { color: #1a7f45; font-weight: 600; } .no { color: #b42318; font-weight: 600; }
"""

html = """<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<title>BioDome (BDL) · AFD negados de palabras reservadas</title><style>""" + CSS + """</style></head><body>

<div class="pag">
<h1>Autómatas negados (complemento)</h1>
<p class="sub">BioDome (BDL) · Palabras reservadas · Teorema de De Morgan · Lenguajes y Autómatas I</p>

<h2 class="top">1. Cómo se niega un AFD</h2>
<p>Si M = (Q, Σ, δ, q0, F) reconoce L, su complemento <b>¬M</b> reconoce <b>¬L = Σ* − L</b> en dos pasos:</p>
<ol>
<li><b>Completar</b> el AFD. Cada transición que falta va a un estado <b>sumidero</b> del que ya no se sale. Sin este paso la negación sale mal: una cadena que se «atora» no llega a ningún estado y no se podría aceptar.</li>
<li><b>Intercambiar</b> finales y no finales: <b>F' = Q − F</b>. Q, Σ, δ y q0 se quedan igual.</li>
</ol>

<h2>2. Teorema de De Morgan aplicado a las 23 palabras</h2>
<p>El lenguaje de las palabras reservadas es la <b>unión</b> de 23 lenguajes de una sola palabra:</p>
<p class="f">L<sub>PR</sub> = {dome} ∪ {sensor} ∪ {actuator} ∪ … ∪ {false}</p>
<p>Por De Morgan, la negación de la unión es la <b>intersección de las negaciones</b>:</p>
<p class="f"><b>¬L<sub>PR</sub> = ¬{dome} ∩ ¬{sensor} ∩ ¬{actuator} ∩ … ∩ ¬{false}</b></p>
<p>Es decir: una cadena <i>no es palabra reservada</i> si no es <code>dome</code> <b>y</b> no es <code>sensor</code> <b>y</b> … <b>y</b> no es <code>false</code>.</p>

<h3>Ejemplo con una sola palabra: {if} y ¬{if}</h3>
<div class="par">
<div><p class="ley"><b>{if} completo</b>: acepta sólo en <code>p2</code>. <code>pM</code> es el sumidero.</p>""" + svg("afd-neg-if-original") + """</div>
<div><p class="ley"><b>¬{if}</b>: se intercambian finales. Ahora acepta en <code>p0</code>, <code>p1</code> y <code>pM</code> y rechaza en <code>p2</code>.</p>""" + svg("afd-neg-if") + """</div>
</div>
<p>Las otras 22 palabras se niegan igual. Al <b>intersecar</b> los 23 autómatas negados (construcción producto: se acepta sólo si los 23 aceptan) se obtiene exactamente el <b>árbol de la página siguiente con los finales intercambiados</b>. Por eso basta con negar el árbol completo.</p>
</div>

<div class="pag">
<h2 class="top">3. ¬L<sub>PR</sub>: el árbol negado</h2>
<p class="ley">Círculo doble = acepta («no es palabra reservada»). En rojo, los 23 estados que <b>ahora rechazan</b> (antes devolvían <code>PR_*</code>). Las flechas que faltan van al sumidero <code>q1</code>, que acepta; no se dibujan aquí, pero sí en la rama <code>l</code> de la página siguiente.</p>
<p class="f" style="font-size:11pt">¬M<sub>PR</sub> = (Q, Σ, δ, q0, F') con <b>F' = Q − F<sub>PR</sub></b>: 96 de los 119 estados aceptan y sólo los 23 rojos rechazan.</p>
<div class="full">""" + svg("afd-neg-reservadas-completo", True) + """</div>
</div>

<div class="pag">
<h2 class="top">4. Rama <code>l</code> negada, con el sumidero</h2>
<p class="ley"><code>q1</code> es el sumidero: cualquier carácter sin flecha propia (letra, dígito o símbolo) lleva ahí y la cadena ya no puede ser reservada.</p>
""" + svg("afd-neg-reservadas-light") + """
<h3>Recorridos en ¬L<sub>PR</sub></h3>
<table>
<tr><th>Entrada</th><th>Recorrido</th><th>¬L<sub>PR</sub></th></tr>
<tr><td><code>light</code></td><td>q0 → q69 → q70 → q71 → q72 → <b>q73</b></td><td class="no">rechaza (es reservada)</td></tr>
<tr><td><code>lig</code></td><td>q0 → q69 → q70 → <b>q71</b></td><td class="si">acepta</td></tr>
<tr><td><code>lights</code></td><td>… → q73 –<code>s</code>→ <b>q1</b></td><td class="si">acepta</td></tr>
<tr><td><code>Log</code></td><td>q0 –<code>L</code>→ <b>q1</b> (distingue mayúsculas)</td><td class="si">acepta</td></tr>
<tr><td><code>log</code></td><td>q0 → q69 → q77 → <b>q78</b></td><td class="no">rechaza (es reservada)</td></tr>
</table>
</div>

<div class="pag">
<h2 class="top">5. Negar el autómata de palabra: aquí están los errores</h2>
<p>Lo que el lexer reconoce como palabra (ID o reservada) es L<sub>palabra</sub> = <code>L (L | D)*</code>. Los estados <code>q1 … q117</code> se comportan igual para este lenguaje, así que el AFD mínimo tiene 3 estados. Se completa con un estado de <b>error</b>, <code>q118</code>:</p>
<div class="par">
<div><p class="ley"><b>L<sub>palabra</sub></b>: acepta en <code>q1…q117</code>.</p>""" + svg("afd-neg-palabra-original") + """</div>
<div><p class="ley"><b>¬L<sub>palabra</sub></b>: F' = {<code>q0</code>, <code>q118</code>}. Acepta la cadena vacía y todo lo que cae en el error.</p>""" + svg("afd-neg-palabra") + """</div>
</div>
<p class="ley"><code>símbolo</code> = cualquier carácter que no es letra, dígito ni <code>_</code> (por ejemplo <code>#</code>, <code>$</code>, <code>!</code>).</p>

<h3>De Morgan para el identificador</h3>
<p class="f">L<sub>ID</sub> = L<sub>palabra</sub> ∩ ¬L<sub>PR</sub> &nbsp;&nbsp;⇒&nbsp;&nbsp; <b>¬L<sub>ID</sub> = ¬L<sub>palabra</sub> ∪ L<sub>PR</sub></b></p>
<p>Una cadena <b>no es ID</b> si <b>no es palabra</b> (cae en <code>q118</code>) <b>o</b> si <b>es reservada</b>. Esto es justo la regla de las diapositivas: «una palabra reservada no puede usarse como nombre».</p>

<h2>6. ¿Qué errores se detectan con esto?</h2>
<table>
<tr><th>Entrada</th><th>¬L<sub>PR</sub></th><th>¬L<sub>palabra</sub></th><th>Qué hace el analizador léxico</th></tr>
<tr><td><code>dome</code></td><td class="no">rechaza</td><td class="no">rechaza</td><td><code>PR_DOME</code>: correcto</td></tr>
<tr><td><code>Dome</code>, <code>sensorAgua</code>, <code>co</code></td><td class="si">acepta</td><td class="no">rechaza</td><td><code>ID</code>: correcto, no es error</td></tr>
<tr><td><code>sensr</code>, <code>actvate</code></td><td class="si">acepta</td><td class="no">rechaza</td><td><code>ID</code>. <b>No es error léxico</b>: el sintáctico lo detecta después («se esperaba sensor»)</td></tr>
<tr><td><code>$</code>, <code>#</code></td><td class="si">acepta</td><td class="si">acepta (q118)</td><td><b>Error léxico: carácter no reconocido</b></td></tr>
<tr><td><code>temp#</code></td><td class="si">acepta</td><td class="si">acepta (q118)</td><td><code>ID temp</code> y después <b>error</b> en <code>#</code> (coincidencia más larga)</td></tr>
<tr><td><code>1abc</code></td><td class="si">acepta</td><td class="si">acepta (q118)</td><td>No es palabra porque empieza con dígito; lo procesa el autómata de números</td></tr>
</table>
<div class="nota"><b>Conclusión:</b> el complemento de las reservadas (¬L<sub>PR</sub>) <b>no</b> detecta errores: sólo dice «esto no es reservada», o sea, es un ID. El error léxico real sale de ¬L<sub>palabra</sub> cuando se llega a <code>q118</code> por un <b>símbolo que no pertenece a BDL</b>. Si una palabra reservada está mal escrita (<code>sensr</code>), el léxico la acepta como ID y el error lo encuentra el <b>analizador sintáctico</b>.</div>
</div>
</body></html>"""
open(SALIDA, "w", encoding="utf-8").write(html)
print("ok", SALIDA)
