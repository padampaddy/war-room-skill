"""Local war-room server: serves the war-room folder  and records the owner's answers to inbox items.

Binds to 127.0.0.1 only. GET serves static files from the swarm folder (never outside it).
POST /api/answer with JSON {"id": "<item id>", "answer": "<choice>", "note": "<optional text>"}
marks the item answered in inbox/items.json and appends to inbox/answers.jsonl.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SWARM = Path(__file__).resolve().parents[1]
INBOX = SWARM / "inbox"
ITEMS = INBOX / "items.json"
ANSWERS = INBOX / "answers.jsonl"
MAX_BODY = 8_000
LOCK = threading.Lock()
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765


def load_items() -> list[dict]:
    return json.loads(ITEMS.read_text(encoding="utf-8")) if ITEMS.exists() else []


def save_items(items: list[dict]) -> None:
    tmp = ITEMS.with_suffix(".tmp")
    tmp.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, ITEMS)


class WarRoomHandler(SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt: str, *args) -> None:  # keep the console quiet except for answers
        if args and ("POST" in str(args[0]) or str(args[0]).startswith(("4", "5"))):
            super().log_message(fmt, *args)

    def do_POST(self) -> None:
        if self.path != "/api/answer":
            self.send_error(404)
            return
        if self.headers.get("Origin") not in (None, f"http://localhost:{PORT}", f"http://127.0.0.1:{PORT}"):
            self.send_error(403, "wrong origin")
            return
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > MAX_BODY:
            self.send_error(413)
            return
        try:
            payload = json.loads(self.rfile.read(length))
            item_id = str(payload["id"])[:80]
            answer = str(payload.get("answer", ""))[:200]
            note = str(payload.get("note", ""))[:4000]
        except (ValueError, KeyError, TypeError):
            self.send_error(400, "bad json")
            return
        now = dt.datetime.now().isoformat(timespec="seconds")
        with LOCK:
            items = load_items()
            match = next((it for it in items if it.get("id") == item_id), None)
            if not match:
                self.send_error(404, "unknown item")
                return
            match.update({"status": "answered", "answer": answer, "note": note, "answeredAt": now})
            save_items(items)
            with ANSWERS.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({"at": now, "id": item_id, "title": match.get("title"), "answer": answer, "note": note}, ensure_ascii=False) + "\n")
        body = b'{"ok":true}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    INBOX.mkdir(exist_ok=True)
    handler = partial(WarRoomHandler, directory=str(SWARM))
    server = ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    print(f"war room on http://localhost:{PORT}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
