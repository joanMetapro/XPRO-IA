"""
Tu primer servidor MCP  +  un panel web en el mismo sitio.

  - /mcp  -> el servidor MCP (lo que conectas a Claude)
  - /     -> un panel web que ve cualquiera con el enlace

Arrancar:   python server.py
"""

import os
from datetime import datetime

import httpx
from mcp.server.mcpserver import MCPServer
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse

PUERTO = 8000

mcp = MCPServer(
    "mi-primer-mcp",
    instructions="Servidor de prueba del taller: precios cripto, índice de miedo y codicia y notas en un panel web.",
)

# Lo que se enseña en el panel web: últimas llamadas de Claude y notas guardadas.
llamadas: list[dict] = []
notas: list[dict] = []


def apuntar(herramienta: str, entrada: dict, resultado: str) -> None:
    """Guarda cada llamada para que aparezca en el panel en directo."""
    llamadas.insert(0, {
        "hora": datetime.now().strftime("%H:%M:%S"),
        "herramienta": herramienta,
        "entrada": entrada,
        "resultado": resultado,
    })
    del llamadas[30:]


# ─────────────────────────── HERRAMIENTAS ───────────────────────────
# Cada función con @mcp.tool() es una herramienta que Claude puede usar.
# El texto entre """ """ es lo que Claude lee para saber cuándo usarla.


@mcp.tool()
async def precio_cripto(simbolo: str) -> str:
    """Precio actual en dólares de una criptomoneda (BTC, ETH, SOL...) y su variación en 24 h."""
    simbolo = simbolo.upper().strip()
    url = f"https://api.exchange.coinbase.com/products/{simbolo}-USD/stats"
    async with httpx.AsyncClient(timeout=10, headers={"User-Agent": "taller-mcp"}) as cliente:
        r = await cliente.get(url)
    if r.status_code != 200:
        resultado = f"No encuentro {simbolo}. Prueba con BTC, ETH o SOL."
    else:
        datos = r.json()
        precio, apertura = float(datos["last"]), float(datos["open"])
        cambio = (precio - apertura) / apertura * 100
        resultado = f"{simbolo}: {precio:,.2f} $ ({cambio:+.2f} % en 24 h)"
    apuntar("precio_cripto", {"simbolo": simbolo}, resultado)
    return resultado


@mcp.tool()
async def miedo_y_codicia() -> str:
    """Índice de miedo y codicia del mercado cripto (0 = miedo extremo, 100 = codicia extrema)."""
    async with httpx.AsyncClient(timeout=10) as cliente:
        r = await cliente.get("https://api.alternative.me/fng/?limit=1")
    dato = r.json()["data"][0]
    resultado = f"Índice de miedo y codicia: {dato['value']} ({dato['value_classification']})"
    apuntar("miedo_y_codicia", {}, resultado)
    return resultado


@mcp.tool()
def guardar_nota(texto: str) -> str:
    """Guarda una nota en el panel web del alumno. Úsala cuando te pidan apuntar o anotar algo."""
    notas.insert(0, {"hora": datetime.now().strftime("%H:%M:%S"), "texto": texto})
    resultado = "Nota guardada. Ya se ve en el panel web."
    apuntar("guardar_nota", {"texto": texto}, resultado)
    return resultado


# ✏️  EJERCICIO: quita las almohadillas (#) de estas líneas, guarda,
#     reinicia el servidor (Ctrl+C y otra vez python server.py)
#     y pídele a Claude: «convierte 250 euros a dólares».
#
# @mcp.tool()
# async def convertir_moneda(cantidad: float, de: str, a: str) -> str:
#     """Convierte una cantidad entre monedas normales (EUR, USD, GBP...)."""
#     async with httpx.AsyncClient(timeout=10) as cliente:
#         r = await cliente.get(f"https://api.frankfurter.dev/v1/latest?amount={cantidad}&from={de.upper()}&to={a.upper()}")
#     valor = r.json()["rates"][a.upper()]
#     resultado = f"{cantidad} {de.upper()} = {valor} {a.upper()}"
#     apuntar("convertir_moneda", {"cantidad": cantidad, "de": de, "a": a}, resultado)
#     return resultado


# ─────────────────────────── PANEL WEB ───────────────────────────


@mcp.custom_route("/", methods=["GET"])
async def panel(request: Request) -> FileResponse:
    return FileResponse(os.path.join(os.path.dirname(__file__), "web", "panel.html"))


@mcp.custom_route("/api/estado", methods=["GET"])
async def estado(request: Request) -> JSONResponse:
    herramientas = [{"nombre": h.name, "descripcion": h.description} for h in await mcp.list_tools()]
    return JSONResponse({"herramientas": herramientas, "llamadas": llamadas, "notas": notas})


# ─────────────────────────── ARRANQUE ───────────────────────────

if __name__ == "__main__":
    codespace = os.environ.get("CODESPACE_NAME")
    dominio = os.environ.get("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev")
    base = f"https://{codespace}-{PUERTO}.{dominio}" if codespace else f"http://localhost:{PUERTO}"
    print("\n" + "═" * 64)
    print(f"  Panel web:            {base}/")
    print(f"  URL para Claude:      {base}/mcp")
    if codespace:
        print("  ⚠️  El puerto 8000 tiene que estar en PÚBLICO (pestaña PORTS)")
    print("═" * 64 + "\n")

    # host="0.0.0.0" -> acepta peticiones que llegan desde fuera (Codespaces, túneles...).
    #   Con "127.0.0.1" el SDK sólo admite "localhost" y responde 421 «Invalid Host header».
    # stateless_http=True -> si reinicias el servidor, Claude no se queda con una sesión rota.
    mcp.run("streamable-http", host="0.0.0.0", port=PUERTO, stateless_http=True)
