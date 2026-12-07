// ════════════════════════════════════════════════════════════════════
//  main.ts — PUNTO DE ENTRADA DEL IDE
// ════════════════════════════════════════════════════════════════════
//
//  Aquí se juntan las piezas:
//    editor.ts  → el editor de código
//    api.ts     → las peticiones al backend Java
//    tablas.ts  → las tablas de resultados
//
//  Qué pasa al pulsar "Analizar":
//    1. Tomar el código del editor
//    2. Mandarlo al backend           (api.ts  → POST /api/lex)
//    3. Recibir tokens, errores y símbolos
//    4. Escribirlos en las tablas     (tablas.ts)
// ════════════════════════════════════════════════════════════════════

import './style.css';
import { analizarLexico, obtenerPalabrasReservadas, ResultadoLexico, Token } from './api';
import { iniciarEditor, irALinea, obtenerCodigo, ponerCodigo } from './editor';
import { iniciarPestanas, mostrarErrores, mostrarPalabrasReservadas, mostrarSimbolos, mostrarTokens } from './tablas';

/** Programa que aparece en el editor al abrir el IDE. */
const CODIGO_DE_EJEMPLO = `dome Tropical01 {

    sensor temperature temp @A1;
    sensor humidity humedad @A2;
    actuator ventilation ventilador @B2;

    every 10min {
        if (temp > 30C and humedad >= 80.5%) {
            activate ventilador -> 5min;
            alert "Temperatura elevada";
        } else {
            deactivate ventilador;
        }
    }
}
`;

const mensajeDeEstado = document.getElementById('estado') as HTMLSpanElement;
const botonAnalizar = document.getElementById('btn-analizar') as HTMLButtonElement;

// ─------------------------------------------------------------------─ Analizar ------------------------------------------------------------------

/**
 * "async" significa que esta función espera una respuesta de internet.
 * "await" pausa la función hasta que el backend conteste, sin congelar la página.
 */
async function analizar(): Promise<void> {
  mostrarEstado('Analizando…', '');

  try {
    // 1 y 2. Mandar el código al backend y esperar su respuesta
    const resultado = await analizarLexico(obtenerCodigo());
    // 3 y 4. Mostrar lo que contestó
    mostrarResultado(resultado);
  } catch (error) {
    // Si el backend no está corriendo, fetch falla y llegamos aquí
    mostrarEstado('No se pudo conectar con el backend. ¿Está corriendo en el puerto 7070?', 'error');
  }
}

function mostrarResultado(resultado: ResultadoLexico): void {
  // Quitamos el último token (EOF = fin de archivo) porque no aporta nada en la tabla,
  // y de paso contamos cuántos quedaron sin clasificar.
  const tokens: Token[] = [];
  let sinClasificar = 0;

  for (const token of resultado.tokens) {
    if (token.tipo === 'EOF') {
      continue;
    }
    tokens.push(token);
    if (token.categoria === 'NO_CLASIFICADO') {
      sinClasificar++;
    }
  }

  // Llenar las tablas. Al dar clic en un token o error, el cursor va a su posición.
  mostrarTokens(tokens, function (token) {
    irALinea(token.linea, token.columna);
  });
  mostrarSimbolos(resultado.simbolos);
  mostrarErrores(resultado.errores, function (error) {
    irALinea(error.linea, error.columna);
  });

  // Mensaje de resumen arriba
  let resumen = tokens.length + ' tokens · ' + resultado.errores.length + ' errores';
  if (sinClasificar > 0) {
    resumen = resumen + ' · ' + sinClasificar + ' sin clasificar (pendiente de especificar)';
  }

  if (resultado.errores.length > 0) {
    mostrarEstado(resumen, 'error');
  } else {
    mostrarEstado(resumen, 'ok');
  }
}

/** Escribe un mensaje arriba. tipo: '' = gris, 'ok' = verde, 'error' = rojo */
function mostrarEstado(texto: string, tipo: string): void {
  mensajeDeEstado.textContent = texto;
  mensajeDeEstado.className = tipo;
}

async function cargarPalabrasReservadas(): Promise<void> {
  try {
    const palabras = await obtenerPalabrasReservadas();
    mostrarPalabrasReservadas(palabras);
  } catch (error) {
    // Si falla, la pestaña simplemente se queda vacía
  }
}

// ── Al abrir la página ──────────────────────────────────────────────

iniciarEditor(analizar);
iniciarPestanas();
botonAnalizar.addEventListener('click', analizar);

ponerCodigo(CODIGO_DE_EJEMPLO);
cargarPalabrasReservadas();
analizar();
