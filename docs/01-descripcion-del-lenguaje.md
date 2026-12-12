# 01 · Descripción del proyecto y del lenguaje

## Índice

1. [Resumen](#1-resumen)
2. [Contexto y motivación](#2-contexto-y-motivación)
3. [Objetivos](#3-objetivos)
4. [Alcance](#4-alcance)
5. [Usuarios y casos de uso](#5-usuarios-y-casos-de-uso)
6. [Modelo del dominio](#6-modelo-del-dominio)
7. [Cómo funciona un programa BDL](#7-cómo-funciona-un-programa-bdl)
8. [Programa de ejemplo](#8-programa-de-ejemplo)
9. [Comparación con otras soluciones](#9-comparación-con-otras-soluciones)
10. [Entregables y plan de trabajo](#10-entregables-y-plan-de-trabajo)
11. [Equipo](#11-equipo)
12. [Glosario](#12-glosario)

---

## 1. Resumen

| | |
|---|---|
| **Nombre** | BioDome Language (BDL) |
| **Tipo** | Lenguaje de dominio específico (DSL) |
| **Extensión** | `.bdl` |
| **Dominio** | Ecosistemas artificiales: domos, invernaderos cerrados, biósferas experimentales, cultivos de interior |
| **Qué permite** | Declarar un ecosistema con sus sensores y actuadores, y escribir reglas que se evalúan periódicamente para mantener las condiciones ambientales |
| **Materia** | Lenguajes y Autómatas I — Tema 4: Analizador Léxico |
| **Implementación** | Compilador en Java (backend) + IDE web en TypeScript (frontend) |

**En una frase:** BDL permite que alguien que sabe de plantas, pero no de programación, escriba reglas como *"si la temperatura pasa de 30 °C, enciende el ventilador 5 minutos"* en un lenguaje formal que una computadora puede validar y ejecutar.

---

## 2. Contexto y motivación

### El problema

Un **ecosistema artificial** es un espacio cerrado (domo, invernadero, cámara de cultivo, biósfera de laboratorio) donde seres vivos —plantas, hongos, microorganismos, insectos— dependen de que las condiciones ambientales se mantengan dentro de ciertos rangos. Si la temperatura sube demasiado, el suelo se seca o falta luz, el cultivo o el experimento se pierde.

Para mantener esas condiciones hay que:

1. **Medir** continuamente variables ambientales con sensores.
2. **Decidir** con base en reglas ("si el suelo está seco → regar").
3. **Actuar** sobre dispositivos (bombas de riego, ventiladores, lámparas).
4. **Avisar y registrar** cuando algo sale de lo normal.

### Cómo se hace hoy

Esta lógica normalmente se programa en:

- **C/C++ en microcontroladores** (Arduino, ESP32).
- **Python** en una Raspberry Pi o una computadora.
- **Software propietario** de cada fabricante de invernaderos, con su propio formato de configuración.
- **PLC** con lenguajes industriales (Ladder).

El resultado es que una regla biológica sencilla queda **mezclada con detalles técnicos** que no tienen nada que ver con el cultivo. Por ejemplo, la regla *"si hace más de 30 °C, ventilar 5 minutos"* en C para Arduino se parece a esto:

```c
#define PIN_TEMP A1
#define PIN_VENT 7
unsigned long inicioVent = 0;
bool ventEncendido = false;

void loop() {
  int lectura = analogRead(PIN_TEMP);
  float voltaje = lectura * (5.0 / 1023.0);
  float tempC = (voltaje - 0.5) * 100.0;          // conversión del sensor
  if (tempC > 30.0 && !ventEncendido) {
    digitalWrite(PIN_VENT, HIGH);
    ventEncendido = true;
    inicioVent = millis();
  }
  if (ventEncendido && millis() - inicioVent >= 5UL * 60UL * 1000UL) {  // 5 min en ms
    digitalWrite(PIN_VENT, LOW);
    ventEncendido = false;
  }
}
```

Un agrónomo o biólogo difícilmente puede leer, revisar o modificar esto con confianza: hay pines, conversiones de voltaje, temporizadores en milisegundos y variables de control.

### La propuesta

BDL separa **qué** debe pasar en el ecosistema (las reglas) de **cómo** se comunica con el hardware. La misma regla en BDL se lee casi como lenguaje natural:

```
if (temp > 30C) {
    activate ventilador -> 5min;
}
```

> La sintaxis exacta de `30C`, `5min` y `->` todavía está **por especificar** (ver [08-decisiones.md](08-decisiones.md)). Lo que ya es parte fija del lenguaje son las palabras reservadas `if`, `activate`, etc.

### Por qué se justifica un lenguaje nuevo

| Razón | Explicación |
|---|---|
| **No hay un lenguaje formal para este nicho** | Cada fabricante usa su propio formato o código genérico. |
| **Legibilidad para no programadores** | Las palabras del lenguaje son conceptos del dominio (`sensor`, `actuator`, `irrigation`), no conceptos de programación. |
| **Unidades como parte del lenguaje** *(propuesta)* | Si `30C` y `40%` son tipos distintos, el compilador puede detectar errores como comparar una temperatura contra un porcentaje **antes** de que afecten a un ser vivo. |
| **Superficie pequeña y verificable** | Con pocas palabras y reglas, es fácil validar un programa completo. |
| **Simulable** | Un programa se puede probar en un simulador antes de conectarlo a un invernadero real. |
| **Independiente del hardware** | El mismo programa podría usarse con distintos controladores; solo cambia la parte que traduce a pines. |

---

## 3. Objetivos

### Objetivo general

Diseñar e implementar **BioDome Language (BDL)**, un lenguaje de dominio específico para describir y automatizar ecosistemas artificiales, junto con su compilador y un entorno de desarrollo, aplicando la teoría de lenguajes formales y autómatas vista en la materia.

### Objetivos específicos

1. **Definir el vocabulario** del lenguaje: palabras reservadas, identificadores, literales, operadores y delimitadores. *(Palabras reservadas ✅; resto ⏳)*
2. **Especificar formalmente** cada clase de token con expresiones regulares y autómatas finitos deterministas.
3. **Construir el analizador léxico** que convierta un programa `.bdl` en una secuencia de tokens, llene la tabla de símbolos y reporte errores léxicos con línea y columna.
4. **Construir un IDE web** para escribir programas BDL y visualizar tokens, símbolos y errores.
5. Construir el analizador sintáctico ([14](14-analizador-sintactico.md)). El proyecto termina aquí; el análisis semántico y el simulador quedan fuera del alcance.

---

## 4. Alcance

### Sí incluye

- Declaración de **un domo** con sus **sensores** y **actuadores**.
- Cinco tipos de sensor: temperatura, humedad ambiental, humedad del suelo, luz y CO₂.
- Tres tipos de actuador: riego, ventilación e iluminación.
- Bloques de **monitoreo periódico** (`every`).
- **Condiciones** con `if` / `else` y operadores lógicos `and`, `or`, `not`.
- **Acciones:** encender/apagar actuadores, emitir alertas y registrar eventos.
- Analizador léxico completo con IDE (esta etapa).

### No incluye (por ahora)

- Comunicación real con hardware (pines, puertos serie, red, protocolos como MQTT).
- Varios domos en un mismo archivo o domos que se comuniquen entre sí.
- Funciones o procedimientos definidos por el usuario, ciclos `while`/`for`.
- Variables de usuario con asignación.
- Fechas, horarios del día o calendarios (ej. "regar a las 7:00").

Estos puntos pueden convertirse en extensiones futuras si el equipo lo decide.

---

## 5. Usuarios y casos de uso

### Público objetivo

| Usuario | Qué necesita |
|---|---|
| Investigadores de ecosistemas artificiales | Mantener condiciones estables en experimentos y registrar eventos |
| Especialistas en agricultura inteligente | Automatizar riego, ventilación e iluminación de cultivos |
| Administradores de invernaderos | Escribir y ajustar reglas sin depender de un programador |
| Desarrolladores de sistemas de automatización | Un formato estándar y verificable para las reglas |
| Estudiantes de ingeniería | Aprender automatización con un lenguaje sencillo |

### Escenarios de ejemplo

**Invernadero de jitomate.** El encargado quiere regar cuando la humedad del suelo baje y ventilar cuando haga mucho calor. Escribe un `dome` con un sensor `soil`, un sensor `temperature`, un actuador `irrigation` y uno `ventilation`, y dos reglas dentro de un `every`.

**Biósfera de laboratorio.** Un investigador mantiene un ecosistema cerrado con musgos y microorganismos. Necesita una `alert` si el CO₂ sale del rango nominal y un `log` de cada vez que se enciende la iluminación, para analizar después.

**Cultivo de interior (vertical farm).** Las plantas no reciben luz solar; la regla enciende el actuador `lighting` cuando el sensor `light` indica poca luz, y lo apaga con `deactivate` al superar el umbral.

**Vivero escolar.** Estudiantes aprenden automatización escribiendo reglas en BDL y probándolas en el simulador antes de usar hardware.

---

## 6. Modelo del dominio

### Elementos del lenguaje

```mermaid
flowchart TB
    D["dome<br/>(ecosistema)"] --> S["sensor<br/>(mide)"]
    D --> A["actuator<br/>(actúa)"]
    D --> E["every<br/>(monitoreo periódico)"]
    E --> R["if / else<br/>(reglas)"]
    R --> C["condición<br/>and · or · not · true · false"]
    R --> X["acciones<br/>activate · deactivate · alert · log"]
    C -. lee .-> S
    X -. controla .-> A
```

### Sensores

| Palabra | Qué mide | Magnitud típica *(informativo)* |
|---|---|---|
| `temperature` | Temperatura del aire | grados Celsius (°C) |
| `humidity` | Humedad relativa del aire | porcentaje (%) |
| `soil` | Humedad del suelo / sustrato | porcentaje (%) |
| `light` | Intensidad luminosa | lux |
| `co2` | Concentración de dióxido de carbono | partes por millón (ppm) |

### Actuadores

| Palabra | Dispositivo | Efecto típico |
|---|---|---|
| `irrigation` | Bomba o válvula de riego | Aumenta la humedad del suelo |
| `ventilation` | Ventilador o extractor | Baja temperatura y humedad, renueva el CO₂ |
| `lighting` | Lámparas de cultivo | Aumenta la intensidad luminosa |

### Acciones

| Palabra | Qué hace |
|---|---|
| `activate` | Enciende un actuador (opcionalmente por un tiempo) |
| `deactivate` | Apaga un actuador |
| `alert` | Emite una alerta con un mensaje (para atención inmediata) |
| `log` | Registra un evento en la bitácora (para análisis posterior) |

### Identificadores

Los nombres que pone el usuario: el nombre del domo (`Tropical01`) y el de cada sensor o actuador (`temp`, `humedadSuelo`, `riego`, `ventilador`). Se guardan en la **tabla de símbolos**. Las reglas usan estos nombres, nunca los tipos: se escribe `activate ventilador`, no `activate ventilation`.

---

## 7. Cómo funciona un programa BDL

```mermaid
flowchart LR
    A[Declarar domo,<br/>sensores y actuadores] --> B[Esperar el intervalo<br/>de every]
    B --> C[Leer todos<br/>los sensores]
    C --> D[Evaluar reglas<br/>if / else en orden]
    D --> E[Ejecutar acciones:<br/>activate · deactivate<br/>alert · log]
    E --> B
```

1. **Declaración.** Al inicio se declaran el domo y todos sus dispositivos. Cada uno tiene un tipo (palabra reservada) y un nombre (identificador).
2. **Ciclo de monitoreo.** Cada vez que se cumple el intervalo de `every`, el sistema lee todos los sensores.
3. **Evaluación.** Las reglas se evalúan de arriba hacia abajo.
4. **Acción.** Se ejecutan las acciones de las reglas que se cumplieron.
5. Se repite indefinidamente.

### Recorrido por el compilador

```mermaid
flowchart LR
    F[".bdl"] --> L["Léxico<br/>tokens"] --> P["Sintáctico<br/>árbol"] --> S["Semántico<br/>validaciones"] --> Sim["Simulador"]
```

| Fase | Qué detecta (ejemplos) | Estado |
|---|---|---|
| **Léxico** | Caracteres no válidos, literales mal formados | 🟡 en construcción |
| **Sintáctico** | `sensor` sin nombre, llaves sin cerrar, `if` sin condición | ✅ [14](14-analizador-sintactico.md) |
| **Semántico** | `activate temp` (temp es sensor, no actuador), nombre usado sin declarar, comparar temperatura con porcentaje | — fuera del alcance |
| **Simulador** | Ver cómo reacciona el domo a valores de sensores simulados | — fuera del alcance |

---

## 8. Programa de ejemplo

Archivo [`ejemplos/Invernadero.bdl`](../ejemplos/Invernadero.bdl):

```
// Domo tropical con monitoreo cada 10 minutos
dome Tropical01 {

    sensor temperature temp @A1;
    sensor humidity humedad @A2;
    sensor soil humedadSuelo @A3;
    sensor light luminosidad @A4;
    sensor co2 dioxido @A5;

    actuator irrigation riego @B1;
    actuator ventilation ventilador @B2;
    actuator lighting luz @B3;

    every 10min {
        if (temp > 30C and humedad >= 80.5%) {
            activate ventilador -> 5min;
            alert "Temperatura elevada";
        } else {
            deactivate ventilador;
        }

        if (humedadSuelo < 40%) {
            activate riego -> 2min;
            log "Riego automatico iniciado";
        }

        if (not (luminosidad >= 500lx)) {
            activate luz;
        }

        if (dioxido != 400ppm) {
            log "CO2 fuera del valor nominal";
        }
    }
}
```

**Qué hace, en español:**

- Declara el domo `Tropical01` con 5 sensores (conectados en `A1`–`A5`) y 3 actuadores (`B1`–`B3`).
- Cada 10 minutos:
  - Si hace más de 30 °C **y** la humedad es de 80.5 % o más → enciende el ventilador 5 minutos y lanza una alerta. Si no → apaga el ventilador.
  - Si el suelo tiene menos de 40 % de humedad → riega 2 minutos y lo registra.
  - Si **no** hay al menos 500 lux de luminosidad → enciende la luz.
  - Si el CO₂ es distinto de 400 ppm → lo registra.

> Los comentarios (`//`, `/* */`), ubicaciones (`@A1`), literales con unidad (`30C`, `80.5%`, `10min`, `500lx`, `400ppm`), cadenas (`"..."`), operadores (`>`, `>=`, `!=`, `->`) y delimitadores (`{ } ( ) ;`) de este ejemplo están **especificados** en [03](03-tabla-de-tokens.md), [04](04-expresiones-regulares.md) y [05](05-automatas.md) y **programados** en `Lexer.java` (2026-12-07). Cómo probarlos: [13](13-como-probar.md).

---

## 9. Comparación con otras soluciones

| Solución | Ventajas | Desventajas frente a BDL |
|---|---|---|
| **C/C++ en Arduino/ESP32** | Control total del hardware, barato | Mezcla reglas con pines, conversiones y temporizadores; difícil para no programadores |
| **Python en Raspberry Pi** | Más legible que C, muchas librerías | Sigue siendo un lenguaje general; no conoce sensores, actuadores ni unidades |
| **PLC con Ladder** | Estándar industrial, robusto | Hardware caro, notación gráfica poco intuitiva para biólogos |
| **Software de cada fabricante** | Listo para usar | Cerrado, cada uno con su formato, no portable |
| **Archivos de configuración (YAML/JSON) de plataformas domóticas** | Declarativos | No son un lenguaje formal con validación de unidades; reglas complejas se vuelven difíciles de leer |
| **BDL** | Vocabulario del dominio, validación antes de ejecutar, simulable | Necesita su compilador/intérprete; alcance limitado a este dominio (es intencional) |

---

## 10. Entregables y plan de trabajo

Según la actividad del **Tema 4 – Analizador Léxico** (equipos de 4 personas):

| Entrega | Contenido | Estado |
|---|---|---|
| **Primer avance** (exposición) | Propuesta del lenguaje: dominio, justificación, palabras reservadas, ejemplo | 🟡 |
| **Segundo avance** | Correcciones del primer avance + especificación de tokens, ER y autómatas | ⏳ |
| **Analizador léxico terminado** | Lexer completo con detección de errores, tabla de símbolos y IDE | ⏳ |

Lo que la materia pide definir para el analizador léxico:

- [x] Palabras reservadas
- [x] Identificadores
- [x] Constantes (numéricas con unidad, lógicas, cadenas, ubicaciones) — [03](03-tabla-de-tokens.md)
- [x] Símbolos simples (`+`, `-`, `*`, `/`, `{ } ( ) ; ,`, …)
- [x] Símbolos múltiples (`==`, `>=`, `<=`, `!=`, `->`)
- [x] Formato de comentarios (`//` de línea y `/* */` de bloque)
- [x] Errores morfológicos a detectar (LEX-001 … LEX-008) — [06](06-errores-lexicos.md)
- [x] Tabla de símbolos — [12](12-tabla-de-simbolos.md)

Todo lo anterior está **especificado y programado** en `Lexer.java` (2026-12-07). Cómo probarlo: [13](13-como-probar.md).

Después del léxico se programó el analizador sintáctico ([14](14-analizador-sintactico.md)), que es la última fase del proyecto.

---

## 11. Equipo

| Integrante | Rol principal |
|---|---|
| *(nombre)* | |
| *(nombre)* | |
| *(nombre)* | |
| *(nombre)* | |

Reparto sugerido: 2 personas en especificación + lexer y pruebas (Java), 1 en API/integración, 1 en el IDE (TypeScript). Todos revisan la documentación.

---

## 12. Glosario

| Término | Significado |
|---|---|
| **DSL** | *Domain-Specific Language*: lenguaje diseñado para un dominio concreto, no de propósito general. |
| **Ecosistema artificial** | Espacio cerrado con seres vivos cuyas condiciones ambientales se controlan artificialmente. |
| **Domo** | En BDL, la unidad que agrupa sensores, actuadores y reglas de un ecosistema. |
| **Sensor** | Dispositivo que mide una variable ambiental. |
| **Actuador** | Dispositivo que modifica el ambiente (riego, ventilador, lámpara). |
| **Lexema** | Secuencia concreta de caracteres del programa fuente (`humedadSuelo`). |
| **Token** | Par ⟨tipo, atributo⟩ que el analizador léxico entrega al sintáctico (`⟨ID, humedadSuelo⟩`). |
| **Patrón** | Regla (expresión regular) que describe todos los lexemas de una clase de token. |
| **Palabra reservada** | Palabra con significado fijo en el lenguaje que no puede usarse como identificador. |
| **Identificador** | Nombre definido por el usuario (domo, sensor, actuador). |
| **Tabla de símbolos** | Estructura donde el compilador guarda los identificadores encontrados y su información. |
| **ER** | Expresión regular. |
| **AFD** | Autómata finito determinista: estados + alfabeto + función de transición + estado inicial + estados de aceptación. |
| **Maximal munch** | Regla de la coincidencia más larga: el lexer toma el lexema más largo posible. |
| **Error léxico / morfológico** | Secuencia de caracteres que no corresponde a ningún token válido. |
