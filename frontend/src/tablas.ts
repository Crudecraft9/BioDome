// ════════════════════════════════════════════════════════════════════
//  tablas.ts — LAS TABLAS DE RESULTADOS (panel derecho)
// ════════════════════════════════════════════════════════════════════
//
//  Recibe los datos que mandó el backend y los escribe en las tablas
//  de las pestañas: Tokens, Símbolos, Errores y Palabras reservadas.
// ════════════════════════════════════════════════════════════════════

import { ErrorLexico, PalabraReservada, Simbolo, Token } from './api';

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

    fila.cells[3].className = token.categoria; // la clase CSS da el color (azul, verde, ámbar)
    fila.onclick = function () {
      alDarClic(token);
    };
  }

  ponerContador('n-tokens', tokens.length);
}

export function mostrarSimbolos(simbolos: Simbolo[]): void {
  const tabla = vaciarTabla('tab-simbolos');

  for (const simbolo of simbolos) {
    agregarFila(tabla, [simbolo.nombre, simbolo.primeraLinea, simbolo.apariciones]);
  }

  ponerContador('n-simbolos', simbolos.length);
}

export function mostrarErrores(errores: ErrorLexico[], alDarClic: (error: ErrorLexico) => void): void {
  const tabla = vaciarTabla('tab-errores');

  for (const error of errores) {
    const fila = agregarFila(tabla, [error.codigo, error.mensaje, error.linea, error.columna]);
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
