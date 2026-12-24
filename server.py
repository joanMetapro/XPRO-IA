"""
Tu primer servidor MCP  +  tus webs, todo en el mismo sitio.

  - /mcp         -> el servidor MCP (lo que conectas a Claude)
  - /            -> el panel web: lo que hace Claude, en directo
  - /web/...     -> cualquier página que pongas en la carpeta web/

Arrancar:   python server.py
Se reinicia solo cada vez que guardas un cambio en un .py (no hace falta Ctrl+C).
"""

import json
import os
from datetime import datetime
from pathlib import Path

import httpx
import uvicorn
from mcp.server.mcpserver import MCPServer
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse
from starlette.staticfiles import StaticFiles

PUERTO = 8000

mcp = MCPServer(
    "mi-primer-mcp",
    instructions="Servidor de prueba del taller: precios cripto, índice de miedo y codicia y notas en un panel web.",
)

CARPETA = Path(__file__).resolve().parent
WEB = CARPETA / "web"

# Lo que se enseña en el panel web: últimas llamadas de Claude y notas guardadas.
# Se guarda en .estado.json para que no se pierda cuando el servidor se reinicia.
ESTADO = CARPETA / ".estado.json"
_guardado = json.loads(ESTADO.read_text()) if ESTADO.exists() else {}
llamadas: list[dict] = _guardado.get("llamadas", [])
notas: list[dict] = _guardado.get("notas", [])


def guardar_estado() -> None:
    ESTADO.write_text(json.dumps({"llamadas": llamadas, "notas": notas}, ensure_ascii=False))


def apuntar(herramienta: str, entrada: dict, resultado: str) -> None:
    """Guarda cada llamada para que aparezca en el panel en directo."""
    llamadas.insert(0, {
        "hora": datetime.now().strftime("%H:%M:%S"),
        "herramienta": herramienta,
        "entrada": entrada,
        "resultado": resultado,
    })
    del llamadas[30:]
    guardar_estado()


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
    guardar_estado()
    resultado = "Nota guardada. Ya se ve en el panel web."
    apuntar("guardar_nota", {"texto": texto}, resultado)
    return resultado


# ✏️  AQUÍ VAN TUS HERRAMIENTAS NUEVAS.
#     Pídeselas a Claude Code en la terminal, por ejemplo:
#     «crea una herramienta que convierta euros a dólares».


# ─────────────────────────── PANEL Y WEBS ───────────────────────────


@mcp.custom_route("/", methods=["GET"])
async def panel(request: Request) -> FileResponse:
    return FileResponse(WEB / "panel.html")


@mcp.custom_route("/api/estado", methods=["GET"])
async def estado(request: Request) -> JSONResponse:
    herramientas = [{"nombre": h.name, "descripcion": h.description} for h in await mcp.list_tools()]
    webs = sorted(f"/web/{p.relative_to(WEB).as_posix()}" for p in WEB.rglob("*.html") if p.name != "panel.html")
    return JSONResponse({"herramientas": herramientas, "llamadas": llamadas, "notas": notas, "webs": webs})


# ─────────────────────────── ARRANQUE ───────────────────────────

# stateless_http=True -> si el servidor se reinicia, Claude no se queda con una sesión rota.
# host="0.0.0.0"      -> acepta peticiones que llegan desde fuera (Codespaces, túneles...).
#   Con "127.0.0.1" el SDK sólo admite "localhost" y responde 421 «Invalid Host header».
app = mcp.streamable_http_app(stateless_http=True, host="0.0.0.0")
app.mount("/web", StaticFiles(directory=WEB, html=True))  # todo lo de web/ se ve en /web/...

if __name__ == "__main__":
    codespace = os.environ.get("CODESPACE_NAME")
    dominio = os.environ.get("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev")
    base = f"https://{codespace}-{PUERTO}.{dominio}" if codespace else f"http://localhost:{PUERTO}"
    print("\n" + "═" * 64)
    print(f"  Panel web:            {base}/")
    print(f"  Tus webs:             {base}/web/...")
    print(f"  URL para Claude:      {base}/mcp")
    if codespace:
        print("  ⚠️  El puerto 8000 tiene que estar en PÚBLICO (pestaña PORTS)")
    print("  🔄 Se reinicia solo al guardar cambios en los .py")
    print("═" * 64 + "\n")

    uvicorn.run("server:app", host="0.0.0.0", port=PUERTO, reload=True,
                reload_dirs=[str(CARPETA)], access_log=False)
