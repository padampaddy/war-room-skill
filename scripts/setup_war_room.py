"""Creates a war-room folder: the animated office dashboard, its tools, roster and inbox.

Usage:
  python setup_war_room.py <target-dir> --title "Acme marketing war room" \
      [--roster path/to/roster.json] [--port 8765] [--banner "Ads paused|red"] \
      [--launch-json <repo>/.claude/launch.json] [--force]

Creates <target-dir>/ with index.html, config.json, tools/, state/, inbox/, reports/, visuals/, deck/.
With --launch-json it adds (or updates) a "war-room" entry so the Claude desktop Browser pane can start it.
Re-running keeps existing state, reports and inbox unless --force is given.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
ASSETS = SKILL / "assets"


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("target")
    p.add_argument("--title", default="War room")
    p.add_argument("--roster", default=str(ASSETS / "roster.json"))
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--banner", action="append", default=[], help='"text|red" or "text"')
    p.add_argument("--launch-json")
    p.add_argument("--force", action="store_true")
    a = p.parse_args()

    root = Path(a.target).resolve()
    for sub in ["tools", "state", "inbox", "reports", "visuals", "deck/project/slides", "deck/assets"]:
        (root / sub).mkdir(parents=True, exist_ok=True)

    shutil.copy2(ASSETS / "office" / "index.html", root / "index.html")
    for tool in (ASSETS / "tools").iterdir():
        shutil.copy2(tool, root / "tools" / tool.name)
    shutil.copy2(ASSETS / "deck" / "preview.html", root / "deck" / "preview.html")

    roster = json.loads(Path(a.roster).read_text(encoding="utf-8"))
    banners = []
    for b in a.banner:
        text, _, tone = b.partition("|")
        banners.append({"text": text, "tone": tone or ""})
    config_path = root / "config.json"
    if a.force or not config_path.exists():
        write_json(config_path, {"title": a.title, "port": a.port, "banners": banners,
                                 "links": [{"text": "Report", "href": "report.html", "primary": True}]})
    write_json(root / "state" / "index.json", roster)

    status = root / "tools" / "status.py"
    for agent in roster:
        state = root / "state" / f"{agent['id']}.json"
        if a.force or not state.exists():
            state.unlink(missing_ok=True)
            subprocess.run([sys.executable, str(status), agent["id"], "--status", "queued",
                            "--current", "Waiting for a brief", "--progress", "0"], check=True, capture_output=True)
    items = root / "inbox" / "items.json"
    if a.force or not items.exists():
        write_json(items, [])
    (root / "inbox" / "answers.jsonl").touch()
    report = root / "report.html"
    if not report.exists():
        report.write_text("<!DOCTYPE html><meta charset='utf-8'><title>Report</title><p style='font-family:sans-serif;padding:40px'>No report yet. "
                          "Write reports/cmo.md, then run: python tools/md2html.py reports/cmo.md report.html</p>", encoding="utf-8")

    if a.launch_json:
        lj = Path(a.launch_json)
        lj.parent.mkdir(parents=True, exist_ok=True)
        data = json.loads(lj.read_text(encoding="utf-8")) if lj.exists() else {"version": "0.0.1", "configurations": []}
        entry = {"name": "war-room", "runtimeExecutable": "python",
                 "runtimeArgs": [str(root / "tools" / "warroom_server.py").replace("\\", "/"), str(a.port)], "port": a.port}
        data["configurations"] = [c for c in data.get("configurations", []) if c.get("name") != "war-room"] + [entry]
        write_json(lj, data)

    print(f"War room ready: {root}")
    print(f"Start it: Browser pane preview_start name 'war-room' (if --launch-json was given), or\n  python {root / 'tools' / 'warroom_server.py'} {a.port}")
    print(f"Then open http://localhost:{a.port}")


if __name__ == "__main__":
    main()
