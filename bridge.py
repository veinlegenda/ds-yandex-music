import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock

from pypresence import Presence
from pypresence.types import ActivityType


# ВСТАВЬ СЮДА СВОЙ Application ID ИЗ DISCORD DEVELOPER PORTAL
CLIENT_ID = "1585901684893159476"

HOST = "127.0.0.1"
PORT = 8765

rpc = Presence(CLIENT_ID)
rpc_lock = Lock()
last_signature = None


def connect_discord():
    while True:
        try:
            rpc.connect()
            print("Discord подключён!")
            return
        except Exception as error:
            print("Не удалось подключиться к Discord:", error)
            print("Проверь, что приложение Discord запущено. Повтор через 5 секунд...")
            time.sleep(5)


class Handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", self.headers.get("Origin", "*"))
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        global last_signature

        if self.path != "/update":
            self.send_error(404)
            return

        origin = self.headers.get("Origin", "")
        if not (origin.startswith("chrome-extension://") or origin.startswith("moz-extension://")):
            self.send_error(403)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            self.send_error(400, "Invalid JSON")
            return

        title = str(data.get("title") or "").strip()
        artist = str(data.get("artist") or "Яндекс Музыка").strip()
        playing = bool(data.get("playing"))
        paused = bool(data.get("paused"))
        artwork = str(data.get("artwork") or "").strip()
        current_time = max(0, float(data.get("currentTime") or 0))
        duration = max(0, float(data.get("duration") or 0))

        try:
            with rpc_lock:
                if (not playing and not paused) or not title:
                    if last_signature is not None:
                        rpc.clear()
                        last_signature = None
                        print("Воспроизведение остановлено.")
                else:
                    state = "paused" if paused and not playing else "playing"
                    signature = (title, artist, artwork, state)
                    if signature != last_signature:
                        activity = {
                            "activity_type": ActivityType.LISTENING,
                            "details": title[:128],
                            "state": artist[:128],
                            "large_text": "Яндекс Музыка",
                        }

                        # Для large_image можно передать публичный HTTPS URL обложки.
                        if artwork.startswith("https://"):
                            activity["large_image"] = artwork

                        if playing and duration > 0:
                            start = int(time.time() - current_time)
                            activity["start"] = start
                            activity["end"] = start + int(duration)

                        rpc.update(**activity)
                        last_signature = signature
                        print(f"{'На паузе: ' if state == 'paused' else 'Сейчас играет: '}{artist} — {title}")

            self.send_response(200)
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(b'{"ok":true}')
        except Exception as error:
            print("Ошибка Discord RPC:", error)
            self.send_error(500, str(error))

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    if CLIENT_ID == "ВСТАВЬ_СЮДА_APPLICATION_ID":
        raise SystemExit("Сначала вставь Application ID в CLIENT_ID в файле bridge.py")

    connect_discord()
    print(f"Ожидаю данные от расширения на http://{HOST}:{PORT}")
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\\nЗавершение работы...")
    finally:
        server.server_close()
        try:
            rpc.clear()
        except Exception:
            pass
