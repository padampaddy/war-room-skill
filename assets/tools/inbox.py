"""Adds or lists items in the war-room "Needs you" inbox (<war-room>/inbox/items.json).

  python <war-room>/tools/inbox.py add --id usd-price --kind question --title "…" --body "…" \
      --option "USD 8" --option "USD 5" [--link "label|https://…"] [--recommended "USD 8"]
  python <war-room>/tools/inbox.py list
  python <war-room>/tools/inbox.py close --id usd-price
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path

ITEMS = Path(__file__).resolve().parents[1] / "inbox" / "items.json"


def load() -> list[dict]:
    return json.loads(ITEMS.read_text(encoding="utf-8")) if ITEMS.exists() else []


def save(items: list[dict]) -> None:
    ITEMS.parent.mkdir(exist_ok=True)
    tmp = ITEMS.with_suffix(".tmp")
    tmp.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, ITEMS)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("cmd", choices=["add", "list", "close"])
    parser.add_argument("--id")
    parser.add_argument("--kind", choices=["question", "review", "fyi"], default="question")
    parser.add_argument("--title")
    parser.add_argument("--body", default="")
    parser.add_argument("--option", action="append", default=[])
    parser.add_argument("--recommended")
    parser.add_argument("--link", action="append", default=[])
    args = parser.parse_args()
    items = load()
    if args.cmd == "list":
        for it in items:
            print(f"{it['status']:9s} {it['id']:22s} {it.get('answer') or ''} | {it.get('note') or ''}")
        return
    if args.cmd == "close":
        for it in items:
            if it["id"] == args.id:
                it["status"] = "closed"
        save(items)
        print("closed", args.id)
        return
    links = [dict(zip(("label", "url"), l.split("|", 1))) for l in args.link]
    item = {"id": args.id, "kind": args.kind, "title": args.title, "body": args.body, "options": args.option,
            "recommended": args.recommended, "links": links, "status": "open",
            "created": dt.datetime.now().isoformat(timespec="seconds")}
    items = [it for it in items if it["id"] != args.id] + [item]
    save(items)
    print("added", args.id)


if __name__ == "__main__":
    main()
