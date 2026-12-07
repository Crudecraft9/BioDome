// ════════════════════════════════════════════════════════════════════
//  api.ts — CONEXIÓN CON EL BACKEND (Java)
// ════════════════════════════════════════════════════════════════════
//
//  Este es el ÚNICO archivo del frontend que habla con el backend.
//
//  1. Las "interface" describen la forma del JSON que manda Java.
//     Son copias de los records de backend/src/main/java/bdl/lexer/.
//     Si cambias un record en Java, cambia aquí también la interfaz.
//
//  2. Las funciones usan fetch() para hacer peticiones HTTP a /api/...
//     Vite (vite.config.ts) reenvía esas peticiones a http://localhost:7070,
//     donde corre el servidor Java.
//
//  Explicación completa: docs/09-conexion-backend-frontend.md
// ════════════════════════════════════════════════════════════════════

// ── Forma de los datos (igual que en Java) ──────────────────────────

/** Igual que bdl.lexer.Token */
export interface Token {
  tipo: string; // "PR_SENSOR", "ID", ...
  categoria: string; // "PALABRA_RESERVADA", "IDENTIFICADOR", "NO_CLASIFICADO", "FIN"
  lexema: string; // el texto tal cual: "sensor"
  linea: number;
  columna: number;
}

/** Igual que bdl.lexer.ErrorLexico */
export interface ErrorLexico {
  codigo: string;
  mensaje: string;
  linea: number;
  columna: number;
}

/** Igual que bdl.lexer.Simbolo */
export interface Simbolo {
  nombre: string;
  primeraLinea: number;
  apariciones: number;
}

/** Igual que bdl.lexer.ResultadoLexico — la respuesta de POST /api/lex */
export interface ResultadoLexico {
  tokens: Token[];
  errores: ErrorLexico[];
  simbolos: Simbolo[];
}

/** Cada elemento de la respuesta de GET /api/reservadas */
export interface PalabraReservada {
  palabra: string; // "dome"
  token: string; // "PR_DOME"
  descripcion: string;
}

// ── Peticiones al backend ───────────────────────────────────────────

/**
 * Manda el código al backend para que lo analice.
 *   POST /api/lex   con body  { "codigo": "..." }
 */
export async function analizarLexico(codigo: string): Promise<ResultadoLexico> {
  const respuesta = await fetch('/api/lex', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ codigo: codigo }),
  });

  if (!respuesta.ok) {
    throw new Error(`El backend respondió con error HTTP ${respuesta.status}`);
  }
  return await respuesta.json();
}

/**
 * Pide al backend la lista de palabras reservadas.
 *   GET /api/reservadas
 */
export async function obtenerPalabrasReservadas(): Promise<PalabraReservada[]> {
  const respuesta = await fetch('/api/reservadas');

  if (!respuesta.ok) {
    throw new Error(`El backend respondió con error HTTP ${respuesta.status}`);
  }
  return await respuesta.json();
}
