"""Updates one department head's live status for the swarm dashboard.

Usage (run from anywhere):
  python <war-room>/tools/status.py <agent_id> [--status working|done|blocked]
      [--current "what I'm doing now"] [--progress 0-100] [--log "message"]
      [--finding "high|Title|evidence"] [--visual "path/to/image.png|caption"]
      [--peek-file <war-room>/reports/<agent_id>.md]

Writes <war-room>/state/<agent_id>.json atomically. Visuals are copied into
<war-room>/visuals/<agent_id>/ so the dashboard can show them.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import sys
from pathlib import Path

SWARM = Path(__file__).resolve().parents[1]
MARKETING = SWARM.parent
ALLOWED_VISUALS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".mp4"}
MAX_VISUAL_BYTES = 25 * 1024 * 1024


def now() -> str:
    return dt.datetime.now().strftime("%H:%M:%S")


def load(agent_id: str) -> dict:
    path = SWARM / "state" / f"{agent_id}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"id": agent_id, "status": "queued", "progress": 0, "log": [], "findings": [], "visuals": []}


def save(state: dict) -> None:
    path = SWARM / "state" / f"{state['id']}.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def add_visual(state: dict, spec: str) -> None:
    raw, _, caption = spec.partition("|")
    source = Path(raw.strip())
    if not source.is_absolute():
        source = (Path.cwd() / source).resolve()
    if ".env" in source.name or "automation" in source.parts and source.suffix not in ALLOWED_VISUALS:
        sys.exit("refused: not a visual file")
    if source.suffix.lower() not in ALLOWED_VISUALS or not source.exists():
        sys.exit(f"refused: {source} is missing or not an image/mp4")
    if source.stat().st_size > MAX_VISUAL_BYTES:
        sys.exit("refused: file larger than 25 MB")
    target_dir = SWARM / "visuals" / state["id"]
    target_dir.mkdir(parents=True, exist_ok=True)
    target = source if target_dir in source.parents else target_dir / source.name
    if target != source:
        shutil.copy2(source, target)
    rel = target.relative_to(SWARM).as_posix()
    state["visuals"] = [v for v in state["visuals"] if v["src"] != rel] + [{"src": rel, "caption": caption.strip()}]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("agent_id")
    parser.add_argument("--status", choices=["queued", "working", "done", "blocked"])
    parser.add_argument("--current")
    parser.add_argument("--progress", type=int)
    parser.add_argument("--log", action="append", default=[])
    parser.add_argument("--finding", action="append", default=[])
    parser.add_argument("--visual", action="append", default=[])
    parser.add_argument("--peek-file")
    args = parser.parse_args()

    state = load(args.agent_id)
    if args.status:
        state["status"] = args.status
    if args.current:
        state["current"] = args.current
        state["log"].append({"t": now(), "msg": args.current})
    if args.progress is not None:
        state["progress"] = max(0, min(100, args.progress))
    for message in args.log:
        state["log"].append({"t": now(), "msg": message})
    for spec in args.finding:
        severity, _, rest = spec.partition("|")
        title, _, evidence = rest.partition("|")
        state["findings"].append({"severity": severity.strip().lower(), "title": title.strip(), "evidence": evidence.strip()})
    for spec in args.visual:
        add_visual(state, spec)
    if args.peek_file:
        peek = Path(args.peek_file).resolve()
        if SWARM not in peek.parents:
            sys.exit("refused: peek file must be inside the war-room folder")
        state["peek"] = peek.read_text(encoding="utf-8")[:30000]
    state["log"] = state["log"][-60:]
    state["updated"] = now()
    save(state)
    print(f"ok {args.agent_id} {state.get('status')} {state.get('progress')}%")


if __name__ == "__main__":
    main()
