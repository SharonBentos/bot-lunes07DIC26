# ia.py — arma la respuesta. Usa una IA local (Ollama) si esta prendida;
# si no, responde con el texto de la guia tal cual (asi la demo siempre anda).
import os
import aiohttp
from buscador import Seccion

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")

NO_SE = ("No sé la respuesta: no la encontré en las guías cargadas. "
         "Te recomiendo consultar con el equipo de P&C.")

INSTRUCCIONES = """Sos un asistente que ayuda a usar Workday. Respondé en español rioplatense,
en no más de 6 líneas, usando SOLO la información del CONTEXTO.
Si el contexto no alcanza para responder, contestá exactamente: NO_SE
No inventes pasos, menús ni datos que no estén en el contexto."""


def citar(secciones: list[Seccion]) -> str:
    return "\n\n📄 Fuente: " + "; ".join(f"{s.guia} › {s.titulo}" for s in secciones)


async def responder(pregunta: str, secciones: list[Seccion], perfil: str) -> str:
    if not secciones:
        return NO_SE

    contexto = "\n\n".join(f"[{s.guia} › {s.titulo}]\n{s.texto}" for s in secciones)
    mensajes = [
        {"role": "system", "content": INSTRUCCIONES},
        {"role": "user", "content": f"PERFIL DEL USUARIO: {perfil}\n\nCONTEXTO:\n{contexto}\n\nPREGUNTA: {pregunta}"},
    ]
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=120)) as http:
            async with http.post(f"{OLLAMA_URL}/api/chat",
                                 json={"model": OLLAMA_MODEL, "messages": mensajes, "stream": False}) as r:
                r.raise_for_status()
                texto = (await r.json())["message"]["content"].strip()
        if "NO_SE" in texto:
            return NO_SE
        return texto + citar(secciones)
    except Exception as e:
        # Sin IA: devolvemos la seccion de la guia tal cual.
        print(f"[ia] Ollama no disponible ({e.__class__.__name__}); respondo sin IA.")
        s = secciones[0]
        return "(modo sin IA) Esto dice la guía:\n\n" + s.texto.replace("\n", "\n\n") + citar(secciones[:1])
