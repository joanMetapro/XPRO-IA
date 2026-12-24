# Instrucciones para Claude Code

Este proyecto es la plantilla de un **taller para principiantes**: la persona que te habla está aprendiendo, seguramente nunca ha programado y te pide cosas en español normal. Tu trabajo es crear o cambiar las herramientas de su servidor MCP y sus webs, y que pueda ver el resultado en el navegador.

## Cómo hablarle

- En español, frases cortas, sin jerga. Si usas un término técnico (herramienta, MCP, endpoint…), explícalo en media línea.
- Haz el cambio directamente: no le pidas que edite código a mano.
- Al terminar, dile en 2-4 líneas **qué has hecho** y **dónde verlo**: el enlace del panel o de la web, y una frase que puede decirle a Claude en claude.ai para probar la herramienta. Para dar enlaces, usa la URL pública (ver «Direcciones»).
- Si pide algo que necesita una clave de API, una contraseña o datos personales, explícale que este repositorio y su web son **públicos** y propón una API gratuita sin clave.

## Cómo está montado

- `server.py`: el servidor MCP y la web, en un solo proceso, puerto 8000.
  - El servidor ya está arrancado en una terminal con `python server.py` y **se reinicia solo** al guardar cualquier `.py`. No lo arranques otra vez ni lo pares: si `localhost:8000` no responde, dile que en su terminal escriba `python server.py`.
  - `/mcp` es el servidor MCP (lo que se conecta a claude.ai), `/` es el panel y `/web/…` sirve todo lo que haya en la carpeta `web/`.
- `web/panel.html`: el panel, que se actualiza en directo. Los colores están arriba, en `:root`.
- `web/`: aquí van las webs nuevas, como `web/mi-web.html`. Salen solas en el panel, en «Mis webs». Hazlas de un solo archivo HTML con el CSS y el JS dentro, sin pasos de compilación, que se vean bien en el móvil.
- `probar.py`: cliente de prueba (ver «Comprobar»).

## Añadir una herramienta MCP

Va en `server.py`, debajo del comentario `✏️ AQUÍ VAN TUS HERRAMIENTAS NUEVAS`:

```python
@mcp.tool()
async def convertir_moneda(cantidad: float, de: str, a: str) -> str:
    """Convierte una cantidad entre monedas normales (EUR, USD, GBP...)."""
    async with httpx.AsyncClient(timeout=10) as cliente:
        r = await cliente.get(f"https://api.frankfurter.dev/v1/latest?amount={cantidad}&from={de.upper()}&to={a.upper()}")
    valor = r.json()["rates"][a.upper()]
    resultado = f"{cantidad} {de.upper()} = {valor} {a.upper()}"
    apuntar("convertir_moneda", {"cantidad": cantidad, "de": de, "a": a}, resultado)
    return resultado
```

Reglas:
- **La librería es `mcp==2.4.1` (v2).** Se usa `MCPServer` (`from mcp.server.mcpserver import MCPServer`), no `FastMCP`. `from mcp.server.fastmcp import …` da error. Muchos ejemplos de internet son de la v1: no los copies.
- El docstring es lo que lee Claude para decidir cuándo usar la herramienta: que sea concreto y diga qué datos devuelve.
- Llama a `apuntar(nombre, entrada, resultado)` antes del `return`, para que la llamada salga en el panel.
- Devuelve un texto legible. Si la API falla, devuelve un mensaje claro en vez de dejar que salte una excepción.
- Peticiones HTTP con `httpx.AsyncClient(timeout=10)`. Usa APIs **gratuitas y sin clave**. El codespace suele estar en EE. UU.: Binance, por ejemplo, está bloqueada (para precios cripto usa Coinbase, como `precio_cripto`).
- Si necesita una librería nueva, añádela a `requirements.txt` e instálala con `pip install --user <paquete>`.

## Comprobar

Después de cada cambio en una herramienta, espera unos 2 segundos a que el servidor se reinicie y pruébala:

```bash
python probar.py                                   # lista las herramientas y prueba precio_cripto
python probar.py convertir_moneda '{"cantidad": 250, "de": "EUR", "a": "USD"}'
```

Si `probar.py` dice que el servidor no contesta, casi siempre es un error en `server.py`: compruébalo con `python -m py_compile server.py`, arréglalo y espera 2 segundos. Mientras `server.py` tenga un error, el panel dice «servidor apagado».

Para una web, comprueba que responde: `curl -s -o /dev/null -w "%{http_code}" localhost:8000/web/mi-web.html`.

## Direcciones

En el codespace, la URL pública es `https://$CODESPACE_NAME-8000.$GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN`. Sácala con:

```bash
echo "https://$CODESPACE_NAME-8000.$GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN"
```

Sólo funciona desde fuera si el puerto 8000 está en **público** (pestaña PORTS → clic derecho → Port Visibility → Public). Si la persona dice que su enlace no abre o que claude.ai no conecta, lo primero es eso.

Después de añadir o cambiar una herramienta, en claude.ai tiene que **abrir un chat nuevo** para que Claude la vea. Si sigue sin verla, que quite y vuelva a añadir el conector.

## No tocar

Esto está así a propósito; cambiarlo rompe el taller:
- `host="0.0.0.0"` y `stateless_http=True` en `server.py`. Con `127.0.0.1` el proxy de Codespaces da «421 Invalid Host header». Sin `stateless_http`, claude.ai se queda con una sesión rota en cada reinicio.
- El puerto 8000 y la ruta `/mcp`.
- El arranque con `uvicorn.run("server:app", reload=True, …)`: es lo que hace que se reinicie solo.
- No pongas claves, tokens ni contraseñas en ningún archivo: el repositorio y la web son públicos.
