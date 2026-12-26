# Instrucciones para Claude Code

Este proyecto es un **taller para principiantes**. La persona que te habla seguramente nunca ha programado. Va a crear **desde cero**, pidiéndotelo en español, un servidor MCP y una web de precios de criptomonedas. Al empezar **no existen `server.py` ni `web/`: los creas tú** cuando te los pida.

## Cómo trabajar

- Habla en español, con frases cortas. Explica cada término técnico en media línea.
- Haz **solo lo que pide cada mensaje**: el taller va por pasos. No añadas herramientas ni webs por adelantado.
- Hazlo directamente, sin planes largos ni preguntas si hay una opción razonable. No le pidas que edite código.
- Al terminar, di en 2-4 líneas qué has hecho, dónde se ve y qué toca ahora.
- La carpeta `solucion/` es el plan de rescate. **No la leas ni la copies** salvo que la persona te pida la solución.
- El servidor y la web son **públicos**: nada de claves, contraseñas ni datos personales. Usa solo APIs gratuitas y sin clave.

## El servidor: `server.py`

Un solo proceso en el puerto 8000: `/mcp` es el servidor MCP y `/web/…` sirve la carpeta `web/`. Parte de este esqueleto, que está probado, y añade la herramienta que te pidan:

```python
import os
from pathlib import Path

import httpx
import uvicorn
from mcp.server.mcpserver import MCPServer
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse, RedirectResponse
from starlette.staticfiles import StaticFiles

CARPETA = Path(__file__).resolve().parent
WEB = CARPETA / "web"
WEB.mkdir(exist_ok=True)

mcp = MCPServer("mi-mcp", instructions="Precios de criptomonedas.")

# ── HERRAMIENTAS ──
# @mcp.tool() + async def con tipos + docstring + return de un texto legible

# ── WEB ──
@mcp.custom_route("/", methods=["GET"])
async def inicio(request: Request):
    if (WEB / "radar.html").exists():
        return RedirectResponse("/web/radar.html")
    return PlainTextResponse("Tu servidor MCP funciona. Para conectarlo a Claude, añade /mcp a esta dirección.")

# ── ARRANQUE ── (esto va siempre al final)
app = mcp.streamable_http_app(stateless_http=True, host="0.0.0.0")
app.mount("/web", StaticFiles(directory=WEB, html=True))

if __name__ == "__main__":
    nombre = os.environ.get("CODESPACE_NAME")
    dominio = os.environ.get("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev")
    base = f"https://{nombre}-8000.{dominio}" if nombre else "http://localhost:8000"
    print(f"\n  Tu web:       {base}/\n  Para Claude:  {base}/mcp\n  Pon el puerto 8000 en PÚBLICO (pestaña PORTS)\n")
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True, reload_dirs=[str(CARPETA)], access_log=False)
```

No cambies esto, porque rompe el taller:
- **La librería es `mcp==2.4.1` (v2):** `MCPServer`, de `mcp.server.mcpserver`. `FastMCP` es de la v1 y da error.
- `host="0.0.0.0"` y `stateless_http=True`. Sin ellos, Codespaces responde 421 o claude.ai pierde la sesión en cada reinicio.
- El puerto 8000, la ruta `/mcp` y el arranque con `"server:app"` y `reload=True`.

Las librerías ya están instaladas.

### Herramientas

- El docstring es lo que lee Claude para decidir cuándo usarla: concreto y diciendo qué devuelve.
- Pasa el símbolo a mayúsculas y sin espacios. Si la moneda no existe o la API falla, devuelve un mensaje claro, no una excepción.
- **Precios: Coinbase**, gratis y sin clave. Binance está bloqueada en EE. UU., donde suele estar el codespace.
  - `GET https://api.exchange.coinbase.com/products/BTC-USD/stats` → `last` (precio) y `open` (hace 24 h), como texto. Cambio = `(last - open) / open * 100`. Si la moneda no existe, responde 404.
  - Con `httpx.AsyncClient(timeout=10, headers={"User-Agent": "taller-mcp"})`.

### Rangos vigilados (cuando los pida)

- Guárdalos en `.estado.json`, que ya está en `.gitignore`: así sobreviven a los reinicios.
- `vigilar_rango(simbolo, minimo, maximo)`: comprueba que `0 < minimo < maximo` y que la moneda existe en Coinbase **antes** de guardar. Contesta con el precio de ahora y si está dentro o fuera.
- `dejar_de_vigilar(simbolo)` lo quita.
- La web los lee de una ruta nueva, `@mcp.custom_route("/api/rangos", methods=["GET"])`, que devuelve un `JSONResponse`. Va **antes** del bloque de arranque.

## La web: `web/radar.html`

Un solo archivo HTML, con el CSS y el JavaScript dentro y sin librerías. Que se vea bien en el móvil. Fondo `#03050F`, tarjetas `#0B1230`, texto `#F1EFFF`, acento `#9FDBFF`, verde `#4ADE9C` y rojo `#FF8593`.

- **Tiempo real:** el navegador se conecta directamente a Coinbase, sin clave: `new WebSocket("wss://ws-feed.exchange.coinbase.com")`. Al abrir, envía `{"type":"subscribe","product_ids":["BTC-USD","ETH-USD","SOL-USD"],"channels":["ticker"]}`. En los mensajes con `type === "ticker"` usa `product_id`, `price` y `open_24h` (los números llegan como texto).
- Si se corta, muestra «Sin conexión» y reintenta a los 3 segundos.
- Llegan muchos mensajes por segundo: guarda el último y repinta cada medio segundo.
- Números en formato español (`toLocaleString("es-ES")`).
- Escribe los textos con `textContent`, nunca con `innerHTML`: los rangos los puede mandar cualquiera que tenga la dirección.
- Con rangos: pide `/api/rangos` cada 3 segundos, suscríbete a las monedas nuevas, dibuja una barra de mínimo a máximo con el precio dentro y márcala en rojo cuando esté fuera.

## Arrancar y comprobar

- **El servidor lo arranca la persona**, no tú: en una **segunda terminal**, `python server.py`. Dile también que ponga el puerto 8000 en público: pestaña PORTS → clic derecho → Port Visibility → Public. Se reinicia solo al guardar un `.py`.
- Antes de que esté arrancado, comprueba solo `python -m py_compile server.py`.
- Ya arrancado, espera 3 segundos tras cada cambio y prueba:

```bash
python probar.py                                                          # lista las herramientas y prueba precio_cripto
python probar.py vigilar_rango '{"simbolo":"ETH","minimo":1,"maximo":2}'  # otra herramienta; luego quita el rango de prueba
curl -s -o /dev/null -w "%{http_code}" localhost:8000/web/radar.html      # la web: 200
echo "https://$CODESPACE_NAME-8000.$GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN"   # la dirección pública
```

- Da siempre la **dirección pública**, no `localhost`. Para Claude, con `/mcp` al final.
- Si su enlace no abre o claude.ai no conecta, casi siempre es el puerto en privado.
- Tras añadir una herramienta, recuérdale que abra un **chat nuevo** en claude.ai.
