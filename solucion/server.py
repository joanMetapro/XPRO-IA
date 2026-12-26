"""Mi servidor MCP y mis webs, todo en uno.  Arrancar: python server.py"""

import json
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
ESTADO = CARPETA / ".estado.json"  # los rangos vigilados: así sobreviven a un reinicio

mcp = MCPServer("mi-mcp", instructions="Precios de criptomonedas y vigilancia de rangos en una web.")


async def cotizacion(simbolo: str) -> dict | None:
    """Precio y cambio en 24 h en Coinbase. None si no existe esa moneda."""
    async with httpx.AsyncClient(timeout=10, headers={"User-Agent": "taller-mcp"}) as cliente:
        r = await cliente.get(f"https://api.exchange.coinbase.com/products/{simbolo}-USD/stats")
    if r.status_code != 200:
        return None
    datos = r.json()
    precio, apertura = float(datos["last"]), float(datos["open"])
    return {"precio": precio, "cambio": (precio - apertura) / apertura * 100}


def leer_rangos() -> dict:
    return json.loads(ESTADO.read_text()).get("rangos", {}) if ESTADO.exists() else {}


def guardar_rangos(rangos: dict) -> None:
    ESTADO.write_text(json.dumps({"rangos": rangos}))


# ───────────── HERRAMIENTAS ─────────────


@mcp.tool()
async def precio_cripto(simbolo: str) -> str:
    """Precio actual en dólares de una criptomoneda (BTC, ETH, SOL...) y su cambio en 24 horas."""
    simbolo = simbolo.upper().strip()
    try:
        c = await cotizacion(simbolo)
    except httpx.HTTPError:
        return "Coinbase no contesta ahora mismo. Prueba en un minuto."
    if not c:
        return f"No encuentro {simbolo}. Prueba con BTC, ETH o SOL."
    return f"{simbolo}: {c['precio']:,.2f} $ ({c['cambio']:+.2f} % en 24 h)"


@mcp.tool()
async def vigilar_rango(simbolo: str, minimo: float, maximo: float) -> str:
    """Pone a vigilar en la web un rango de precios, en dólares, de una criptomoneda. Si ya había uno, lo cambia."""
    simbolo = simbolo.upper().strip()
    if not 0 < minimo < maximo:
        return "El mínimo tiene que ser mayor que cero y menor que el máximo."
    try:
        c = await cotizacion(simbolo)
    except httpx.HTTPError:
        return "Coinbase no contesta ahora mismo. Prueba en un minuto."
    if not c:
        return f"No encuentro {simbolo}. Prueba con BTC, ETH o SOL."
    rangos = leer_rangos()
    rangos[simbolo] = {"minimo": minimo, "maximo": maximo}
    guardar_rangos(rangos)
    donde = "dentro" if minimo <= c["precio"] <= maximo else "FUERA"
    return f"Vigilando {simbolo} entre {minimo:,.2f} y {maximo:,.2f} $. Ahora está a {c['precio']:,.2f} $: {donde} del rango."


@mcp.tool()
def dejar_de_vigilar(simbolo: str) -> str:
    """Quita de la web el rango vigilado de una criptomoneda."""
    simbolo = simbolo.upper().strip()
    rangos = leer_rangos()
    if rangos.pop(simbolo, None) is None:
        return f"No estaba vigilando {simbolo}."
    guardar_rangos(rangos)
    return f"He quitado el rango de {simbolo}."


# ───────────── WEB ─────────────


@mcp.custom_route("/", methods=["GET"])
async def inicio(request: Request):
    if (WEB / "radar.html").exists():
        return RedirectResponse("/web/radar.html")
    return PlainTextResponse("Tu servidor MCP funciona. Para conectarlo a Claude, añade /mcp a esta dirección.")


@mcp.custom_route("/api/rangos", methods=["GET"])
async def api_rangos(request: Request) -> JSONResponse:
    return JSONResponse(leer_rangos())


# ───────────── ARRANQUE ─────────────

app = mcp.streamable_http_app(stateless_http=True, host="0.0.0.0")
app.mount("/web", StaticFiles(directory=WEB, html=True))

if __name__ == "__main__":
    nombre = os.environ.get("CODESPACE_NAME")
    dominio = os.environ.get("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev")
    base = f"https://{nombre}-8000.{dominio}" if nombre else "http://localhost:8000"
    print(f"\n  Tu web:           {base}/\n  Para Claude:      {base}/mcp\n  Pon el puerto 8000 en PÚBLICO (pestaña PORTS)\n")
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True, reload_dirs=[str(CARPETA)], access_log=False)
