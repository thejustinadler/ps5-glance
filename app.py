"""Serve a read-only PS5 banner. This process never receives PSN credentials."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
import json
import os
import re
import time
import unicodedata

from PIL import Image, ImageDraw, ImageFont

SIZE = (192, 32)
STALE_AFTER = 90
ASSETS = Path(os.environ.get("BANNER_DIR", "/app/banners"))
STATE_FILE = Path(os.environ.get("PRESENCE_FILE", "/state/presence.json"))


def normalize(title):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", title).casefold()))


def load_banners(root):
    if not (root / "manifest.json").exists():
        return {}
    with (root / "manifest.json").open("rb") as f:
        data = json.load(f)
    result = {}
    for game in data["games"]:
        file = game["file"]
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*\.png", file):
            raise ValueError("Invalid banner filename")
        path = root / file
        if path.is_symlink():
            raise ValueError("Banner symlinks are not accepted")
        with Image.open(path, formats=["PNG"]) as img:
            if img.size != SIZE or img.is_animated:
                raise ValueError("Banners must be still 192×32 PNGs")
            output = BytesIO()
            img.convert("RGB").save(output, format="PNG")
        blob = output.getvalue()
        for title in [game["title"], *game.get("aliases", [])]:
            key = normalize(title)
            if not key or (key in result and result[key] != blob):
                raise ValueError("Blank or ambiguous game alias")
            result[key] = blob
    return result


def get_state(path, now=None):
    try:
        with path.open("rb") as f:
            state = json.loads(f.read(4096))
        age = (time.time() if now is None else now) - state["sampled_at"]
        if not -10 <= age <= STALE_AFTER:
            return "unavailable", ""
        status = state["state"]
        if status == "playing":
            title = state["title"]
            if isinstance(title, str) and title.strip() and len(title) <= 120:
                return status, title
        elif status in ("idle", "unavailable"):
            return status, ""
    except (ValueError, OSError, KeyError, TypeError):
        pass
    return "unavailable", ""


def generic(status, title=""):
    img = Image.new("RGB", SIZE)
    draw = ImageDraw.Draw(img)
    for y in range(SIZE[1]):
        draw.line((0, y, 191, y), fill=(9 + y//12, 18 + y//5, 38 + y//2))
    draw.rectangle((0, 0, 2, 31), fill="#62b5ff")
    draw.text((8, 2), "PLAYSTATION 5  •  NOW PLAYING", font=ImageFont.load_default(size=8), fill="#80c8f2")
    title = title if status == "playing" else ("Nothing playing" if status == "idle" else "Status unavailable")
    title = "".join(c for c in title if c.isprintable()).strip() or "Unknown title"
    font = ImageFont.load_default(size=14)
    if draw.textlength(title, font=font) > 176:
        while title and draw.textlength(title + "…", font=font) > 176:
            title = title[:-1]
        title = title.rstrip() + "…"
    draw.text((8, 12), title, font=font, fill="#f4f9ff")
    result = BytesIO()
    img.save(result, format="PNG")
    return result.getvalue()


def make_handler(banners, mode, demo_title="Example Game", state_file=STATE_FILE):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            return

        def serve(self, body):
            if self.path == "/healthz":
                data, kind = b"ok\n", "text/plain"
            elif self.path == "/now-playing.png":
                status, title = ("playing", demo_title) if mode == "demo" else get_state(state_file)
                data = banners.get(normalize(title)) if status == "playing" else None
                data = data or generic(status, title)
                kind = "image/png"
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            if body:
                self.wfile.write(data)

        def do_GET(self):
            self.serve(True)

        def do_HEAD(self):
            self.serve(False)

    return Handler


if __name__ == "__main__":
    mode = os.environ.get("MODE", "demo")
    if mode not in ("demo", "live"):
        raise SystemExit("MODE must be demo or live")
    banners = load_banners(ASSETS)
    if local := os.environ.get("CUSTOM_BANNER_DIR"):
        overrides = load_banners(Path(local))
        # An override for a known title also replaces its bundled aliases.
        replacement = {banners[k]: v for k, v in overrides.items() if k in banners}
        banners = {k: overrides.get(k, replacement.get(v, v)) for k, v in banners.items()}
        banners.update(overrides)
    with ThreadingHTTPServer(("0.0.0.0", 8080), make_handler(
        banners, mode, os.environ.get("DEMO_TITLE", "Example Game")[:120]
    )) as server:
        server.serve_forever()
