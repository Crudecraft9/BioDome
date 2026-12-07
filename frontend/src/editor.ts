// ------------------------------------------------------------------
//  editor.ts — EL EDITOR DE CÓDIGO (panel izquierdo)
// ------------------------------------------------------------------
//
//  El editor es un <textarea> normal, más:
//    - números de línea a la izquierda,
//    - la tecla Tab escribe 4 espacios,
//    - Ctrl + Enter ejecuta el análisis,
//    - una función para mover el cursor a una línea y columna.
// ------------------------------------------------------------------

const areaDeTexto = document.getElementById('codigo') as HTMLTextAreaElement;
const numerosDeLinea = document.getElementById('lineas') as HTMLPreElement;

/** Devuelve el código escrito en el editor. */
export function obtenerCodigo(): string {
  return areaDeTexto.value;
}

/** Reemplaza el contenido del editor. */
export function ponerCodigo(texto: string): void {
  areaDeTexto.value = texto;
  actualizarNumerosDeLinea();
}

/**
 * Prepara el editor.
 * alPresionarCtrlEnter es la función que se ejecuta con Ctrl + Enter (analizar).
 */
export function iniciarEditor(alPresionarCtrlEnter: () => void): void {
  // Al escribir: recalcular los números de línea
  areaDeTexto.addEventListener('input', actualizarNumerosDeLinea);

  // Al desplazar el texto: desplazar los números igual
  areaDeTexto.addEventListener('scroll', function () {
    numerosDeLinea.scrollTop = areaDeTexto.scrollTop;
  });

  // Teclas especiales
  areaDeTexto.addEventListener('keydown', function (evento) {
    if (evento.key === 'Tab') {
      evento.preventDefault(); // que no salte a otro botón
      areaDeTexto.setRangeText('    ', areaDeTexto.selectionStart, areaDeTexto.selectionEnd, 'end');
      actualizarNumerosDeLinea();
    }
    if (evento.key === 'Enter' && evento.ctrlKey) {
      alPresionarCtrlEnter();
    }
  });
}

/** Mueve el cursor del editor a una línea y columna (las dos empiezan en 1). */
export function irALinea(linea: number, columna: number): void {
  const lineas = areaDeTexto.value.split('\n');

  // El textarea cuenta posiciones desde el inicio del texto, así que sumamos
  // la longitud de todas las líneas anteriores (+1 por cada salto de línea).
  let posicion = 0;
  for (let i = 0; i < linea - 1; i++) {
    posicion = posicion + lineas[i].length + 1;
  }
  posicion = posicion + (columna - 1);

  areaDeTexto.focus();
  areaDeTexto.setSelectionRange(posicion, posicion);
}

function actualizarNumerosDeLinea(): void {
  const cantidadDeLineas = areaDeTexto.value.split('\n').length;

  let texto = '';
  for (let i = 1; i <= cantidadDeLineas; i++) {
    texto = texto + i + '\n';
  }
  numerosDeLinea.textContent = texto;
}
