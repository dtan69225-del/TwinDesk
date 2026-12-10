import asyncio, json, socket, os, sys, traceback
from datetime import datetime
from websockets.server import serve
from pynput import mouse

HOST, PORT = "0.0.0.0", 8765
clients = set()
loop = None

BASE_DIR = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
LOG_PATH = os.path.join(BASE_DIR, "TwinDesk-server.log")

def log(message):
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}"
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(line + "\\n")
    except Exception:
        pass
    print(line, flush=True)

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
        asyncio.run_coroutine_threadsafe(broadcast({"type": "move", "x": int(x), "y": int(y)}), loop)

def on_click(x, y, button, pressed):
    if x >= screen_width - 24:
        asyncio.run_coroutine_threadsafe(broadcast({"type": "click", "pressed": bool(pressed), "button": str(button)}), loop)

async def handler(ws):
    remote = getattr(ws, "remote_address", None)
    log(f"[WS] WebSocket ket noi thanh cong tu {remote}")
    clients.add(ws)
    try:
        await ws.send(json.dumps({"type": "hello", "message": "TwinDesk connected"}))
        await ws.wait_closed()
    except Exception as exc:
        log(f"[WS] Loi voi {remote}: {type(exc).__name__}: {exc}")
        raise
    finally:
        clients.discard(ws)
        log(f"[WS] Da ngat ket noi: {remote}")

async def main():
    global loop
    loop = asyncio.get_running_loop()
    log("TwinDesk Windows Server dang khoi dong")
    log(f"IP may tinh: {lan_ip()} | Port: {PORT}")
    log("Dang mo cong va cho dien thoai ket noi...")
    async with serve(handler, HOST, PORT, ping_interval=20):
        log("SERVER READY - WebSocket dang lang nghe tai 0.0.0.0:8765")
        await asyncio.Future()

if __name__ == "__main__":
    try:
        import tkinter as tk
        r = tk.Tk()
        screen_width = r.winfo_screenwidth()
        r.destroy()
        with mouse.Listener(on_move=on_move, on_click=on_click):
            asyncio.run(main())
    except KeyboardInterrupt:
        log("TwinDesk stopped by user.")
    except Exception:
        log("LOI KHOI DONG / SERVER:")
        log(traceback.format_exc())
        try:
            input("Nhan Enter de dong cua so...")
        except Exception:
            pass
