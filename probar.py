"""
Prueba tu servidor MCP sin Claude: lista las herramientas y llama a una.

  python probar.py                                                -> prueba en local
  python probar.py https://TU-CODESPACE-8000.app.github.dev/mcp   -> prueba la URL pública
  python probar.py convertir_moneda '{"cantidad": 250, "de": "EUR", "a": "USD"}'
                                                                  -> llama a una herramienta concreta
"""

import asyncio
import json
import sys

from mcp import Client

args = sys.argv[1:]
URL = args.pop(0) if args and args[0].startswith("http") else "http://localhost:8000/mcp"
HERRAMIENTA = args[0] if args else "precio_cripto"
ENTRADA = json.loads(args[1]) if len(args) > 1 else ({"simbolo": "BTC"} if not args else {})


async def main() -> None:
    print(f"Conectando a {URL} …")
    async with Client(URL) as cliente:
        herramientas = await cliente.list_tools()
        print("\nHerramientas:")
        for h in herramientas.tools:
            print(f"  • {h.name}: {h.description}")
        resultado = await cliente.call_tool(HERRAMIENTA, ENTRADA)
        texto = " ".join(getattr(c, "text", str(c)) for c in resultado.content)
        print(f"\n{HERRAMIENTA}({json.dumps(ENTRADA, ensure_ascii=False)}) →", texto)
        if resultado.is_error:
            print("\n❌ La herramienta ha dado un error (mira el mensaje de arriba).")
            sys.exit(1)
    print("\n✅ Tu servidor MCP funciona.")


def causa(error: BaseException) -> str:
    """Saca el mensaje de fondo de un error (las librerías los envuelven en grupos)."""
    while isinstance(error, BaseExceptionGroup):
        error = error.exceptions[0]
    while error.__cause__:
        error = error.__cause__
    return f"{type(error).__name__}: {error}"


try:
    asyncio.run(asyncio.wait_for(main(), 30))
except BaseException as e:  # noqa: BLE001 - queremos un mensaje claro, no una traza
    if isinstance(e, KeyboardInterrupt):
        raise
    texto = causa(e)
    if isinstance(e, TimeoutError) or "Timeout" in texto:
        texto = "El servidor no contesta (30 s)."
    print(f"\n❌ No he podido hablar con el servidor.\n   {texto}\n")
    if "no contesta" in texto:
        print("   Mira la terminal donde corre python server.py: si sale un error en rojo, hay que arreglar server.py.")
    if "Connect" in texto or "refused" in texto:
        print("   ¿Está arrancado? En otra terminal: python server.py")
    if "401" in texto or "302" in texto or "403" in texto:
        print("   El puerto 8000 está en PRIVADO: pestaña PORTS → clic derecho → Port Visibility → Public")
    if "421" in texto:
        print("   «Invalid Host header»: arranca el servidor con host=\"0.0.0.0\" (ya viene así en server.py)")
    if "404" in texto or "Not Found" in texto:
        print("   ¿Has puesto /mcp al final de la URL?")
    sys.exit(1)
