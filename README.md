# 🧠 Tu primer servidor MCP (y tu primera web online)

En este taller vas a crear un **servidor MCP**, una «caja de herramientas» que Claude puede usar, y a colgarlo en internet junto con un **panel web** donde verás en directo lo que hace Claude.

Todo pasa en el navegador. No tienes que instalar nada.

---

## 0. Antes de empezar

- Una cuenta de **GitHub** (gratis) con la sesión iniciada.
- Una cuenta de **Claude** en claude.ai que permita añadir *conectores personalizados*.

## 1. Abre tu copia

1. Arriba a la derecha de esta página: **Use this template → Open in a codespace**.
2. Espera 1-2 minutos mientras se prepara. Cuando veas este README abierto a la izquierda, ya está.

## 2. Arranca el servidor

En la **terminal** (abajo):

```bash
python server.py
```

Verás algo así:

```
  Panel web:            https://tu-codespace-8000.app.github.dev/
  URL para Claude:      https://tu-codespace-8000.app.github.dev/mcp
```

## 3. Hazlo público ⚠️ (el paso que todo el mundo olvida)

1. Abajo, pestaña **PORTS** (Puertos).
2. Clic derecho sobre el puerto **8000** → **Port Visibility** → **Public**.

Si no lo haces, sólo tú podrás entrar y Claude no podrá conectarse.

## 4. Abre tu panel web

En la pestaña PORTS, pasa el ratón por la dirección del puerto 8000 y pulsa el icono del 🌐 globo. Es **tu web, online**: puedes mandar el enlace a quien quieras y lo verá desde su móvil.

## 5. (Opcional) Pruébalo sin Claude

Abre una **segunda terminal** (el **+** de la terminal) y ejecuta:

```bash
python probar.py https://tu-codespace-8000.app.github.dev/mcp
```

Si ves `✅ Tu servidor MCP funciona.`, todo está bien.

## 6. Conéctalo a Claude

1. En **claude.ai**: **Ajustes → Conectores → Añadir conector personalizado**.
2. Nombre: `Mi primer MCP`. URL: la del panel, la que termina en **`/mcp`** (en el panel tienes un botón para copiarla).
3. Abre un chat nuevo, comprueba que el conector está activado y pídele:

> ¿A cuánto está BTC y cómo está el índice de miedo y codicia? Apúntalo en mi panel.

Mira tu panel web: verás aparecer cada herramienta que usa Claude y la nota que te deja. 🎉

## 7. ✏️ Ejercicio: crea tu propia herramienta

1. Abre `server.py` y busca **EJERCICIO**.
2. Quita las almohadillas (`#`) del bloque `convertir_moneda`.
3. Guarda (Ctrl+S), para el servidor (**Ctrl+C** en la terminal) y arráncalo otra vez: `python server.py`.
4. Recarga el panel: la herramienta nueva ya sale en la lista.
5. En Claude, abre un chat nuevo y pídele: «convierte 250 euros a dólares».

¿Te atreves con otra? Copia una herramienta, cámbiale el nombre, la descripción y lo que hace. **La descripción importa**: es lo que lee Claude para decidir cuándo usarla.

## 8. Si algo falla

| Lo que ves | Qué hacer |
|---|---|
| Claude no puede conectar o pide iniciar sesión en GitHub | El puerto 8000 está en **privado**: paso 3. |
| `421 Invalid Host header` | El servidor tiene que arrancar con `host="0.0.0.0"` (ya viene así; si lo has cambiado, vuelve a ponerlo). |
| `404 Not Found` | Te falta `/mcp` al final de la URL que le diste a Claude. |
| Claude no ve tu herramienta nueva | ¿Has reiniciado el servidor? Abre un chat nuevo. Si sigue sin verla, quita el conector en Ajustes y vuelve a añadirlo. |
| El panel dice «servidor apagado» | La terminal no tiene `python server.py` corriendo. Arráncalo otra vez. |
| La URL ya no funciona después de un rato | El codespace se duerme tras 30 min sin uso. Vuelve a abrirlo y repite los pasos 2 y 3. |

## 9. Al terminar

- Tu servidor es **público**: no pongas contraseñas ni claves en él.
- Para el codespace cuando acabes: en github.com/codespaces → **⋯ → Stop codespace**. Las horas gratis de GitHub se gastan sólo mientras está encendido.

---

### ¿Qué hay en esta carpeta?

| Archivo | Para qué sirve |
|---|---|
| `server.py` | El servidor MCP (herramientas) y la web, todo en uno. |
| `web/panel.html` | El diseño del panel web. Cámbialo a tu gusto. |
| `probar.py` | Prueba el servidor sin Claude. |
| `.devcontainer/` | Prepara el codespace (Python + librerías) al abrirlo. |
