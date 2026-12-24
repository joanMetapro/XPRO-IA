# Taller MCP · notas de desarrollo

Plantilla para el taller presencial del **27/12/2026**: cada alumno abre un GitHub Codespace, arranca un servidor MCP con un panel web, lo hace público y lo conecta a claude.ai.

Este archivo es para quien siga desarrollando la plantilla. El README es para los alumnos.

## Estado (24/12/2026)

- Probado de punta a punta: instalación limpia desde `requirements.txt`, servidor por una URL HTTPS pública (túnel de Cloudflare), handshake nuevo y antiguo de MCP, panel en escritorio y móvil, ejercicio descomentado. Joan lo conectó en claude.ai y funcionó.
- **Pendiente:** subirlo a GitHub como *template repository* y hacer una pasada completa en un Codespace real (sobre todo el paso de poner el puerto en público).
- **Pendiente:** poner el enlace del repositorio en la guía (ver «La guía» más abajo).

## Dónde está cada cosa

| Ruta | Qué es |
|---|---|
| `/home/ubuntu/mcp_taller/` | La plantilla (lo que se sube a GitHub). |
| `server.py` | Servidor MCP + panel web, todo en un proceso, puerto 8000. |
| `web/panel.html` | El panel (HTML+CSS+JS sin dependencias). Lee `/api/estado` cada 2 s. |
| `probar.py` | Cliente de prueba para los alumnos; da mensajes de error comprensibles. |
| `.devcontainer/devcontainer.json` | Imagen `python:3.12`, `pip install` al crear el codespace, puerto 8000, `TZ=Europe/Madrid`. |
| `.deps/` | Dependencias instaladas **sólo en este servidor** (no hay venv). No se sube. |
| `/home/ubuntu/mcp_taller_material/guia/` | Guía para alumnos (HTML + `panel.jpg`). |
| `/home/ubuntu/mcp_taller_material/guia_taller_mcp.pdf` | La misma guía en PDF. |
| `/home/ubuntu/mcp_taller_material/herramientas/` | Scripts: regenerar el PDF, la captura del panel y llamadas de demo. |

Guía online (artifact de Claude, privado hasta que se comparta): https://claude.ai/artifact/2bCEittiTL87BDiFkqvacP, con slug `0cdf5a04-cc0f-4b68-a72d-564b7f0cced0`.

## Cómo funciona

- **Un solo proceso y un solo puerto.** `MCPServer.run("streamable-http")` levanta uvicorn/Starlette. El endpoint MCP está en `/mcp` y las rutas extra se añaden con `@mcp.custom_route`: `/` sirve el panel y `/api/estado` devuelve JSON con las herramientas, las llamadas y las notas. Así el alumno tiene **una sola URL pública** para las dos cosas.
- **Estado en memoria.** Las listas `llamadas` (últimas 30) y `notas` se pierden al reiniciar. Es a propósito, para no meter una base de datos en el taller.
- **`apuntar()`.** Cada herramienta lo llama al final para que su llamada salga en el panel. Una herramienta nueva que no lo llame funciona igual, pero no aparece en «Lo que Claude está haciendo».
- **El panel** usa siempre `textContent`. Las notas las escribe Claude o cualquiera que conozca la URL, así que nunca se interpretan como HTML (comprobado con `<b>`).

## Decisiones que no hay que deshacer

1. **`mcp==2.4.1` fijado.** En la v2, `FastMCP` pasa a llamarse `MCPServer` (`from mcp.server.mcpserver import MCPServer`) y `from mcp.server.fastmcp import …` da error. Los tutoriales de internet y muchas IA escriben código v1. Si se sube de versión, hay que probar otra vez todo.
2. **`host="0.0.0.0"`.** Con `127.0.0.1` el SDK activa solo la protección contra DNS rebinding, que sólo admite el Host `localhost`. Detrás del proxy de Codespaces responde **421 Invalid Host header** (lo reproduje). Con `0.0.0.0` no se añade esa protección.
3. **`stateless_http=True`.** Los alumnos reinician el servidor al añadir herramientas. Con sesiones, claude.ai se quedaría con un id de sesión que ya no existe.
4. **Coinbase en lugar de Binance** para los precios (`api.exchange.coinbase.com/products/X-USD/stats`, sin clave). Binance bloquea las IP de EE. UU., y los codespaces suelen estar allí.
5. **Frankfurter en `api.frankfurter.dev/v1`.** La dirección antigua `api.frankfurter.app` redirige, y `httpx` no sigue redirecciones por defecto, así que el ejercicio fallaba.
6. **`TZ=Europe/Madrid`** en el devcontainer. Sin ella, las horas del panel salen en UTC.
7. **Puerto público a mano**, sin script. `devcontainer.json` no permite fijar la visibilidad, y `gh codespace ports visibility` desde dentro depende de los permisos del token: no es fiable. El clic en PORTS es un paso explícito de la guía.

## Probar en este servidor

```bash
cd /home/ubuntu/mcp_taller
PYTHONPATH=.deps python3 server.py                     # arranca en :8000
PYTHONPATH=.deps python3 probar.py                     # prueba en local
PYTHONPATH=.deps python3 ../mcp_taller_material/herramientas/llamadas_demo.py   # handshake antiguo + llena el panel
```

No hay `python3-venv` en el sistema: las dependencias se instalan con `python3 -m pip install --target .deps -r requirements.txt`.

**Probar por una URL pública** (equivale al proxy de Codespaces):

```bash
: > /tmp/cf_vacio.yml
cloudflared tunnel --config /tmp/cf_vacio.yml --no-autoupdate --url http://localhost:8000
```

El `--config` vacío es obligatorio. Sin él, cloudflared recoge `~/.cloudflared` y el túnel muere con «ingress rules…». **No tocar** el cloudflared del sistema (`/etc/cloudflared/config.yml`), que es el de producción. La URL `trycloudflare.com` tarda unos segundos en resolver por DNS. Cuando acabes, para el túnel y el servidor: cualquiera con la URL puede escribir notas.

**Simular la cabecera Host de Codespaces** sin túnel:

```bash
curl -s localhost:8000/mcp -H "Host: x-8000.app.github.dev" -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"t","version":"1"}}}'
```

## Añadir una herramienta

```python
@mcp.tool()
async def nombre(parametro: str) -> str:
    """Descripción: Claude la lee para decidir cuándo usarla. Que sea concreta."""
    resultado = ...
    apuntar("nombre", {"parametro": parametro}, resultado)
    return resultado
```

- Si hace peticiones HTTP: `httpx.AsyncClient(timeout=10)`, con APIs **sin clave** (el repositorio es público) que funcionen desde EE. UU.
- Si se cambia el ejercicio, hay que actualizar también la guía (paso 8 y su bloque de código) y el README.

## Subir la plantilla a GitHub

Archivos que se suben: `server.py`, `probar.py`, `requirements.txt`, `README.md`, `DESARROLLO.md` (opcional), `web/`, `.devcontainer/` y `.gitignore`. **No** se suben `.deps/` ni `__pycache__/`.

1. Crear un repositorio **público** en github.com (por ejemplo `taller-mcp`) y subir los archivos.
2. Settings → marcar **Template repository**.
3. Hacer una pasada completa como alumno: Use this template → Open in a codespace → README pasos 2-7.
4. Opcional: Settings → Codespaces → *prebuild* para que el codespace abra más rápido el día del taller.

## La guía

- Fuente: `/home/ubuntu/mcp_taller_material/guia/index.html` (tema oscuro en pantalla, claro al imprimir con `@media print`).
- Estilo copiado de xproia.metapro.academy (24/12): fondo `#03050F`/`#070B22`, Sora 800 + Inter, degradado `#9FDBFF → #7C8CFF → #B49BFF` en parte de cada titular (`.g`), cuadrícula de fondo, píldoras con punto y tarjetas translúcidas. Esa web está tras el desafío de Cloudflare: `curl` da 403, hay que abrirla con Playwright. Al imprimir, el texto en degradado pasa a violeta sólido, porque en PDF el `background-clip:text` deja una raya.
- El panel de los alumnos (`web/panel.html`) tiene el mismo estilo desde el 24/12. Los colores están arriba, en `:root` con un ✏️; el reto 9 de la guía cita `--acento: #7C8CFF`, así que si cambia hay que actualizar la guía.
- **Enlace del repositorio:** está en `<a id="repo">` del paso 3 y pone «enlace pendiente». Hay que cambiar `href` y texto.
- Después de cambiarla:
  1. Actualizar el artifact con `publish_files` (slug arriba, archivos `index.html` y `panel.jpg`).
  2. Regenerar el PDF: `python3 /home/ubuntu/mcp_taller_material/herramientas/generar_pdf.py`.
- Si cambia el panel, rehacer la captura: arrancar el servidor, ejecutar `llamadas_demo.py` y luego `captura_panel.py`.

## Ideas para más adelante

- Guardar las notas en un JSON para que sobrevivan a un reinicio.
- Un segundo ejercicio con parámetros opcionales o con un *resource* o un *prompt* MCP.
- Autenticación sencilla (token en la URL o cabecera) para explicar por qué un servidor público necesita protección.
- Desplegarlo fuera de Codespaces (VPS, Cloudflare Workers…) para quien quiera dejarlo encendido.
