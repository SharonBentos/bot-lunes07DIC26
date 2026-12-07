# app.py — el bot. Recibe mensajes de Teams, busca en las guias y responde.
from microsoft_agents.hosting.core import AgentApplication, TurnState, TurnContext, MemoryStorage
from microsoft_agents.hosting.aiohttp import CloudAdapter
from microsoft_agents.authentication.msal import MsalConnectionManager
from microsoft_agents.activity import load_configuration_from_env
from os import environ
from microsoft_agents.hosting.core.app.oauth.authorization import Authorization
from microsoft_agents.activity import Activity, ActivityTypes
from start_server import start_server
from buscador import cargar_guias, buscar
from ia import responder

PERFILES = ("colaborador", "lider", "partner")
SECCIONES = cargar_guias("guias")
perfil_por_conversacion: dict[str, str] = {}   # memoria simple (se borra al reiniciar)

# Sin CLIENTID = modo anonimo, solo para probar en tu maquina con Agents Playground.
# Para publicarlo en Teams de verdad se completan estas variables con los datos de
# una app registrada en Azure (CLIENTID, CLIENTSECRET, TENANTID).
CONFIG = load_configuration_from_env({
    "CONNECTIONS__SERVICE_CONNECTION__SETTINGS__CLIENTID": "",
    "CONNECTIONS__SERVICE_CONNECTION__SETTINGS__ANONYMOUS_ALLOWED": "true",
    **environ,
})
STORAGE = MemoryStorage()
CONNECTIONS = MsalConnectionManager(**CONFIG)
ADAPTER = CloudAdapter(connection_manager=CONNECTIONS)
AGENT_APP = AgentApplication[TurnState](
    storage=STORAGE, adapter=ADAPTER,
    authorization=Authorization(STORAGE, CONNECTIONS, **CONFIG), **CONFIG)

# Teams junta los saltos de linea simples, por eso usamos \n\n entre renglones.
AYUDA = ("¡Hola! 👋 Soy un bot de prueba que responde dudas de Workday usando las guías de P&C.\n\n"
         "• Escribí tu pregunta, por ejemplo: *¿Cómo pido vacaciones?*\n\n"
         "• Cambiá tu perfil con **/perfil colaborador**, **/perfil lider** o **/perfil partner**\n\n"
         "• **/guias** muestra qué guías tengo cargadas\n\n"
         "• **/recargar** vuelve a leer la carpeta de guías")


async def ayuda(context: TurnContext, _state: TurnState):
    await context.send_activity(AYUDA)

AGENT_APP.conversation_update("membersAdded")(ayuda)
AGENT_APP.message("/help")(ayuda)
AGENT_APP.message("/ayuda")(ayuda)


@AGENT_APP.activity("message")
async def on_message(context: TurnContext, _state: TurnState):
    global SECCIONES
    texto = (context.activity.text or "").strip()
    conv = context.activity.conversation.id
    perfil = perfil_por_conversacion.get(conv, "colaborador")

    if texto.lower().startswith("/perfil"):
        nuevo = texto[7:].strip().lower().replace("í", "i")
        if nuevo in PERFILES:
            perfil_por_conversacion[conv] = nuevo
            await context.send_activity(f"Listo, ahora respondo como para un perfil **{nuevo}**.")
        else:
            await context.send_activity(f"Tu perfil es **{perfil}**. Opciones: {', '.join(PERFILES)}.")
        return

    if texto.lower() == "/recargar":
        SECCIONES = cargar_guias("guias")
        await context.send_activity(f"Recargué las guías: {len(SECCIONES)} secciones.")
        return

    if texto.lower() == "/guias":
        guias = sorted({(s.guia, ", ".join(sorted(s.perfiles))) for s in SECCIONES})
        await context.send_activity("Guías cargadas:\n\n" + "\n\n".join(f"• {g} ({p})" for g, p in guias))
        return

    await context.send_activity(Activity(type=ActivityTypes.typing))  # "escribiendo..."
    encontradas = buscar(texto, SECCIONES, perfil)
    print(f"[bot] perfil={perfil} pregunta={texto!r} -> {[s.titulo for s in encontradas]}")
    await context.send_activity(await responder(texto, encontradas, perfil))


if __name__ == "__main__":
    print(f"Guías cargadas: {len(SECCIONES)} secciones")
    start_server(AGENT_APP, CONFIG)
