import asyncio
import websockets
import json
from datetime import datetime
import os
from aiohttp import web

connected_users = {}
chat_history = []

# -------------------------------
# Función para enviar historial
# -------------------------------
async def send_history(websocket):
    for msg in chat_history:
        await websocket.send(json.dumps(msg))

# -------------------------------
# WebSocket: comunicación del chat
# -------------------------------
async def handle_client(websocket):
    username = await websocket.recv()
    connected_users[websocket] = username
    print(f"✅ {username} conectado")

    await send_history(websocket)

    try:
        async for message in websocket:
            data = json.loads(message)
            data["time"] = datetime.now().strftime("%H:%M")
            chat_history.append(data)

            for user_ws, user_name in connected_users.items():
                if user_ws == websocket:
                    data_to_send = {
                        "sender": "Tú",
                        "message": data["message"],
                        "time": data["time"],
                    }
                else:
                    data_to_send = {
                        "sender": username,
                        "message": data["message"],
                        "time": data["time"],
                    }
                await user_ws.send(json.dumps(data_to_send))
    except websockets.exceptions.ConnectionClosed:
        print(f"❌ {username} desconectado")
    finally:
        del connected_users[websocket]

# -------------------------------
# Servidor HTTP con aiohttp
# -------------------------------
async def index(request):
    """Sirve la página principal del chat."""
    return web.FileResponse("index.html")

async def start_websocket(request):
    """Maneja las conexiones WebSocket."""
    ws = web.WebSocketResponse()
    await ws.prepare(request)

    username = None
    connected_users[ws] = "Anónimo"

    async for msg in ws:
        if msg.type == web.WSMsgType.TEXT:
            if username is None:
                username = msg.data
                connected_users[ws] = username
                print(f"✅ {username} conectado")
                # Enviar historial al nuevo usuario
                for m in chat_history:
                    await ws.send_json(m)
            else:
                data = json.loads(msg.data)
                data["time"] = datetime.now().strftime("%H:%M")
                chat_history.append(data)

                for user_ws, user_name in connected_users.items():
                    if user_ws == ws:
                        data_to_send = {
                            "sender": "Tú",
                            "message": data["message"],
                            "time": data["time"],
                        }
                    else:
                        data_to_send = {
                            "sender": username,
                            "message": data["message"],
                            "time": data["time"],
                        }
                    await user_ws.send_json(data_to_send)

    del connected_users[ws]
    print(f"❌ {username} desconectado")
    return ws

# -------------------------------
# Inicialización del servidor
# -------------------------------
app = web.Application()
app.router.add_get("/", index)
app.router.add_get("/ws", start_websocket)

# Render usa el puerto en la variable de entorno PORT
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    web.run_app(app, host="0.0.0.0", port=port)
