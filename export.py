#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Refresh #fallback-data in index.html from data.json. Inject ntfy URL from the private topic file if present."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent
DATA = DIR / "data.json"
INDEX = DIR / "index.html"
TOPIC_FILE = Path("/home/box/sucai-private/ntfy-topic.txt")


def update_fallback(data: dict) -> None:
    html = INDEX.read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    start = '<script type="application/json" id="fallback-data">'
    end = "</script>"
    i = html.find(start)
    if i < 0:
        raise SystemExit("index.html is missing #fallback-data")
    j = html.find(end, i + len(start))
    if j < 0:
        raise SystemExit("index.html is missing #fallback-data close tag")
    html = html[: i + len(start)] + payload + html[j:]
    if TOPIC_FILE.is_file():
        topic = TOPIC_FILE.read_text(encoding="utf-8").strip()
        if topic:
            html = re.sub(
                r'var ANSWER_URL = "https://ntfy\.sh/[^"]*";',
                'var ANSWER_URL = "https://ntfy.sh/' + topic + '";',
                html,
                count=1,
            )
    INDEX.write_text(html, encoding="utf-8")


def main() -> int:
    if not DATA.exists() or not INDEX.exists():
        print("skip export: missing data.json or index.html", file=sys.stderr)
        return 0
    data = json.loads(DATA.read_text(encoding="utf-8"))
    update_fallback(data)
    n = len(data.get("items") or [])
    print(f"fallback refreshed items={n} updated_at={data.get('updated_at', '')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
