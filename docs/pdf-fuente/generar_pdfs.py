# Genera los PDF de explicación del lexer y del parser.
#
# Cada .html de esta carpeta es el texto de la explicación. Dentro tiene marcas como
#     <!--CODE lexer/Lexer.java 94 122-->
# que este script reemplaza por esas líneas REALES del archivo .java, con su número
# de línea. Así, si el código cambia, basta con volver a correr el script.
#
# Uso (desde la carpeta BioDome):
#     python docs/pdf-fuente/generar_pdfs.py

import html
import os
import re
import subprocess

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
CODIGO = os.path.join(RAIZ, "backend", "src", "main", "java", "bdl")
SALIDA = os.path.join(RAIZ, "docs")

NAVEGADORES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]

ESTILO = """
@page { size: A4; margin: 16mm 15mm 16mm 15mm; }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #1d2329; }
h1 { font-size: 19pt; color: #14532d; border-bottom: 3px solid #16a34a; padding-bottom: 4px; margin: 22px 0 10px; page-break-after: avoid; }
h1.salto { page-break-before: always; margin-top: 0; }
h2 { font-size: 13.5pt; color: #166534; margin: 18px 0 6px; page-break-after: avoid; }
h3 { font-size: 11.5pt; color: #1f2937; margin: 14px 0 4px; page-break-after: avoid; }
p { margin: 5px 0; }
ul, ol { margin: 4px 0 6px 20px; padding: 0; }
li { margin: 2px 0; }
code { font-family: Consolas, 'Courier New', monospace; font-size: 9.5pt; background: #eef2ef; padding: 0 3px; border-radius: 3px; }
.ln { font-weight: 600; color: #15803d; white-space: nowrap; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 10px; font-size: 9.5pt; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th { background: #dcfce7; color: #14532d; text-align: left; }
th, td { border: 1px solid #c7d2cb; padding: 4px 6px; vertical-align: top; }
.codigo { margin: 6px 0 10px; border: 1px solid #cbd5d0; border-radius: 5px; overflow: hidden; page-break-inside: auto; }
.codigo .archivo { background: #1f2937; color: #e5e7eb; font: 8.5pt Consolas, monospace; padding: 3px 8px; }
.codigo table { margin: 0; border: none; font: 8.4pt/1.35 Consolas, 'Courier New', monospace; }
.codigo td { border: none; padding: 0 6px; white-space: pre-wrap; word-break: break-word; }
.codigo td.n { width: 34px; text-align: right; color: #6b7280; background: #f3f4f6; border-right: 1px solid #d1d5db; user-select: none; }
.codigo tr:nth-child(odd) td.t { background: #fbfcfb; }
.nota { background: #f0fdf4; border-left: 4px solid #16a34a; padding: 6px 10px; margin: 8px 0; page-break-inside: avoid; }
.ojo { background: #fffbeb; border-left: 4px solid #d97706; padding: 6px 10px; margin: 8px 0; page-break-inside: avoid; }
.pregunta { background: #eff6ff; border-left: 4px solid #2563eb; padding: 6px 10px; margin: 8px 0; page-break-inside: avoid; }
pre.diagrama { font: 9pt/1.35 Consolas, monospace; background: #f8faf9; border: 1px solid #d1d5db; border-radius: 5px; padding: 8px 10px; white-space: pre; page-break-inside: avoid; margin: 6px 0 10px; }
.portada { page-break-after: always; height: 250mm; display: flex; flex-direction: column; justify-content: center; text-align: center; }
.portada .titulo { font-size: 30pt; font-weight: 700; color: #14532d; }
.portada .sub { font-size: 15pt; color: #166534; margin-top: 8px; }
.portada .desc { font-size: 11pt; color: #4b5563; margin: 26px auto 0; max-width: 140mm; }
.indice { columns: 2; font-size: 10pt; }
.indice li { break-inside: avoid; }
"""


def leer_lineas(ruta_relativa):
    with open(os.path.join(CODIGO, ruta_relativa), encoding="utf-8") as f:
        return f.read().split("\n")


def bloque_de_codigo(ruta_relativa, desde, hasta):
    lineas = leer_lineas(ruta_relativa)
    if hasta > len(lineas):
        raise ValueError(f"{ruta_relativa} no tiene la línea {hasta}")
    filas = []
    for numero in range(desde, hasta + 1):
        texto = html.escape(lineas[numero - 1]) or " "
        filas.append(f'<tr><td class="n">{numero}</td><td class="t">{texto}</td></tr>')
    titulo = f"{ruta_relativa}  ·  líneas {desde}–{hasta}"
    return f'<div class="codigo"><div class="archivo">{titulo}</div><table>{"".join(filas)}</table></div>'


def archivo_completo(ruta_relativa):
    lineas = leer_lineas(ruta_relativa)
    # el último elemento vacío viene del salto de línea final
    while lineas and lineas[-1] == "":
        lineas.pop()
    return bloque_de_codigo(ruta_relativa, 1, len(lineas))


def armar(nombre_html):
    with open(os.path.join(AQUI, nombre_html), encoding="utf-8") as f:
        texto = f.read()
    texto = re.sub(r"<!--CODE (\S+) (\d+) (\d+)-->",
                   lambda m: bloque_de_codigo(m.group(1), int(m.group(2)), int(m.group(3))), texto)
    texto = re.sub(r"<!--FULL (\S+)-->", lambda m: archivo_completo(m.group(1)), texto)
    return f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{ESTILO}</style></head><body>{texto}</body></html>'


def imprimir(html_final, nombre_pdf):
    temporal = os.path.join(AQUI, "_" + nombre_pdf.replace(".pdf", ".html"))
    with open(temporal, "w", encoding="utf-8") as f:
        f.write(html_final)
    navegador = next(n for n in NAVEGADORES if os.path.exists(n))
    destino = os.path.join(SALIDA, nombre_pdf)
    subprocess.run([navegador, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf=" + destino, "file:///" + temporal.replace("\\", "/")],
                   check=True, capture_output=True, timeout=120)
    os.remove(temporal)
    print("listo:", destino)


# Qué .html se convierte en qué .pdf
DOCUMENTOS = {
    "lexer": ("lexer.html", "explicacion-lexer.pdf"),
    "parser": ("parser.html", "explicacion-parser.pdf"),
    "principiante": ("parser-principiante.html", "explicacion-parser-principiante.pdf"),
}

if __name__ == "__main__":
    # Sin argumentos se generan todos. Con argumentos, solo esos:
    #     python docs/pdf-fuente/generar_pdfs.py principiante
    import sys
    elegidos = sys.argv[1:] or list(DOCUMENTOS)
    for nombre in elegidos:
        fuente, pdf = DOCUMENTOS[nombre]
        imprimir(armar(fuente), pdf)
