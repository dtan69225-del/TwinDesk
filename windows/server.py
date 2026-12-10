import asyncio, json, socket
from websockets.server import serve
from pynput import mouse

HOST, PORT = "0.0.0.0", 8765
clients = set()
loop = None

def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()

async def broadcast(payload):
    if not clients:
        return
    data = json.dumps(payload)
    await asyncio.gather(*(c.send(data) for c in list(clients)), return_exceptions=True)

def on_move(x, y):
    if x >= screen_width - 12:
        asyncio.run_coroutine_threadsafe(broadcast({"type":"move", "x":int(x), "y":int(y)}), loop)

def on_click(x, y, button, pressed):
    if x >= screen_width - 24:
        asyncio.run_coroutine_threadsafe(broadcast({"type":"click", "pressed":bool(pressed), "button":str(button)}), loop)

async def handler(ws):
    remote = getattr(ws, "remote_address", None)
    print(f"[WS] WebSocket ket noi thanh cong tu {remote}", flush=True)
    clients.add(ws)
    try:
        await ws.send(json.dumps({"type":"hello","message":"TwinDesk connected"}))
        await ws.wait_closed()
    except Exception as exc:
        print(f"[WS] Loi voi {remote}: {type(exc).__name__}: {exc}", flush=True)
        raise
    finally:
        clients.discard(ws)
        print(f"[WS] Da ngat ket noi: {remote}", flush=True)

async def main():
    global loop
    loop = asyncio.get_running_loop()
    print("TwinDesk Windows Server", flush=True)
    print(f"IP may tinh: {lan_ip()}  |  Port: {PORT}", flush=True)
    print("Dang cho dien thoai ket noi WebSocket...", flush=True)
    with mouse.Listener(on_move=on_move, on_click=on_click):
        async with serve(handler, HOST, PORT, ping_interval=20):
            await asyncio.Future()

if __name__ == "__main__":
    import tkinter as tk
    r = tk.Tk(); screen_width = r.winfo_screenwidth(); r.destroy()
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("TwinDesk stopped.", flush=True)
