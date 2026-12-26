# Los prompts del taller

Copia y pega. Los que ponen **Claude Code** van en la terminal del codespace; los que ponen **claude.ai**, en tu Claude de siempre.

## 1 · Crea el servidor (Claude Code)

```text
Crea desde cero mi servidor MCP en server.py. De momento quiero una sola herramienta, precio_cripto: le digo una moneda, como BTC, y me da su precio en dólares y cuánto ha cambiado en 24 horas. Explícame en pocas líneas qué has hecho y cómo lo arranco.
```

Después, en una **segunda terminal**: `python server.py`. Y en la pestaña PORTS, el puerto 8000 en **Public**.

## 2 · Pruébalo (Claude Code)

```text
Ya está arrancado y el puerto 8000 es público. Prueba la herramienta con BTC y dame la dirección que tengo que poner en Claude.
```

## 3 · Úsalo (claude.ai, con el conector «Mi MCP» añadido)

```text
Usa Mi MCP: ¿a cuánto está Bitcoin?
```

## 4 · Crea la web (Claude Code)

```text
Hazme una web con el precio de BTC, ETH y SOL en tiempo real. Una tarjeta por moneda, en verde si sube y en rojo si baja. Que se vea bien en el móvil. Cuando esté, dame el enlace.
```

## 5 · Vigila rangos (Claude Code)

```text
Quiero vigilar rangos desde Claude. Crea dos herramientas: vigilar_rango, con la moneda, el mínimo y el máximo, y dejar_de_vigilar. En la web, enseña dónde está el precio dentro de cada rango y avísame en rojo si se sale, sin recargar la página.
```

## 6 · Júntalo con tu Copiloto (claude.ai, en un chat nuevo)

```text
Con MetaPro Copiloto IA, mira el rango semanal de ETH. Después ponlo a vigilar en Mi MCP.
```

Sin el Copiloto, dale tú los números: «Con Mi MCP, vigila ETH entre 1.200 y 1.800 dólares».

## Para seguir (Claude Code)

- «Crea una herramienta que me diga el índice de miedo y codicia y ponlo arriba en la web.»
- «Añade una herramienta que me diga qué monedas están fuera de su rango.»
- «Cambia los colores de la web y pon mi nombre en el título.»
- «Explícame qué hace server.py como si no supiera programar.»

## Si te quedas atrás

Esto pone la versión terminada en lugar de la tuya (**borra lo que hayas hecho** en `server.py` y `radar.html`):

```bash
mkdir -p web && cp solucion/server.py . && cp solucion/web/radar.html web/ && rm -f .estado.json
```

Después, `python server.py` si no estaba arrancado.
