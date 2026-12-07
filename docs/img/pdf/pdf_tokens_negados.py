import os, sys
sys.stdout.reconfigure(encoding="utf-8")
IMG = sys.argv[1]
SALIDA = sys.argv[2]

def svg(nombre, alto):
    t = open(os.path.join(IMG, nombre + ".svg"), encoding="utf-8").read()
    t = t[t.index("<svg"):]
    return ('<div class="dia">' + t.replace("<svg ", '<svg style="max-width:100%%;height:auto;max-height:%dpx" ' % alto, 1)
            + "</div>")

CSS = """
@page { size: Letter; margin: 13mm 13mm; }
body { font-family: "Segoe UI", Arial, sans-serif; color: #1d2733; font-size: 10pt; line-height: 1.38; }
h1 { font-size: 21pt; margin: 0 0 2px; color: #7a1d14; }
h2 { font-size: 13.5pt; color: #7a1d14; border-bottom: 2px solid #f2c4bf; padding-bottom: 3px; margin: 12px 0 6px; }
h2.top { margin-top: 0; }
.sub { color: #5b6b7a; margin: 0 0 10px; }
.pag { page-break-after: always; }
table { border-collapse: collapse; width: 100%; margin: 5px 0 9px; font-size: 9pt; }
td, th { border: 1px solid #d8d2cf; padding: 3px 6px; text-align: left; vertical-align: top; }
th { background: #fbefed; }
code, pre { font-family: Consolas, monospace; }
code { background: #f3f1f0; padding: 0 3px; border-radius: 3px; }
pre { background: #f6f8fa; border: 1px solid #e3e8ee; padding: 7px 10px; font-size: 9.5pt; margin: 5px 0 9px; }
.nota { background: #fbf6f5; border-left: 4px solid #c0392b; padding: 5px 10px; margin: 6px 0; }
.ley { font-size: 8.8pt; color: #5b6b7a; }
.dia { text-align: center; margin: 4px 0; }
.err { color: #b42318; font-weight: 600; }
.cod { font-family: Consolas, monospace; font-weight: 700; color: #a35a00; }
.chip { display: inline-block; padding: 0 6px; border-radius: 9px; font-size: 8.5pt; border: 1px solid; margin-right: 4px; }
"""

html = """<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<title>BioDome (BDL) · Autómatas negados de los tokens y errores léxicos</title><style>""" + CSS + """</style></head><body>

<div class="pag">
<h1>Autómatas negados y errores léxicos</h1>
<p class="sub">BioDome (BDL) · Complemento de cada clase de token · Catálogo de errores · Lenguajes y Autómatas I</p>

<h2 class="top">1. Método</h2>
<ol>
<li><b>Completar</b> el autómata. Todo carácter que no tiene flecha va al sumidero <code>q118</code>, del que ya no se sale.</li>
<li><b>Intercambiar</b> finales y no finales: <b>F' = Q − F</b>.</li>
</ol>
<p>El autómata negado acepta todo lo que <b>no</b> forma ese token. En los diagramas, <code>q118</code> se dibuja repetido junto a cada estado para que no se crucen las flechas, pero es <b>un solo estado</b>.</p>
<p class="ley">
<span class="chip" style="color:#b42318;background:#fde2e2">rojo</span>antes aceptaba y ahora rechaza
<span class="chip" style="color:#a35a00;background:#fde7c8">naranja</span>estado de error
<span class="chip" style="color:#1d2733">círculo doble</span>ahora acepta</p>

<h2>2. Resumen por clase</h2>
<table>
<tr><th>Clase</th><th>F (original)</th><th>F' = Q − F</th><th>Estado de error</th><th>Error</th></tr>
<tr><td>Números y unidades</td><td>q119, q121–q124, q150, q153</td><td>q0, q120, q125, q126, q149, q151, q152, q118</td><td>q120</td><td class="cod">LEX-005</td></tr>
<tr><td>Ubicación</td><td>q129</td><td>q0, q127, q128, q118</td><td>q127, q128</td><td class="cod">LEX-004</td></tr>
<tr><td>Texto</td><td>q132</td><td>q0, q130, q131, q118</td><td>q130, q131 · q131</td><td class="cod">LEX-002 · LEX-006</td></tr>
<tr><td>Operadores y comentarios</td><td>q133–q135, q137–q141, q156</td><td>q0, q136, q154, q155, q118</td><td>q136 · q154, q155</td><td class="cod">LEX-003 · LEX-007</td></tr>
<tr><td>Delimitadores</td><td>q142–q147</td><td>q0, q118</td><td>—</td><td>—</td></tr>
<tr><td>AFD principal</td><td>todos los finales</td><td>…</td><td>q0 → q118</td><td class="cod">LEX-001</td></tr>
</table>

<h2>3. Rechazar no siempre es error</h2>
<p>Que una cadena esté en el lenguaje negado solo dice que <b>no es ese token</b>. Cuando el lexer ya no puede avanzar:</p>
<table>
<tr><th>Se detiene en…</th><th>Qué hace</th><th>Ejemplo</th></tr>
<tr><td>Un estado <b>final</b></td><td>Corta ahí; lo que sigue es otro token</td><td><code>25C3</code> → <code>LIT_TEMP 25C</code> + <code>LIT_ENTERO 3</code></td></tr>
<tr><td>Un <b>no final</b>, pero antes pasó por un final (q125, q126, q149, q151, q152)</td><td><b>Retrocede</b> al último final</td><td><code>10m</code> → <code>LIT_ENTERO 10</code> + <code>ID m</code></td></tr>
<tr><td>Un <b>estado de error</b> (naranja)</td><td class="err">Error léxico</td><td><code>25.</code> → LEX-005</td></tr>
</table>
<div class="nota">Por eso el complemento de las <b>palabras reservadas</b> no da errores: todo lo que rechaza es un <code>ID</code> válido. Los errores léxicos salen de los complementos de <b>números, ubicación, texto y operadores</b>, y del carácter fuera de Σ.</div>
</div>

<div class="pag">
<h2 class="top">4. ¬ Números y unidades → LEX-005</h2>
""" + svg("afd-neg-numeros", 430) + """
<p class="ley"><code>q120</code> (<code>25.</code>) acepta en el negado y es estado de error: un punto sin decimales. <code>q125</code>, <code>q126</code>, <code>q149</code>, <code>q151</code> y <code>q152</code> también aceptan, pero <b>no</b> son error: el lexer retrocede (<code>10m</code>, <code>10mi</code>, <code>500l</code>, <code>800p</code>, <code>800pp</code>).</p>

<h2>5. ¬ Ubicación → LEX-004</h2>
""" + svg("afd-neg-ubicacion", 220) + """
<p class="ley"><code>@</code> se atora en q127 y <code>@A</code> o <code>@AB</code> en q128: ubicación mal formada. <code>@a1</code> también, porque <code>a</code> no es mayúscula.</p>
</div>

<div class="pag">
<h2 class="top">6. ¬ Texto → LEX-002 y LEX-006</h2>
""" + svg("afd-neg-texto", 260) + """
<p class="ley">Si llega un salto de línea o el fin del archivo en q130 o q131, el texto nunca se cerró: <code>"Alerta</code> → LEX-002. Si en q131 (después de <code>\\</code>) llega algo que no es <code>"</code> <code>\\</code> <code>n</code> <code>t</code>: <code>"a\\x"</code> → LEX-006 escape inválido.</p>
</div>

<div class="pag">
<h2 class="top">7. ¬ Operadores y comentarios → LEX-003 y LEX-007</h2>
""" + svg("afd-neg-operadores", 760) + """
<p class="ley"><code>q136</code> (<code>!</code> sin <code>=</code>) es LEX-003. <code>q154</code> y <code>q155</code> (dentro de <code>/* */</code>) tienen flecha para todos los caracteres, así que no van a q118; solo son error si <b>se acaba el archivo</b> → LEX-007. Los estados finales originales ahora rechazan.</p>
</div>

<div class="pag">
<h2 class="top">8. ¬ Delimitadores</h2>
""" + svg("afd-neg-delimitadores", 190) + """
<p class="ley">No produce errores: cada delimitador es un solo carácter y nunca se queda a medias.</p>

<h2>9. Catálogo de errores léxicos</h2>
<table>
<tr><th>Código</th><th>Error</th><th>Se detecta en</th><th>Ejemplos</th><th>Recuperación</th></tr>
<tr><td class="cod">LEX-001</td><td>Carácter no reconocido</td><td>q0 → q118: carácter fuera de Σ, o <code>.</code> <code>%</code> <code>\\</code> sueltos</td><td><code>#</code> <code>$</code> <code>?</code> <code>.5</code></td><td>Se descarta el carácter</td></tr>
<tr><td class="cod">LEX-002</td><td>Cadena sin cierre</td><td>q130, q131 + salto de línea o fin de archivo</td><td><code>"Alerta</code></td><td>Se descarta hasta el fin de la línea</td></tr>
<tr><td class="cod">LEX-003</td><td>Operador incompleto</td><td>q136 + algo que no es <code>=</code></td><td><code>!</code> <code>! =</code></td><td>Se descarta el <code>!</code></td></tr>
<tr><td class="cod">LEX-004</td><td>Ubicación mal formada</td><td>q127 sin mayúscula · q128 sin dígito</td><td><code>@</code> <code>@A</code> <code>@1</code> <code>@a1</code></td><td>Se descarta lo leído</td></tr>
<tr><td class="cod">LEX-005</td><td>Literal real incompleto</td><td>q120 + algo que no es dígito</td><td><code>25.</code> <code>25.C</code></td><td>Se descarta lo leído</td></tr>
<tr><td class="cod">LEX-006</td><td>Escape inválido</td><td>q131 + algo que no es <code>"</code> <code>\\</code> <code>n</code> <code>t</code></td><td><code>"a\\x"</code> <code>"100\\%"</code></td><td>Se ignora el escape y se sigue dentro del texto</td></tr>
<tr><td class="cod">LEX-007</td><td>Comentario sin cierre</td><td>q154, q155 + fin de archivo</td><td><code>/* nota</code></td><td>Se reporta en el <code>/*</code> y se descarta hasta el fin del archivo</td></tr>
</table>
<p><b>Formato del mensaje:</b></p>
<pre>LEX-005  línea 2, columna 12  Error léxico: literal real incompleto '25.'</pre>
<p>Se reporta la línea y columna del <b>primer carácter</b> del lexema. El lexer <b>no se detiene</b>: reporta, se recupera y sigue, para encontrar todos los errores en una sola pasada.</p>

<h2>10. Lo que NO es error léxico</h2>
<table>
<tr><th>Entrada</th><th>Por qué</th></tr>
<tr><td><code>sensr</code>, <code>actvate</code></td><td>Es un <code>ID</code> válido. El <b>sintáctico</b> detecta que ahí iba <code>sensor</code>.</td></tr>
<tr><td><code>Dome</code> · <code>10m</code> · <code>1abc</code></td><td><code>ID</code> · <code>10</code> + <code>m</code> · <code>1</code> + <code>abc</code></td></tr>
<tr><td><code>temp &gt; "30"</code></td><td>Comparar temperatura con texto es error <b>semántico</b>.</td></tr>
</table>
</div>

<div>
<h2 class="top">11. Ejemplo completo: un error de cada tipo</h2>
<pre>1  sensor temperature temp @A;
2  if (temp &gt; 25. and humedad ! 40%) {
3      alert "Calor;
4  }
5  x = 5 # comentario
6  log "a\\x b";
7  /* falta cerrar</pre>
<table>
<tr><th>Lín:col</th><th>Lexema</th><th>Resultado</th><th>Lín:col</th><th>Lexema</th><th>Resultado</th></tr>
<tr><td>1:1</td><td><code>sensor</code></td><td>PR_SENSOR</td><td>2:20</td><td><code>humedad</code></td><td>ID</td></tr>
<tr><td>1:8</td><td><code>temperature</code></td><td>PR_TEMPERATURE</td><td>2:28</td><td><code>!</code></td><td class="err">LEX-003 operador incompleto</td></tr>
<tr><td>1:20</td><td><code>temp</code></td><td>ID</td><td>2:30</td><td><code>40%</code></td><td>LIT_HUMEDAD</td></tr>
<tr><td>1:25</td><td><code>@A</code></td><td class="err">LEX-004 ubicación mal formada</td><td>2:33</td><td><code>)</code></td><td>PAREN_C</td></tr>
<tr><td>1:27</td><td><code>;</code></td><td>PUNTO_COMA</td><td>2:35</td><td><code>{</code></td><td>LLAVE_A</td></tr>
<tr><td>2:1</td><td><code>if</code></td><td>PR_IF</td><td>3:5</td><td><code>alert</code></td><td>PR_ALERT</td></tr>
<tr><td>2:4</td><td><code>(</code></td><td>PAREN_A</td><td>3:11</td><td><code>"Calor;</code></td><td class="err">LEX-002 cadena sin cierre</td></tr>
<tr><td>2:5</td><td><code>temp</code></td><td>ID</td><td>4:1</td><td><code>}</code></td><td>LLAVE_C</td></tr>
<tr><td>2:10</td><td><code>&gt;</code></td><td>OP_REL</td><td>5:1 · 5:3 · 5:5</td><td><code>x</code> <code>=</code> <code>5</code></td><td>ID · OP_ASIG · LIT_ENTERO</td></tr>
<tr><td>2:12</td><td><code>25.</code></td><td class="err">LEX-005 real incompleto</td><td>5:7</td><td><code>#</code></td><td class="err">LEX-001 carácter no reconocido</td></tr>
<tr><td>2:16</td><td><code>and</code></td><td>PR_AND</td><td>5:9</td><td><code>comentario</code></td><td>ID (en BDL los comentarios son <code>//</code> y <code>/* */</code>)</td></tr>
<tr><td>6:1</td><td><code>log</code></td><td>PR_LOG</td><td>6:7</td><td><code>\\x</code></td><td class="err">LEX-006 escape inválido</td></tr>
<tr><td>6:5</td><td><code>"a\\x b"</code></td><td>LIT_TEXTO (sí cierra)</td><td>6:12</td><td><code>;</code></td><td>PUNTO_COMA</td></tr>
<tr><td>7:1</td><td><code>/* falta cerrar</code></td><td class="err">LEX-007 comentario sin cierre</td><td></td><td></td><td></td></tr>
</table>
<p><b>Resultado:</b> 7 errores léxicos, uno de cada tipo, y el análisis llega hasta el final del archivo.</p>
</div>
</body></html>"""
open(SALIDA, "w", encoding="utf-8").write(html)
print("ok")
