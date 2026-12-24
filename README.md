# 🧠 Crea tu servidor MCP hablando con Claude

En este taller vas a tener **tu propio servidor MCP**, una «caja de herramientas» que Claude puede usar, y **tus propias webs online**. No vas a escribir código: se lo vas a pedir a **Claude Code**, el Claude que trabaja dentro de la terminal y cambia los archivos por ti.

Todo pasa en el navegador. No tienes que instalar nada.

---

## 0. Antes de empezar

- Una cuenta de **GitHub** (gratis) con la sesión iniciada.
- Una cuenta de **Claude Pro o Max**. Claude Code no funciona con la cuenta gratuita.

## 1. Abre tu copia

1. Arriba a la derecha de esta página: **Use this template → Open in a codespace**.
2. Espera 2-3 minutos mientras se prepara. Cuando veas este README abierto, ya está.

## 2. Arranca el servidor

En la **terminal** (abajo):

```bash
python server.py
```

Verás algo así:

```
  Panel web:            https://tu-codespace-8000.app.github.dev/
  Tus webs:             https://tu-codespace-8000.app.github.dev/web/...
  URL para Claude:      https://tu-codespace-8000.app.github.dev/mcp
```

Deja esta terminal tranquila: el servidor **se reinicia solo** cada vez que Claude cambia algo.

## 3. Hazlo público ⚠️ (el paso que todo el mundo olvida)

1. Abajo, pestaña **PORTS** (Puertos).
2. Clic derecho sobre el puerto **8000** → **Port Visibility** → **Public**.

Si no lo haces, sólo tú podrás ver tus webs y Claude no podrá conectarse.

## 4. Abre tu panel web

En la pestaña PORTS, pasa el ratón por la dirección del puerto 8000 y pulsa el icono del 🌐 globo. Es **tu web, online**: puedes mandar el enlace a quien quieras y lo verá desde su móvil.

## 5. Abre Claude Code

1. Abre una **segunda terminal**: el **+** de la terminal.
2. Escribe:

   ```bash
   claude
   ```

3. La primera vez te hará un par de preguntas (el tema de colores: elige cualquiera) y te pedirá iniciar sesión. Elige la opción de **cuenta de Claude con suscripción** (Pro/Max), abre el enlace que te da, acepta y pega en la terminal el código que te muestra.
4. Si te pregunta si confías en esta carpeta, di que **sí**.

Ya puedes hablarle en español normal. Claude Code ya sabe cómo está montado tu proyecto: lo tiene explicado en `CLAUDE.md`.

## 6. Pídele tu primera herramienta

Escríbele en Claude Code:

> Crea una herramienta que convierta una cantidad de euros a dólares, o entre otras monedas.

Claude Code te enseñará el cambio y te pedirá permiso para guardarlo: acepta. Cuando acabe, mira tu panel: la herramienta nueva ya sale en la lista.

## 7. Úsala desde claude.ai

1. En **claude.ai**: **Ajustes → Conectores → Añadir conector personalizado**.
2. Nombre: `Mi MCP`. URL: la que termina en **`/mcp`** (en el panel tienes un botón para copiarla).
3. Abre un chat nuevo, comprueba que el conector está activado y pídele:

> Convierte 250 euros a dólares, mira a cuánto está BTC y apúntalo todo en mi panel.

Mira tu panel: verás aparecer cada herramienta que usa Claude y la nota que te deja. 🎉

Cada vez que añadas una herramienta nueva, **abre un chat nuevo** en claude.ai para que la vea.

## 8. Ideas para pedirle a Claude Code

**Herramientas nuevas:**
- «Crea una herramienta que me diga el tiempo que hace en una ciudad.»
- «Haz una herramienta que me dé el precio de varias criptomonedas a la vez.»
- «Crea una herramienta que cuente los días que faltan para una fecha.»

**Webs:**
- «Hazme una web que enseñe el precio de BTC, ETH y SOL y se actualice sola.»
- «Haz una página de presentación sobre mí, con mi nombre y mis aficiones.»
- «Cambia los colores de mi panel a tonos verdes.»

Las webs que cree aparecen en tu panel, en **Mis webs**, con su enlace público.

Si algo no sale como querías, díselo tal cual: «no me gusta el color», «da un error», «hazlo más grande»…

## 9. Si algo falla

| Lo que ves | Qué hacer |
|---|---|
| `claude: command not found` | El codespace aún se está preparando. Espera un minuto, cierra la terminal y abre otra. |
| Claude Code no te deja entrar | Hace falta una cuenta **Pro o Max**. |
| Claude no puede conectar o pide iniciar sesión en GitHub | El puerto 8000 está en **privado**: paso 3. |
| `404 Not Found` | Te falta `/mcp` al final de la URL que le diste a Claude. |
| claude.ai no ve tu herramienta nueva | Abre un chat nuevo. Si sigue sin verla, quita el conector en Ajustes y vuelve a añadirlo. |
| El panel dice «servidor apagado» | Mira la primera terminal. Si sale un error en rojo, cópialo y pásaselo a Claude Code: «arregla este error». Si no hay nada corriendo, escribe otra vez `python server.py`. |
| La URL ya no funciona después de un rato | El codespace se duerme tras 30 min sin uso. Vuelve a abrirlo y repite los pasos 2 y 3. |

## 10. Al terminar

- Tu servidor y tus webs son **públicos**: no pongas contraseñas ni claves en ellos.
- Para el codespace cuando acabes: en github.com/codespaces → **⋯ → Stop codespace**. Las horas gratis de GitHub se gastan sólo mientras está encendido.

---

### ¿Qué hay en esta carpeta?

| Archivo | Para qué sirve |
|---|---|
| `server.py` | El servidor MCP (herramientas) y la web, todo en uno. |
| `web/` | Tus webs. `panel.html` es el panel; las que cree Claude van aquí también. |
| `CLAUDE.md` | Las instrucciones que lee Claude Code para trabajar en tu proyecto. |
| `probar.py` | Prueba el servidor sin Claude. |
| `.devcontainer/` | Prepara el codespace (Python, Claude Code y librerías) al abrirlo. |
