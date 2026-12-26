# 🧠 Crea tu servidor MCP hablando con Claude

Aquí **no hay ningún servidor hecho**: lo vas a crear tú, pidiéndoselo en español a **Claude Code**. Acabarás con dos cosas tuyas:

- un **servidor MCP**, para que Claude consulte precios y vigile rangos;
- una **web** con esos precios y rangos en tiempo real.

Todo pasa en el navegador. Los textos para copiar están también en [PROMPTS.md](PROMPTS.md).

**Necesitas** una cuenta de GitHub (gratis) y una de Claude **Pro o Max**: Claude Code no funciona con la gratuita.

## 1. Abre tu codespace

En la página de la plantilla: **Use this template → Open in a codespace**. Tarda 2-3 minutos.

## 2. Abre Claude Code

En la terminal de abajo, escribe `claude`. Elige un tema de colores, entra con tu **cuenta de Claude con suscripción** y pega el código que te da. Si pregunta si confías en la carpeta, di que sí.

## 3. Crea el servidor

```text
Crea desde cero mi servidor MCP en server.py. De momento quiero una sola herramienta, precio_cripto: le digo una moneda, como BTC, y me da su precio en dólares y cuánto ha cambiado en 24 horas. Explícame en pocas líneas qué has hecho y cómo lo arranco.
```

Te pedirá permiso para crear el archivo: acepta.

## 4. Arráncalo y hazlo público ⚠️

1. Abre una **segunda terminal** con el **+** y escribe `python server.py`. Déjala así: se reinicia sola con cada cambio.
2. En la pestaña **PORTS**, clic derecho sobre el puerto **8000** → **Port Visibility → Public**. Sin esto, Claude no podrá conectarse.

Vuelve a la terminal de Claude Code:

```text
Ya está arrancado y el puerto 8000 es público. Prueba la herramienta con BTC y dame la dirección que tengo que poner en Claude.
```

## 5. Conéctalo a tu Claude

En **claude.ai**: **Ajustes → Conectores → Añadir conector personalizado**. Nombre: `Mi MCP`. Dirección: la que acaba en **`/mcp`**. En un chat nuevo:

```text
Usa Mi MCP: ¿a cuánto está Bitcoin?
```

## 6. Crea tu web

En Claude Code:

```text
Hazme una web con el precio de BTC, ETH y SOL en tiempo real. Una tarjeta por moneda, en verde si sube y en rojo si baja. Que se vea bien en el móvil. Cuando esté, dame el enlace.
```

Es una web de verdad: abre el enlace en tu móvil.

## 7. Vigila rangos desde Claude

En Claude Code:

```text
Quiero vigilar rangos desde Claude. Crea dos herramientas: vigilar_rango, con la moneda, el mínimo y el máximo, y dejar_de_vigilar. En la web, enseña dónde está el precio dentro de cada rango y avísame en rojo si se sale, sin recargar la página.
```

Y en claude.ai, en un **chat nuevo** y con la web a la vista:

```text
Con MetaPro Copiloto IA, mira el rango semanal de ETH. Después ponlo a vigilar en Mi MCP.
```

Sin el Copiloto, dale tú los números: «Con Mi MCP, vigila ETH entre 1.200 y 1.800 dólares».

## Si algo falla

| Lo que ves | Qué hacer |
|---|---|
| `claude: command not found` | El codespace aún se está preparando. Espera un minuto y abre otra terminal. |
| Claude Code no te deja entrar | Hace falta una cuenta **Pro o Max**. |
| Claude no conecta, o sale una página de GitHub | El puerto 8000 está en **privado**: paso 4. |
| `404 Not Found` | Falta `/mcp` al final de la dirección. |
| claude.ai no ve la herramienta nueva | Abre un chat nuevo. Si sigue igual, quita el conector y vuelve a añadirlo. |
| Un error en rojo en la segunda terminal | Cópialo y pégaselo a Claude Code: «arregla este error». |
| La dirección deja de funcionar | El codespace se duerme tras 30 minutos sin uso. Ábrelo y repite el paso 4. |
| Te has quedado atrás | Al final de [PROMPTS.md](PROMPTS.md) tienes cómo poner la versión terminada. |

## Al terminar

- Tu servidor y tu web son **públicos**: quien tenga la dirección puede verlos y usar tus herramientas. No pongas claves ni datos personales.
- Páralo en github.com/codespaces → **⋯ → Stop codespace**.

Información educativa, no asesoramiento financiero.
