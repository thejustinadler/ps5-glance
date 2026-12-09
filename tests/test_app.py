from http.server import ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import json
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from PIL import Image

from app import SIZE, get_state, load_banners, make_handler


class TestDisplay(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def test_alias_and_dimensions(self):
        path = self.dir / "sample.png"
        Image.new("RGB", SIZE, "orange").save(path)
        (self.dir / "manifest.json").write_text(json.dumps({"games": [
            {"title": "Sample Game", "aliases": ["Sample: Deluxe"], "file": "sample.png"}
        ]}))
        catalog = load_banners(self.dir)
        self.assertEqual(catalog["sample game"], catalog["sample deluxe"])
        self.assertEqual(Image.open(BytesIO(catalog["sample game"])).size, SIZE)
        path.unlink()
        Image.new("RGB", (1, 1), "orange").save(path)
        with self.assertRaises(ValueError):
            load_banners(self.dir)

    def test_fresh_and_stale(self):
        state = self.dir / "state.json"
        state.write_text(json.dumps({"state": "playing", "sampled_at": 100, "title": "Sample"}))
        self.assertEqual(get_state(state, 180), ("playing", "Sample"))
        self.assertEqual(get_state(state, 191), ("unavailable", ""))
        self.assertEqual(get_state(state, 80), ("unavailable", ""))
        state.write_text(json.dumps({"state": "idle", "sampled_at": 200}))
        self.assertEqual(get_state(state, 201), ("idle", ""))
        state.write_text("not json")
        self.assertEqual(get_state(state), ("unavailable", ""))

    def test_demo_http(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler({}, "demo"))
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        self.addCleanup(worker.join, 2)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        base = f"http://127.0.0.1:{server.server_port}"
        with urlopen(base + "/now-playing.png", timeout=3) as res:
            self.assertEqual(res.headers["Content-Type"], "image/png")
            self.assertEqual(res.headers["Cache-Control"], "no-store")
            self.assertEqual(Image.open(BytesIO(res.read())).size, SIZE)
        with urlopen(Request(base + "/now-playing.png", method="HEAD"), timeout=3) as res:
            self.assertEqual(res.read(), b"")
        with self.assertRaises(HTTPError) as exc:
            urlopen(base + "/run/secrets/psn_npsso", timeout=3)
        self.assertEqual(exc.exception.code, 404)
