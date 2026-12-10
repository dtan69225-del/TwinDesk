import asyncio
import json
import os
import socket
import threading
import sys
import traceback
from datetime import datetime

from websockets.server import serve
from websockets.client import connect
from pynput import mouse

HOST, PORT = "0.0.0.0", 8765
clients = set()
loop = None
screen_width = 1920

BASE_DIR = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
LOG_PATH = os.path.join(BASE_DIR, "TwinDesk-server.log")


def log(message):
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}"
    written = False
    for path in (
        LOG_PATH,
        os.path.join(os.environ.get("LOCALAPPDATA", BASE_DIR), "TwinDesk", "TwinDesk-server.log"),
        os.path.join(os.getcwd(), "TwinDesk-server.log"),
    ):
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "a", encoding="utf-8") as f:
                f.write(line + "\n")
            written = True
            break
        except Exception:
            continue
    print(line, flush=True)
    if not written:
        print("Khong the ghi file log vao cac thu muc thu.", flush=True)


def discovery_responder():
    try:
        udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        udp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        udp.bind(("0.0.0.0", 37020))
        log("UDP discovery dang lang nghe tai cong 37020.")
        while True:
            data, addr = udp.recvfrom(512)
            if data.strip() == b"TWIN_DESK_DISCOVER_V1":
                udp.sendto(f"TWIN_DESK_HERE_V1|{PORT}".encode("utf-8"), addr)
                log(f"Da tra loi tim kiem TwinDesk cho {addr[0]}.")
    except Exception:
        log("LOI UDP discovery:")
        log(traceback.format_exc())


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
    results = await asyncio.gather(*(c.send(data) for c in list(clients)), return_exceptions=True)
    for client, result in zip(list(clients), results):
        if isinstance(result, Exception):
            clients.discard(client)


def on_move(x, y):
    if loop is not None and x >= screen_width - 12:
        asyncio.run_coroutine_threadsafe(
            broadcast({"type": "move", "x": int(x), "y": int(y)}), loop
        )


def on_click(x, y, button, pressed):
    if loop is not None and x >= screen_width - 24:
        asyncio.run_coroutine_threadsafe(
            broadcast({"type": "click", "pressed": bool(pressed), "button": str(button)}), loop
        )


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


async def self_test():
    async with serve(handler, "127.0.0.1", 0, ping_interval=None) as server:
        port = server.sockets[0].getsockname()[1]
        async with connect(f"ws://127.0.0.1:{port}", open_timeout=5) as ws:
            reply = json.loads(await ws.recv())
            if reply.get("type") != "hello":
                raise RuntimeError(f"Phan hoi WebSocket khong dung: {reply}")
            print("SELF-TEST PASSED: WebSocket handshake va hello message OK.", flush=True)


async def main():
    global loop
    loop = asyncio.get_running_loop()
    log("TwinDesk Windows Server dang khoi dong")
    log(f"IP may tinh: {lan_ip()} | Port: {PORT}")
    log("Dang mo cong va cho dien thoai ket noi...")
    threading.Thread(target=discovery_responder, daemon=True).start()

    async with serve(handler, HOST, PORT, ping_interval=20, ping_timeout=20):
        log("SERVER READY - WebSocket dang lang nghe tai 0.0.0.0:8765")
        try:
            listener = mouse.Listener(on_move=on_move, on_click=on_click)
            listener.start()
            log("Mouse listener da khoi dong.")
        except Exception:
            log("CANH BAO: Khong khoi dong duoc mouse listener; ket noi WebSocket van hoat dong.")
            log(traceback.format_exc())
        await asyncio.Future()


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        try:
            asyncio.run(self_test())
        except Exception:
            traceback.print_exc()
            sys.exit(1)
        sys.exit(0)

    try:
        try:
            import tkinter as tk
            root = tk.Tk()
            screen_width = root.winfo_screenwidth()
            root.destroy()
        except Exception:
            screen_width = 1920
            log("Khong doc duoc kich thuoc man hinh; dung gia tri mac dinh 1920.")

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
