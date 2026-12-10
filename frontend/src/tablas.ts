// ════════════════════════════════════════════════════════════════════
//  tablas.ts — LAS TABLAS DE RESULTADOS (panel derecho)
// ════════════════════════════════════════════════════════════════════
//
//  Recibe los datos que mandó el backend y los escribe en las pestañas:
//  Tokens, Símbolos, Árbol, Errores y Palabras reservadas.
// ════════════════════════════════════════════════════════════════════

import { Declaracion, ErrorLexico, ErrorSintactico, Nodo, PalabraReservada, Simbolo, Token } from './api';

// ── Llenar cada tabla ───────────────────────────────────────────────

/**
 * Escribe los tokens en la tabla.
 * Al dar clic en una fila se ejecuta alDarClic con ese token (para ir a su línea).
 */
export function mostrarTokens(tokens: Token[], alDarClic: (token: Token) => void): void {
  const tabla = vaciarTabla('tab-tokens');

  for (let i = 0; i < tokens.length; i++) {
    const token = tokens[i];
    const fila = agregarFila(tabla, [i + 1, token.lexema, token.tipo, token.categoria, token.linea, token.columna]);

    fila.cells[3].className = token.categoria; // la clase CSS da el color según la categoría (style.css)
    fila.onclick = function () {
      alDarClic(token);
    };
  }

  ponerContador('n-tokens', tokens.length);
}

/**
 * Escribe la tabla de símbolos.
 * Las primeras columnas las llena el léxico (simbolos); categoría, tipo y
 * ubicación las llena el sintáctico (declaraciones). Se juntan por el nombre.
 */
export function mostrarSimbolos(simbolos: Simbolo[], declaraciones: Declaracion[]): void {
  const tabla = vaciarTabla('tab-simbolos');

  for (let i = 0; i < simbolos.length; i++) {
    const s = simbolos[i];

    // Buscar la declaración de este nombre (si no se declaró, se queda en blanco)
    let categoria = '';
    let tipo = '';
    let ubicacion = '';
    for (const d of declaraciones) {
      if (d.nombre === s.nombre) {
        categoria = d.categoria;
        tipo = d.tipo;
        ubicacion = d.ubicacion;
        break;
      }
    }

    agregarFila(tabla, [i + 1, s.nombre, s.token, categoria, tipo, ubicacion,
      s.primeraLinea, s.lineas.join(', '), s.apariciones]);
  }

  ponerContador('n-simbolos', simbolos.length);
}

/**
 * Escribe los errores de las dos fases en una sola tabla.
 * El código dice de qué fase es: LEX-... léxico, SIN-... sintáctico.
 */
export function mostrarErrores(
  erroresLexicos: ErrorLexico[],
  erroresSintacticos: ErrorSintactico[],
  alDarClic: (error: ErrorLexico) => void,
): void {
  const tabla = vaciarTabla('tab-errores');
  const errores = erroresLexicos.concat(erroresSintacticos);

  for (const error of errores) {
    const fila = agregarFila(tabla, [error.codigo, error.mensaje, error.linea, error.columna]);
    fila.cells[0].className = error.codigo.startsWith('LEX') ? 'LEXICO' : 'SINTACTICO';
    fila.onclick = function () {
      alDarClic(error);
    };
  }

  ponerContador('n-errores', errores.length);
}

export function mostrarPalabrasReservadas(palabras: PalabraReservada[]): void {
  const tabla = vaciarTabla('tab-reservadas');

  for (const p of palabras) {
    agregarFila(tabla, [p.palabra, p.token, p.descripcion]);
  }
}

// ── Árbol sintáctico ────────────────────────────────────────────────

/**
 * Dibuja el árbol como texto con ramas, un renglón por nodo:
 *
 *     programa
 *     └─ dome Tropical01
 *        ├─ sensor temp
 *        │  ├─ tipo temperature
 *        │  └─ ubicación @A1
 *        └─ every 10min
 *
 * Al dar clic en un renglón se ejecuta alDarClic con ese nodo (para ir a su línea).
 */
export function mostrarArbol(arbol: Nodo, alDarClic: (nodo: Nodo) => void): void {
  const contenedor = document.getElementById('arbol') as HTMLDivElement;
  contenedor.innerHTML = '';
  dibujarNodo(contenedor, arbol, '', '', alDarClic);
}

/**
 * Dibuja un nodo y luego, uno por uno, a sus hijos (es recursiva, como el parser).
 *   ramaPropia:  lo que va antes del nombre de ESTE nodo ("├─ " o "└─ ")
 *   ramaHijos:   lo que va antes de sus hijos ("│  " si hay más hermanos abajo, "   " si no)
 */
function dibujarNodo(
  contenedor: HTMLElement,
  nodo: Nodo,
  ramaPropia: string,
  ramaHijos: string,
  alDarClic: (nodo: Nodo) => void,
): void {
  const renglon = document.createElement('div');
  renglon.className = 'nodo';

  const rama = document.createElement('span');
  rama.className = 'rama';
  rama.textContent = ramaPropia;

  const tipo = document.createElement('b');
  tipo.textContent = nodo.tipo;

  const valor = document.createElement('span');
  valor.className = 'valor';
  valor.textContent = nodo.valor === '' ? '' : ' ' + nodo.valor;

  renglon.append(rama, tipo, valor);
  renglon.onclick = function () {
    alDarClic(nodo);
  };
  contenedor.appendChild(renglon);

  for (let i = 0; i < nodo.hijos.length; i++) {
    const esElUltimo = i === nodo.hijos.length - 1;
    if (esElUltimo) {
      dibujarNodo(contenedor, nodo.hijos[i], ramaHijos + '└─ ', ramaHijos + '   ', alDarClic);
    } else {
      dibujarNodo(contenedor, nodo.hijos[i], ramaHijos + '├─ ', ramaHijos + '│  ', alDarClic);
    }
  }
}

// ── Pestañas ────────────────────────────────────────────────────────

/** Al dar clic en una pestaña, se muestra su panel y se ocultan los demás. */
export function iniciarPestanas(): void {
  const botones = document.querySelectorAll('.pestanas button');

  for (const boton of botones) {
    boton.addEventListener('click', function () {
      // 1. Ocultar todo
      for (const elemento of document.querySelectorAll('.pestanas button, .panel')) {
        elemento.classList.remove('activa');
      }
      // 2. Mostrar la pestaña elegida y su panel.
      //    Cada botón tiene data-tab="tokens" y su panel se llama id="tab-tokens".
      boton.classList.add('activa');
      const nombre = boton.getAttribute('data-tab');
      document.getElementById('tab-' + nombre)?.classList.add('activa');
    });
  }
}

// ── Ayudantes ───────────────────────────────────────────────────────

/** Borra las filas de la tabla del panel indicado y devuelve su <tbody> para llenarlo. */
function vaciarTabla(idPanel: string): HTMLTableSectionElement {
  const cuerpo = document.querySelector('#' + idPanel + ' tbody') as HTMLTableSectionElement;
  cuerpo.innerHTML = '';
  return cuerpo;
}

/** Agrega una fila al final de la tabla, con una celda por cada valor. */
function agregarFila(cuerpo: HTMLTableSectionElement, valores: (string | number)[]): HTMLTableRowElement {
  const fila = cuerpo.insertRow();
  for (const valor of valores) {
    const celda = fila.insertCell();
    celda.textContent = String(valor); // textContent: el texto se muestra tal cual, sin interpretarse como HTML
  }
  return fila;
}

/** Cambia el número que aparece junto al nombre de la pestaña. */
function ponerContador(id: string, cantidad: number): void {
  const contador = document.getElementById(id) as HTMLElement;
  contador.textContent = String(cantidad);
}
