# Bot de dudas de Workday (prototipo)

Prototipo de chatbot para el **Reto XMas 2026 con Megalabs**. Responde en español
dudas sobre cómo usar Workday, según el perfil de quien pregunta (**colaborador**,
**líder** o **partner**). Busca la respuesta en las guías de P&C, **cita de qué guía
la sacó** y, si no la encuentra, **dice "no sé"** en lugar de inventar.

> ⚠️ Las guías de la carpeta `guias/` son **ficticias**, hechas solo para probar.
> No son material de Megalabs.

El bot **no se conecta a Workday**: solo lee las guías. Por ahora corre en tu
computadora y se prueba con **Microsoft 365 Agents Playground**, un simulador de
Teams que no necesita cuenta de Microsoft 365.

---

## Cómo funciona

```
Agents Playground (simula Teams)
        │  escribís una pregunta
        ▼
app.py  ← el bot, escuchando en http://localhost:3978/api/messages
        │
        ├─► buscador.py  busca en las guías la parte más parecida a la pregunta,
        │                mirando solo las guías que tu perfil puede ver
        │        └─ si no encuentra nada parecido ─► "No sé, consultá con P&C"
        │
        └─► ia.py  le pasa a la IA (Ollama, modelo llama3.2) SOLO ese pedazo
                   de guía + la pregunta, y le pide no inventar nada
                         │
                         ▼
             Respuesta + "📄 Fuente: Guía › Sección"
```

En palabras simples: **primero busca en las guías y después redacta la respuesta
solo con lo que encontró**. La IA nunca contesta "de memoria"; si la guía no
alcanza, contesta "no sé".

Si Ollama no está prendido, el bot igual funciona: responde con el texto de la
guía tal cual y lo marca como `(modo sin IA)`.

### Qué hay en cada archivo

| Archivo | Para qué sirve |
|---|---|
| `app.py` | El bot: recibe los mensajes, maneja los comandos y el perfil, y arma la respuesta |
| `start_server.py` | Levanta el servidor web en el puerto 3978 |
| `buscador.py` | Lee las guías, las parte en secciones y busca por palabras |
| `ia.py` | Le pide la respuesta a la IA local (Ollama); si no hay IA, devuelve la guía |
| `guias/*.md` | Las guías de ejemplo |
| `requirements.txt` | Las librerías de Python que necesita |

---

## Qué necesitás

- **Python 3.10 o más nuevo** — para chequear: `python --version`
- **Node.js 18 o más nuevo** (para el simulador) — para chequear: `node --version`
- **Ollama** (opcional, para la IA) — https://ollama.com/download

---

## Instalación

Abrí una terminal en la carpeta del proyecto.

**Windows (usá cmd, no PowerShell)**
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

Instalá el simulador de Teams (una sola vez):
```
npm install -g @microsoft/m365agentsplayground
```
En Windows también se puede con `winget install agentsplayground`.

Para la IA (opcional), con Ollama instalado bajá el modelo (≈ 2 GB):
```
ollama pull llama3.2
```

---

## Cómo levantarlo

Vas a necesitar **dos terminales**.

**Terminal 1: el bot**
```
python app.py
```
Tiene que aparecer `Guías cargadas: 7 secciones` y `Running on http://localhost:3978`.
Dejala abierta.

**Terminal 2: el simulador**
```
agentsplayground -e http://localhost:3978/api/messages -c msteams
```
Se abre el navegador con una pantalla igual a un chat de Teams.

> 💡 **Windows:** usá **cmd**. Si usás **PowerShell**, escribí
> `agentsplayground.cmd` en lugar de `agentsplayground` (PowerShell puede
> bloquear el comando normal).

Si querés la IA, dejá Ollama abierto (en Windows y Mac queda corriendo en
segundo plano). Para usar otro modelo, antes de `python app.py`:
`set OLLAMA_MODEL=qwen2.5:3b` (Windows) o `export OLLAMA_MODEL=qwen2.5:3b` (Mac/Linux).

### Para probar

1. `/help`
2. `¿Cómo pido vacaciones?` → responde con la guía y la fuente
3. `¿Cómo apruebo las vacaciones de mi equipo?` → como colaborador no tiene esa guía
4. `/perfil lider` y repetí la pregunta → ahora sí responde
5. `¿Cómo cargo horas extras?` → "No sé"

---

## Comandos

| Comando | Qué hace |
|---|---|
| `/help` o `/ayuda` | Muestra la ayuda |
| `/perfil` | Te dice qué perfil tenés (al empezar sos **colaborador**) |
| `/perfil colaborador` · `/perfil lider` · `/perfil partner` | Cambia tu perfil |
| `/guias` | Lista las guías cargadas y qué perfiles ve cada una |
| `/recargar` | Vuelve a leer la carpeta `guias/` (para sumar una guía sin reiniciar) |

Cualquier otro mensaje se toma como una pregunta.

---

## Cómo agregar una guía

1. Creá un archivo **`.md`** nuevo en la carpeta `guias/` (podés copiar uno de los que hay).
2. Respetá este formato:

```markdown
# Nombre de la guía

Perfiles: colaborador, lider, partner

## Título de la primera sección
Texto con los pasos...

## Título de otra sección
Más texto...
```

- La línea `# ...` es el nombre de la guía (es lo que aparece en la fuente).
- La línea `Perfiles:` dice quién puede ver la guía. Si no la ponés, la ven todos.
  Escribí los perfiles sin tilde: `colaborador`, `lider`, `partner`.
- Cada `## ...` es una sección. El bot responde con secciones, así que conviene
  que cada una cubra una sola tarea y tenga un título claro.

3. En el chat escribí `/recargar`.

> Por ahora **solo lee archivos `.md`**. PDF y Word todavía no.

---

## Limitaciones conocidas

- **Busca por palabras, no por significado.** Si preguntás con palabras que no
  están en la guía (sinónimos), puede no encontrarla. Y si dos guías usan
  palabras parecidas, a veces elige la que no era.
- **`/guias` muestra todas las guías**, aunque tu perfil no pueda ver algunas
  (la búsqueda sí respeta el perfil).
- **La IA es chica** (llama3.2, corre en tu compu): a veces redacta raro o tarda.
- **El perfil lo elige el usuario** con un comando; en Teams real saldría de
  quién es la persona. Además se olvida al reiniciar el bot.
- **No está en Teams de verdad**: solo en el simulador.

---

## Próximos pasos

- **Búsqueda por significado** (embeddings), para entender preguntas escritas
  de otra forma.
- **Usar la IA como control**: que revise que la respuesta realmente sale de la
  guía antes de mostrarla.
- **Llevarlo a Teams real**: registrar el bot en Azure (Azure Bot Service),
  publicarlo por HTTPS y que el perfil salga del usuario de Teams.
- **Azure OpenAI** en lugar de la IA local, para respuestas mejores y más rápidas.
- **Leer guías en PDF y Word**, que es como P&C las tiene hoy.

---

## Problemas comunes

- **El simulador no responde:** fijate que `python app.py` siga corriendo en la otra terminal y que el puerto sea 3978.
- **`agentsplayground` no se reconoce:** cerrá y abrí la terminal después del `npm install -g`. En PowerShell usá `agentsplayground.cmd`.
- **Aparece `(modo sin IA)`:** Ollama no está abierto o no bajaste el modelo (chequealo con `ollama list`).
- **`Authorization header not found`:** estás usando otra versión del código. Este bot acepta mensajes sin login solo para probar en tu compu.
