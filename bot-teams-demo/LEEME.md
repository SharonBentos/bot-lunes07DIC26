# Demo: bot de Teams que responde dudas de Workday con guías

Bot chico para practicar lo que vamos a construir en el reto: corre en tu
máquina, se prueba en **Microsoft 365 Agents Playground** (un simulador de
Teams que no necesita cuenta de Microsoft 365), busca la respuesta en las guías
de la carpeta `guias/`, cita la fuente y dice **"no sé"** si no está.

> Las guías de `guias/` son **ficticias**. No pongas material real de Megalabs acá.

## Qué hace
- Responde preguntas buscando en los `.md` de `guias/` y cita *Guía › Sección*.
- Si no encuentra nada, dice "No sé" y deriva a P&C.
- Perfiles: `/perfil colaborador`, `/perfil lider`, `/perfil partner`. Cada guía
  dice qué perfiles la ven (línea `Perfiles:`), así un colaborador no ve las guías de líderes.
- `/guias` lista las guías, `/recargar` relee la carpeta (simula que P&C sube una guía nueva sin tocar código).
- Con **Ollama** prendido, una IA local redacta la respuesta usando solo la guía.
  Sin Ollama, responde con el texto de la guía tal cual ("modo sin IA"). La demo anda igual.

## Qué necesitás
- **Python 3.10 o más nuevo**: `python --version`
- **Node.js 18 o más nuevo** (para el Playground): `node --version`
- Opcional, para la IA: **Ollama** → https://ollama.com/download

## Paso a paso (≈ 20 minutos)

### 1. Instalar dependencias del bot
Abrí una terminal en esta carpeta:

**Windows**
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
**Mac / Linux**
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Levantar el bot
```
python app.py
```
Tiene que decir `Guías cargadas: 7 secciones` y `Running on http://localhost:3978`. Dejá esa terminal abierta.

### 3. Abrir el simulador de Teams (otra terminal)
```
npm install -g @microsoft/m365agentsplayground
agentsplayground -e http://localhost:3978/api/messages -c msteams
```
Se abre el navegador en http://localhost:56150 con una interfaz igual a Teams.
(En Windows también se puede instalar con `winget install agentsplayground`.)

Probá:
- `/help`
- `¿Cómo pido vacaciones?` → responde con la guía y la fuente
- `¿Cómo apruebo las vacaciones de mi equipo?` → como colaborador no tiene esa guía
- `/perfil lider` y repetí la pregunta → ahora sí
- `¿Cómo cargo horas extras?` → "No sé"

### 4. (Opcional) Prender la IA local
1. Instalá Ollama y bajá un modelo chico (≈ 2 GB):
   ```
   ollama pull llama3.2
   ```
2. Dejá Ollama abierto (en Windows/Mac queda corriendo en segundo plano).
3. Reiniciá el bot (`Ctrl+C` y `python app.py`). Ahora la respuesta la redacta la IA y abajo sigue la fuente.

Para usar otro modelo: `set OLLAMA_MODEL=qwen2.5:3b` (Windows) o `export OLLAMA_MODEL=qwen2.5:3b` (Mac/Linux) antes de `python app.py`.

### 5. Agregar una guía
Copiá uno de los `.md` de `guias/`, cambiá el título (`# ...`), los perfiles y las secciones (`## ...`).
En el chat escribí `/recargar`.

## Cómo está armado (para explicarlo el lunes)
```
Teams (Playground) ──► app.py  (Microsoft 365 Agents SDK: recibe el mensaje)
                         │
                         ├─► buscador.py  busca la sección de guía más parecida (filtrando por perfil)
                         │        └─ si no hay ninguna parecida ─► "No sé"
                         └─► ia.py  le pasa a la IA SOLO esa sección + la pregunta
                                  └─ responde y agrega "📄 Fuente: Guía › Sección"
```
Es el patrón **RAG** (buscar primero, después generar). La IA nunca responde de memoria:
si la guía no alcanza, el prompt le pide contestar `NO_SE`.

| Archivo | Qué hace |
|---|---|
| `app.py` | El bot: comandos, perfil de cada conversación, arma la respuesta |
| `start_server.py` | Servidor web en el puerto 3978 (`/api/messages`), basado en el ejemplo oficial |
| `buscador.py` | Lee las guías, las parte por secciones y busca por palabras clave |
| `ia.py` | Llama a Ollama con un prompt que obliga a usar solo la guía; si no hay IA, devuelve la guía |
| `guias/*.md` | Guías de ejemplo (ficticias) |

## Límites (y qué cambiaría en el proyecto real)
- La búsqueda es por palabras: si preguntás con sinónimos que no están en la guía, puede no encontrarla.
  En el reto se usarían **embeddings** (búsqueda por significado).
- El perfil lo elige el usuario con un comando; en Teams real saldría de quién es el usuario.
- La memoria del perfil se borra al reiniciar el bot.
- Para llevarlo a **Teams de verdad** hace falta registrar el bot en Azure (Azure Bot Service), poner
  `CLIENTID`/`CLIENTSECRET`/`TENANTID` como variables `CONNECTIONS__SERVICE_CONNECTION__SETTINGS__...`,
  exponerlo por HTTPS (p. ej. dev tunnel) y un tenant de Microsoft 365 que permita subir apps propias.
  Microsoft 365 Agents Toolkit (extensión de VS Code) automatiza esos pasos.

## Problemas comunes
- **`Authorization header not found`**: estás usando otra versión del código; este bot permite pedidos
  sin autenticación solo para probar local (`ANONYMOUS_ALLOWED`).
- **El Playground no responde**: fijate que el bot esté corriendo en la otra terminal y que el puerto sea 3978.
- **`(modo sin IA)`** en las respuestas: Ollama no está corriendo o no bajaste el modelo (`ollama list`).
- **`agentsplayground` no se reconoce**: cerrá y abrí la terminal después del `npm install -g`.
