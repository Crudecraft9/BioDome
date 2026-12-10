# 15 · Ejemplos para la demo

> **Para qué sirve:** programas cortos, listos para **copiar y pegar en el IDE** cuando le muestren el proyecto a alguien. Cada uno dice qué demuestra, en qué pestaña fijarse y qué debe salir.
> Todos los resultados se comprobaron con el backend el 2026-12-09.
> Si cambia el lexer o el parser, vuelvan a correr estos ejemplos y actualicen los resultados.

## Antes de empezar

1. Arrancar el backend y el IDE, cada uno en su terminal (ver [13](13-como-probar.md) §3):

```powershell
mvn -f backend/pom.xml -q compile exec:java
```

```powershell
npm --prefix frontend run dev
```

2. Abrir **http://localhost:5173**.
3. Para cada ejemplo: borrar el editor, pegar el código y pulsar **Analizar** (o `Ctrl + Enter`).

> **Si sale "Port already in use … 7070":** ya hay un backend corriendo (otra terminal, o el IDE de Java). Ciérrenlo, o úsenlo tal cual: el IDE funciona con cualquier backend que esté en el puerto 7070. Ver [README §9](../README.md#9-solución-de-problemas).

## Orden sugerido (unos 10 minutos)

| # | Ejemplo | Qué demuestra | Tiempo |
|---|---|---|---|
| 1 | Mi jardín | El programa más simple: tokens, símbolos y árbol | 2 min |
| 2 | Huerto con riego | Comentarios, `if … else`, humedad | 1 min |
| 3 | Vivero | Luz, CO₂, `not` y `or` en el árbol | 1 min |
| 4 | Congelador | Números negativos y con decimales | 1 min |
| 5 | Errores léxicos | Lo que detecta el léxico | 1 min |
| 6 | Falta un `;` | El error más común, y por qué sale en la línea de abajo | 1 min |
| 7 | Tipo equivocado | El parser sabe qué tipos van con sensor y cuáles con actuador | 30 s |
| 8 | `Dome` con mayúscula | Las palabras reservadas distinguen mayúsculas | 30 s |
| 9 | Varios errores a la vez | El compilador no se detiene en el primer error | 1 min |
| 10 | Nombres parecidos | `sensorAgua` y `Temp` son nombres válidos | 30 s |
| 11 | Lo que no detecta | Hasta dónde llega el proyecto | 30 s |

---

## Parte 1 · Programas correctos

### Ejemplo 1 · Mi jardín (el más simple)

**Qué demuestra:** un programa BDL completo: un domo, un sensor, un actuador y una regla.

```
dome MiJardin {
    sensor temperature temp @A1;
    actuator ventilation ventilador @B1;

    every 5min {
        if (temp > 30C) {
            activate ventilador -> 10min;
            alert "Hace calor";
        }
    }
}
```

**Debe salir:** `34 tokens · 3 símbolos · 0 errores léxicos · 0 errores sintácticos` (en verde).

**Qué mostrar, pestaña por pestaña:**

| Pestaña | Qué señalar |
|---|---|
| **Tokens** | `dome` es palabra reservada (azul), `MiJardin` es identificador (verde), `30C` es `LIT_TEMP` y `10min` es `LIT_TIEMPO` (ámbar), `->` es `OP_DIR` (morado), `{` es delimitador (gris). Al dar clic en una fila, el cursor va a esa posición |
| **Símbolos** | Solo 3 nombres: `MiJardin` (domo), `temp` (sensor, temperature, @A1) y `ventilador` (actuador, ventilation, @B1). `temp` aparece en las líneas 2 y 6 |
| **Árbol** | El `if` está **dentro** del `every`, y el `activate` está dentro del `if`. Eso es lo que revisa el sintáctico |

**Antes de analizar:** mientras se escribe, el editor ya pinta las palabras reservadas (morado), los números con unidad, las ubicaciones, los textos y los comentarios.

**Qué decir:** *"El léxico separa el texto en palabras (tokens). El sintáctico revisa que estén en el orden correcto y arma este árbol."*

### Ejemplo 2 · Huerto con riego automático

**Qué demuestra:** los comentarios se ignoran, `if … else` y el porcentaje de humedad.

```
// Riego automático de un huerto
dome Huerto {
    sensor soil humedadSuelo @A1;
    actuator irrigation riego @B1;

    every 1h {
        if (humedadSuelo < 35%) {
            activate riego -> 15min;
            log "Riego iniciado";
        } else {
            deactivate riego;
        }
    }
}
```

**Debe salir:** `40 tokens · 3 símbolos · 0 errores`.

**Qué mostrar:**
- En **Tokens**, el comentario de la línea 1 **no aparece**: el léxico se lo salta. El primer token es `dome`, de la línea 2.
- `35%` es `LIT_HUMEDAD` y `1h` es `LIT_TIEMPO`.
- En **Árbol**, el `if` tiene tres hijos: `condición`, `entonces` y `sino`.

### Ejemplo 3 · Vivero con luz y CO₂

**Qué demuestra:** las unidades `lx` y `ppm`, y cómo el árbol muestra `not` y `or`.

```
dome Vivero {
    sensor light luz @A1;
    sensor co2 aire @A2;
    actuator lighting lampara @B1;
    actuator ventilation ventilador @B2;

    every 30s {
        if (not (luz >= 500lx)) {
            activate lampara;
        }
        if (aire > 1000ppm or aire < 300ppm) {
            activate ventilador -> 2min;
            alert "CO2 fuera de rango";
        }
    }
}
```

**Debe salir:** `62 tokens · 5 símbolos · 0 errores`.

**Qué mostrar en Árbol:**

```
if
├─ condición
│  └─ or
│     ├─ comparación >
│     │  ├─ ID aire
│     │  └─ LIT_CO2 1000ppm
│     └─ comparación <
│        ├─ ID aire
│        └─ LIT_CO2 300ppm
```

**Qué decir:** *"El `or` queda arriba porque se evalúa al final, con el resultado de las dos comparaciones. Los paréntesis ya no aparecen: la forma del árbol dice el orden."*

### Ejemplo 4 · Congelador (números negativos y decimales)

**Qué demuestra:** `-5C` y `2.5C`.

```
dome Congelador {
    sensor temperature temp @A1;
    actuator ventilation compresor @B1;

    every 1min {
        if (temp > -5C and temp < 2.5C) {
            log "Temperatura correcta";
        }
    }
}
```

**Debe salir:** `34 tokens · 3 símbolos · 0 errores`.

**Qué mostrar:**
- En **Tokens**, `-5C` sale como **dos** tokens: `-` (`OP_ARIT`) y `5C` (`LIT_TEMP`). El léxico no sabe si es un signo o una resta.
- En **Árbol**, el parser ya los juntó: `LIT_TEMP -5C`.

**Qué decir:** *"El signo lo resuelve el sintáctico, porque solo él sabe que ahí va un valor."*

---

## Parte 2 · Errores

### Ejemplo 5 · Errores léxicos (palabras mal escritas)

**Qué demuestra:** el léxico encuentra caracteres que no pertenecen a BDL, aunque estén en medio de un programa.

```
dome Prueba {
    sensor temperature temp @a1;
    every 1min {
        alert "Sin cerrar;
        log "Hola" #;
    }
}
```

**Debe salir** en la pestaña **Errores**:

| Código | Lín | Col | Qué pasó |
|---|---|---|---|
| LEX-004 | 2 | 29 | `@a1`: la ubicación debe empezar con mayúscula (`@A1`) |
| LEX-002 | 4 | 15 | La cadena `"Sin cerrar;` no tiene comilla de cierre |
| LEX-001 | 5 | 20 | `#` no es un carácter de BDL |
| SIN-001 | 2 | 30 | Como `@` se descartó, al parser le llegó `a1` en lugar de la ubicación |
| SIN-001 | 5 | 9 | Como la cadena se descartó, a `alert` le falta su texto |

**Qué decir:** *"Los `LEX` (en ámbar) son del léxico. Un error léxico puede provocar uno sintáctico (en rojo), porque al parser le llegan tokens incompletos."* Al dar clic en un error, el cursor va a esa línea.

### Ejemplo 6 · Falta un punto y coma

**Qué demuestra:** el error más común, y por qué el compilador lo marca en la línea **siguiente**.

```
dome Prueba {
    sensor temperature temp @A1
    actuator irrigation riego @B1;
}
```

**Debe salir:** `SIN-001`, línea **3**, columna 5: *Se esperaba ';' al final de la declaración y llegó 'actuator'*.

**Qué decir:** *"El `;` falta en la línea 2, pero el parser solo se da cuenta cuando lee lo que sigue: en lugar de `;` llegó `actuator`. Por eso marca la línea 3. A los compiladores de Java y C les pasa lo mismo."*

### Ejemplo 7 · Tipo equivocado

**Qué demuestra:** el parser sabe qué tipos van con `sensor` y cuáles con `actuator`.

```
dome Prueba {
    sensor irrigation riego @A1;
}
```

**Debe salir:** `SIN-002`, línea 2: *Se esperaba un tipo de sensor (temperature, humidity, soil, light o co2) y llegó 'irrigation'*.

**Qué decir:** *"`irrigation` es una palabra válida, pero es tipo de actuador. Cada palabra está bien escrita; lo que está mal es el orden."*

### Ejemplo 8 · `Dome` con mayúscula

**Qué demuestra:** las palabras reservadas distinguen mayúsculas.

```
Dome Prueba {
}
```

**Debe salir:** `SIN-001`, línea 1: *Se esperaba 'dome' al inicio del programa y llegó 'Dome'*.

**Qué mostrar:** en **Tokens**, `Dome` sale como `ID` (verde) y no como `PR_DOME` (azul).

### Ejemplo 9 · Varios errores a la vez

**Qué demuestra:** el compilador no se detiene en el primer error. Encuentra todos en una pasada (modo pánico).

```
dome Prueba {
    sensor temperature temp @A1;
    every 1min {
        if (temp > 30C) {
            activate;
        }
        else {
            log "frio";
        }
        if temp < 10C) {
            alert "Muy frio";
        }
    }
}
```

**Debe salir:**

| Código | Lín | Col | Mensaje |
|---|---|---|---|
| SIN-001 | 5 | 21 | Se esperaba el nombre del actuador después de activate y llegó ';' |
| SIN-001 | 10 | 12 | Se esperaba '(' después de if y llegó 'temp' |

**Qué decir:** *"Después de cada error, el parser salta hasta un punto seguro, como un `;` o una `}`, y sigue revisando. En **Árbol** se ve que el `else` y el segundo `if` sí se revisaron."*

### Ejemplo 10 · Nombres parecidos a palabras reservadas

**Qué demuestra:** coincidencia más larga y mayúsculas. **No** es un error.

```
dome Prueba {
    sensor temperature sensorAgua @A1;
    sensor humidity Temp @A2;
}
```

**Debe salir:** 0 errores.

**Qué mostrar:** en **Tokens**, `sensorAgua` es **un solo** `ID`, no `sensor` + `Agua`. El léxico siempre toma la palabra más larga. `Temp` también es `ID`, aunque `temp` sea un nombre común en otros ejemplos.

### Ejemplo 11 · Lo que el proyecto **no** detecta (por si preguntan)

**Qué demuestra:** hasta dónde llega el compilador.

```
dome Prueba {
    sensor temperature temp @A1;
    every 1min {
        if (temp > 80%) {
            activate fantasma;
        }
    }
}
```

**Debe salir:** 0 errores.

**Qué decir:** *"Este programa no tiene sentido: compara una temperatura con un porcentaje y enciende un actuador que no existe. Pero la **forma** es correcta. Detectar el sentido le tocaría al análisis semántico, y nuestro proyecto llega hasta el sintáctico."* (Ver [14](14-analizador-sintactico.md) §8.)

---

## Si algo sale distinto

- **"No se pudo conectar con el backend"**: el backend no está corriendo, o sigue compilando. Esperen unos segundos y pulsen Analizar.
- **Salen otros números**: revisen que se haya copiado el ejemplo completo, sin espacios raros al inicio de la línea. Luego corran las pruebas automáticas ([13](13-como-probar.md) §2) para ver si algo cambió en el código.
