import os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
IMG = sys.argv[1]
SALIDA = sys.argv[2]

def svg(nombre, alto=None):
    t = open(os.path.join(IMG, nombre + ".svg"), encoding="utf-8").read()
    t = t[t.index("<svg"):]
    estilo = "max-width:100%;height:auto"
    if alto:
        estilo += ";max-height:%dpx" % alto
    return '<div class="dia">' + t.replace("<svg ", '<svg style="%s" ' % estilo, 1) + "</div>"

CSS = """
@page { size: Letter; margin: 13mm 13mm; }
body { font-family: "Segoe UI", Arial, sans-serif; color: #1d2733; font-size: 10pt; line-height: 1.38; }
h1 { font-size: 21pt; margin: 0 0 2px; color: #14532d; }
h2 { font-size: 13.5pt; color: #14532d; border-bottom: 2px solid #b7dfc4; padding-bottom: 3px; margin: 12px 0 6px; }
h2.top { margin-top: 0; }
.sub { color: #5b6b7a; margin: 0 0 10px; }
.pag { page-break-after: always; }
table { border-collapse: collapse; width: 100%; margin: 5px 0 9px; font-size: 9pt; }
td, th { border: 1px solid #cfd8e0; padding: 3px 6px; text-align: left; vertical-align: top; }
th { background: #eef5f0; }
td.f { background: #e3f5ea; font-weight: 600; }
code, pre { font-family: Consolas, monospace; }
code { background: #f1f4f7; padding: 0 3px; border-radius: 3px; }
pre { background: #f6f8fa; border: 1px solid #e3e8ee; padding: 7px 10px; font-size: 9pt; margin: 5px 0 9px; }
.er { font-family: Consolas, monospace; background: #f6faf7; border-left: 4px solid #3f9e63; padding: 5px 10px; margin: 6px 0; font-size: 9.5pt; }
.nota { background: #fff8ec; border-left: 4px solid #c47a1a; padding: 5px 10px; margin: 6px 0; font-size: 9.5pt; }
.ley { font-size: 8.8pt; color: #5b6b7a; }
.dia { text-align: center; margin: 4px 0; }
.compacta { font-size: 8.4pt; margin-bottom: 4px; } .compacta td, .compacta th { padding: 1px 5px; }
.par { display: flex; gap: 14px; } .par > div { flex: 1; }
"""

def c(x):  # celda de código
    return "<code>%s</code>" % x

html = """<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<title>BioDome (BDL) · Alfabeto, ER y autómatas de tokens</title><style>""" + CSS + """</style></head><body>

<div class="pag">
<h1>Alfabeto, expresiones regulares y autómatas</h1>
<p class="sub">BioDome (BDL) · Analizador léxico · Lenguajes y Autómatas I · basado en la tabla de tokens de la presentación</p>

<h2 class="top">1. Alfabeto Σ</h2>
<pre>Σ = letras ∪ dígitos ∪ espacios ∪ símbolos
letras   = { A … Z, a … z, _ }          dígitos  = { 0 … 9 }
espacios = { ' ', \\t, \\r, \\n }         símbolos = { { } ( ) ; , = &lt; &gt; ! + - * / @ " . % \\ }</pre>
<p>Dentro de un texto <code>"…"</code> o de un comentario <code>// …</code> se permite cualquier carácter excepto el salto de línea; dentro de <code>/* … */</code>, cualquier carácter <b>incluido</b> el salto de línea. Fuera de ellos, un carácter que no está en Σ (<code>#</code>, <code>$</code>, <code>?</code>…) es <b>error léxico: carácter no reconocido</b>.</p>

<h2>2. Definiciones regulares</h2>
<pre>L → [A-Za-z_]     D → [0-9]     M → [A-Z]     num → D+     frac → \\. num     unidadT → ms | s | min | h
escape → \\\\ ( " | \\\\ | n | t )      (solo esos cuatro; cualquier otro es LEX-006)</pre>

<h2>3. Expresión regular por token</h2>
<table class="compacta">
<tr><th>Token</th><th>Expresión regular</th><th>Válidos</th><th>No forman el token</th></tr>
<tr><td>PR_* (23)</td><td>""" + c("dome | sensor | … | false") + """</td><td>dome, if, co2</td><td>Dome, sensorAgua</td></tr>
<tr><td>ID</td><td>""" + c("L (L | D)*") + """</td><td>Tropical01, _tmp</td><td>1abc</td></tr>
<tr><td>LIT_ENTERO</td><td>""" + c("num") + """</td><td>25, 400</td><td>-5, 2a</td></tr>
<tr><td>LIT_REAL</td><td>""" + c("num frac") + """</td><td>25.5</td><td>25., .5</td></tr>
<tr><td>LIT_TEMP</td><td>""" + c("num frac? C") + """</td><td>30C, 25.5C</td><td>30c, 30 C</td></tr>
<tr><td>LIT_HUMEDAD</td><td>""" + c("num frac? %") + """</td><td>40%, 80.5%</td><td>40 %</td></tr>
<tr><td>LIT_TIEMPO</td><td>""" + c("num unidadT") + """</td><td>10min, 500ms, 5s, 2h</td><td>1.5h, 10m</td></tr>
<tr><td>LIT_LUZ</td><td>""" + c("num frac? lx") + """</td><td>500lx, 250.5lx</td><td>500LX, 500.lx</td></tr>
<tr><td>LIT_CO2</td><td>""" + c("num ppm") + """</td><td>800ppm</td><td>800.5ppm, 800p</td></tr>
<tr><td>LIT_UBICACION</td><td>""" + c("@ M+ D+") + """</td><td>@A1, @AA10</td><td>@, @A, @1, @a1</td></tr>
<tr><td>LIT_TEXTO</td><td>""" + c('" ( [^"\\\\\\n] | \\\\ ["\\\\nt] )* "') + """</td><td>"Alerta", "a\\tb"</td><td>"Alerta (sin cierre), "a\\x" (escape)</td></tr>
<tr><td>OP_REL</td><td>""" + c("&lt;= | &gt;= | == | != | &lt; | &gt;") + """</td><td>&gt;=, ==</td><td>!, =&gt;</td></tr>
<tr><td>OP_ASIG · OP_DIR</td><td>""" + c("=") + " · " + c("-&gt;") + """</td><td>= · -&gt;</td><td>- &gt;</td></tr>
<tr><td>OP_ARIT</td><td>""" + c("\\+ | - | \\* | /") + """</td><td>+ - * /</td><td>—</td></tr>
<tr><td>Delimitadores</td><td>""" + c("\\{ | \\} | \\( | \\) | ; | ,") + """</td><td>{ } ( ) ; ,</td><td>—</td></tr>
<tr><td>COMENTARIO (descarta)</td><td>""" + c("// [^\\n]*") + """</td><td>// nota</td><td>/ nota</td></tr>
<tr><td>COMENTARIO_BLOQUE (descarta)</td><td>""" + c("/\\* ( [^*] | \\*+ [^*/] )* \\*+ /") + """</td><td>/* a ↵ b */</td><td>/* sin cierre</td></tr>
<tr><td>ESPACIO (descarta)</td><td>""" + c("[ \\t\\r\\n]+") + """</td><td>espacios</td><td>—</td></tr>
</table>
<div class="er">L(BDL) = ( L(PR) ∪ L(ID) ∪ L(LIT_*) ∪ L(OP_*) ∪ L(delim) ∪ L(COMENTARIO) ∪ L(COM_BLOQUE) ∪ L(ESPACIO) )*<br>
Reglas: coincidencia más larga · empate → gana la reservada · si se atora, retrocede al último aceptado.</div>
<div class="nota"><b>Confirmado (2026-12-04): se quedan así</b> y los detecta el sintáctico: <code>10sensor</code> → <code>10s</code> + <code>ensor</code> · <code>30Celsius</code> → <code>30C</code> + <code>elsius</code> · <code>30c</code> → <code>30</code> + <code>c</code> · <code>1.5h</code> → <code>1.5</code> + <code>h</code> · <code>-5</code> → <code>-</code> + <code>5</code>.</div>
</div>

<div class="pag">
<h2 class="top">4. AFD de números y unidades (q119 – q126, q149 – q153)</h2>
<p>Un solo autómata, porque <code>LIT_ENTERO</code>, <code>LIT_REAL</code>, <code>LIT_TEMP</code>, <code>LIT_HUMEDAD</code>, <code>LIT_TIEMPO</code>, <code>LIT_LUZ</code> y <code>LIT_CO2</code> empiezan igual: con dígitos.</p>
""" + svg("afd-numeros", 265) + """
<table>
<tr><th>Estado</th><th>D</th><th>.</th><th>C</th><th>%</th><th>s, h</th><th>m</th><th>i</th><th>n</th><th>l</th><th>x</th><th>p</th><th>Acepta</th></tr>
<tr><td>→ q0</td><td>q119</td><td colspan="10"></td><td>No</td></tr>
<tr><td class="f">q119</td><td>q119</td><td>q120</td><td>q122</td><td>q123</td><td>q124</td><td>q125</td><td></td><td></td><td>q149</td><td></td><td>q151</td><td class="f">LIT_ENTERO</td></tr>
<tr><td>q120</td><td>q121</td><td colspan="10"></td><td>No</td></tr>
<tr><td class="f">q121</td><td>q121</td><td></td><td>q122</td><td>q123</td><td></td><td></td><td></td><td></td><td>q149</td><td></td><td></td><td class="f">LIT_REAL</td></tr>
<tr><td class="f">q122</td><td colspan="11"></td><td class="f">LIT_TEMP</td></tr>
<tr><td class="f">q123</td><td colspan="11"></td><td class="f">LIT_HUMEDAD</td></tr>
<tr><td class="f">q124</td><td colspan="11"></td><td class="f">LIT_TIEMPO</td></tr>
<tr><td>q125</td><td></td><td></td><td></td><td></td><td>s → q124</td><td></td><td>q126</td><td></td><td></td><td></td><td></td><td>No</td></tr>
<tr><td>q126</td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td>q124</td><td></td><td></td><td></td><td>No</td></tr>
<tr><td>q149</td><td colspan="9"></td><td>q150</td><td></td><td>No</td></tr>
<tr><td class="f">q150</td><td colspan="11"></td><td class="f">LIT_LUZ</td></tr>
<tr><td>q151</td><td colspan="10"></td><td>q152</td><td>No</td></tr>
<tr><td>q152</td><td colspan="5"></td><td>q153</td><td colspan="5"></td><td>No</td></tr>
<tr><td class="f">q153</td><td colspan="11"></td><td class="f">LIT_CO2</td></tr>
</table>
<table>
<tr><th>Entrada</th><th>Recorrido</th><th>Resultado</th></tr>
<tr><td>25.5C</td><td>q0 → q119 → q119 → q120 → q121 → q122</td><td>LIT_TEMP</td></tr>
<tr><td>10min</td><td>q0 → q119 → q119 → q125 → q126 → q124</td><td>LIT_TIEMPO</td></tr>
<tr><td>500ms</td><td>q0 → q119 ×3 → q125 → q124</td><td>LIT_TIEMPO</td></tr>
<tr><td>10m</td><td>… → q125 se atora → retrocede a q119</td><td>LIT_ENTERO 10 + ID m</td></tr>
<tr><td>25.</td><td>… → q120 se atora</td><td>❌ literal real incompleto</td></tr>
<tr><td>500lx</td><td>q0 → q119 ×3 → q149 → q150</td><td>LIT_LUZ</td></tr>
<tr><td>800ppm</td><td>q0 → q119 ×3 → q151 → q152 → q153</td><td>LIT_CO2</td></tr>
</table>
</div>

<div class="pag">
<h2 class="top">5. AFD de ubicación (q127 – q129)</h2>
<div class="er">LIT_UBICACION = @ M+ D+</div>
""" + svg("afd-ubicacion", 95) + """
<table>
<tr><th>Estado</th><th>@</th><th>M</th><th>D</th><th>Acepta</th></tr>
<tr><td>→ q0</td><td>q127</td><td></td><td></td><td>No</td></tr>
<tr><td>q127</td><td></td><td>q128</td><td></td><td>No</td></tr>
<tr><td>q128</td><td></td><td>q128</td><td>q129</td><td>No</td></tr>
<tr><td class="f">q129</td><td></td><td></td><td>q129</td><td class="f">LIT_UBICACION</td></tr>
</table>
<p class="ley">✅ <code>@A1</code>, <code>@AA10</code> · ❌ <code>@</code>, <code>@A</code>, <code>@1</code>, <code>@a1</code> se atoran en q127 o q128 → ubicación mal formada.</p>

<h2>6. AFD de texto (q130 – q132)</h2>
<div class="er">LIT_TEXTO = " ( [^"\\\\\\n] | \\\\ ["\\\\nt] )* " &nbsp;·&nbsp; escapes válidos: \\" \\\\ \\n \\t</div>
""" + svg("afd-texto", 140) + """
<table>
<tr><th>Estado</th><th>"</th><th>\\</th><th>n t</th><th>\\n (salto)</th><th>otro</th><th>Acepta</th></tr>
<tr><td>→ q0</td><td>q130</td><td></td><td></td><td></td><td></td><td>No</td></tr>
<tr><td>q130</td><td>q132</td><td>q131</td><td>q130</td><td>—</td><td>q130</td><td>No</td></tr>
<tr><td>q131</td><td>q130</td><td>q130</td><td>q130</td><td>—</td><td>—</td><td>No</td></tr>
<tr><td class="f">q132</td><td></td><td></td><td></td><td></td><td></td><td class="f">LIT_TEXTO</td></tr>
</table>
<p class="ley">✅ <code>"Alerta"</code>, <code>"dijo \\"hola\\""</code> · ❌ <code>"Alerta</code> llega al fin de línea en q130 → LEX-002 cadena sin cierre · ❌ <code>"a\\x"</code> se atora en q131 → LEX-006 escape inválido.</p>

<div class="par"><div>
<h2>7. AFD de espacios (q148)</h2>
""" + svg("afd-espacios", 90) + """
<p class="ley">Se descarta; <code>\\n</code> suma una línea y reinicia la columna.</p>
</div><div>

<h2>8. AFD de delimitadores (q142 – q147)</h2>
""" + svg("afd-delimitadores", 115) + """
<p class="ley">No tienen estados intermedios: un carácter, un token.</p>
</div></div>
</div>

<div class="pag">
<h2 class="top">9. AFD de operadores y comentarios (q133 – q141, q154 – q156)</h2>
<p>Un solo autómata, porque varios operadores comparten el primer carácter: <code>&lt;</code> y <code>&lt;=</code>, <code>=</code> y <code>==</code>, <code>-</code> y <code>-&gt;</code>, <code>/</code>, <code>//</code> y <code>/*</code>.</p>
""" + svg("afd-operadores", 380) + """
<table>
<tr><th>Estado</th><th>&lt; &gt;</th><th>=</th><th>!</th><th>-</th><th>&gt; (tras -)</th><th>+</th><th>*</th><th>/</th><th>otro</th><th>Acepta</th></tr>
<tr><td>→ q0</td><td>q133</td><td>q135</td><td>q136</td><td>q137</td><td></td><td>q139</td><td>q139</td><td>q140</td><td></td><td>No</td></tr>
<tr><td class="f">q133</td><td></td><td>q134</td><td colspan="7"></td><td class="f">OP_REL (&lt; &gt;)</td></tr>
<tr><td class="f">q134</td><td colspan="9"></td><td class="f">OP_REL (&lt;= &gt;= == !=)</td></tr>
<tr><td class="f">q135</td><td></td><td>q134</td><td colspan="7"></td><td class="f">OP_ASIG</td></tr>
<tr><td>q136</td><td></td><td>q134</td><td colspan="7"></td><td>No</td></tr>
<tr><td class="f">q137</td><td colspan="4"></td><td>q138</td><td colspan="4"></td><td class="f">OP_ARIT (-)</td></tr>
<tr><td class="f">q138</td><td colspan="9"></td><td class="f">OP_DIR</td></tr>
<tr><td class="f">q139</td><td colspan="9"></td><td class="f">OP_ARIT (+ *)</td></tr>
<tr><td class="f">q140</td><td colspan="6"></td><td>q154</td><td>q141</td><td></td><td class="f">OP_ARIT (/)</td></tr>
<tr><td class="f">q141</td><td colspan="9">q141 con todo menos \\n</td><td class="f">COMENTARIO</td></tr>
<tr><td>q154</td><td colspan="6">q154</td><td>q155</td><td>q154</td><td>q154 (incl. \\n)</td><td>No</td></tr>
<tr><td>q155</td><td colspan="6">q154</td><td>q155</td><td>q156</td><td>q154 (incl. \\n)</td><td>No</td></tr>
<tr><td class="f">q156</td><td colspan="9"></td><td class="f">COMENTARIO_BLOQUE</td></tr>
</table>
<p class="ley"><code>q134</code> junta los cuatro operadores de dos caracteres: todos dan <code>OP_REL</code> y no siguen, así que son equivalentes (AFD mínimo). <code>q136</code> (<code>!</code> solo) no acepta → operador incompleto. <code>q154</code>/<code>q155</code> (dentro de <code>/* */</code>) no se atoran con ningún carácter; si se acaba el archivo → LEX-007 comentario sin cierre.</p>

</div>

<div>
<h2 class="top">10. AFD principal combinado (q0 – q156)</h2>
<p>Todos comparten <code>q0</code> y el <b>primer carácter</b> decide el sub-autómata. Como ningún par empieza con el mismo carácter, la unión sigue siendo <b>determinista</b>: 157 estados en total.</p>
""" + svg("afd-principal", 420) + """
<div class="par">
<div><table>
<tr><th>Token</th><th>Estados de aceptación</th></tr>
<tr><td>ID · PR_*</td><td>q1 y árbol · 23 finales de q2–q117</td></tr>
<tr><td>ENTERO · REAL</td><td>q119 · q121</td></tr>
<tr><td>TEMP · HUMEDAD · TIEMPO</td><td>q122 · q123 · q124</td></tr>
<tr><td>LUZ · CO2</td><td>q150 · q153</td></tr>
<tr><td>UBICACION · TEXTO</td><td>q129 · q132</td></tr>
<tr><td>REL · ASIG · DIR</td><td>q133, q134 · q135 · q138</td></tr>
<tr><td>ARIT</td><td>q137, q139, q140</td></tr>
<tr><td>delimitadores</td><td>q142 – q147</td></tr>
<tr><td>se descartan</td><td>q141 (//) · q156 (/* */) · q148 (espacio)</td></tr>
</table></div>
<div><table>
<tr><th>Se atora en…</th><th>Qué hace</th></tr>
<tr><td>q125, q126, q149, q151, q152 (10m, 500l, 800p)</td><td>Retrocede al número</td></tr>
<tr><td>q120 (25.)</td><td>❌ LEX-005 real incompleto</td></tr>
<tr><td>q127, q128 (@A)</td><td>❌ LEX-004 ubicación mal formada</td></tr>
<tr><td>q130, q131 ("Alerta)</td><td>❌ LEX-002 cadena sin cierre</td></tr>
<tr><td>q131 ("a\\x")</td><td>❌ LEX-006 escape inválido</td></tr>
<tr><td>q136 (!)</td><td>❌ LEX-003 operador incompleto</td></tr>
<tr><td>q154, q155 (/* … fin)</td><td>❌ LEX-007 comentario sin cierre</td></tr>
<tr><td>q118 (#, $)</td><td>❌ LEX-001 carácter no reconocido</td></tr>
</table></div>
</div>
<p class="ley">Estos estados son la base del catálogo de errores y de los autómatas negados de cada clase.</p>
</div>
</body></html>"""
open(SALIDA, "w", encoding="utf-8").write(html)
print("ok")
