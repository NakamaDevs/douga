"""Shared helpers for the tests of tools/."""
import json
import shutil
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
DEMO = ROOT / "styles" / "card-film" / "demo"


def copy_demo(tmp):
    """A copy of the card-film demo project, with no assets."""
    film = Path(tmp) / "film"
    film.mkdir()
    for name in ("index.html", "hyperframes.json", "meta.json"):
        shutil.copy(DEMO / name, film / name)
    return film


def tone(path, silence_before, sound, silence_after=0.4):
    """A WAV file: silence, then a tone that stands for speech, then silence."""
    graph = (f"anullsrc=r=48000:cl=mono:d={silence_before}[a];sine=f=220:r=48000:d={sound},volume=0.5[b];"
             f"anullsrc=r=48000:cl=mono:d={silence_after}[c];[a][b][c]concat=n=3:v=0:a=1")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", graph, str(path)], check=True)
    return path


class FakeElevenLabs:
    """A local server that stands for the ElevenLabs API. It records each request."""

    def __init__(self, status=200, body=b"ID3fake-mp3-bytes", headers=None, json_body=None):
        self.requests, outer = [], self
        self.status, self.body, self.headers, self.json_body = status, body, headers or {}, json_body

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                data = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                outer.requests.append(dict(path=self.path, key=self.headers.get("xi-api-key"), body=data,
                                           type=self.headers.get("Content-Type", "")))
                payload = json.dumps(outer.json_body).encode() if outer.json_body is not None else outer.body
                self.send_response(outer.status)
                for name, value in outer.headers.items():
                    self.send_header(name, value)
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()
