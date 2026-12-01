"""Write redirect pages for retired gallery pages into the built site.

Usage: python tools/write_redirects.py _build/html
Each "old/path: url" line of redirects.yml becomes <site>/old/path/index.html,
which forwards to url (keeping any #section from the old link).
"""

import json
import sys
from pathlib import Path

STUB = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Page moved</title>
<link rel="canonical" href="{url}"><meta http-equiv="refresh" content="0; url={url}">
<script>location.replace({js} + location.hash)</script></head>
<body><p>This page moved to <a href="{url}">{url}</a>.</p></body></html>
"""

site = Path(sys.argv[1])
if not site.is_dir():
    sys.exit(f"{site} is not a built site directory")
redirects = Path(__file__).resolve().parent.parent / "redirects.yml"
for line in redirects.read_text().splitlines():
    if not line.strip() or line.lstrip().startswith("#"):
        continue
    old, url = (part.strip() for part in line.split(": ", 1))
    stub = site / old / "index.html"
    if stub.exists() and "<title>Page moved</title>" not in stub.read_text():
        sys.exit(f"{stub} is a live page; remove '{old}' from redirects.yml")
    stub.parent.mkdir(parents=True, exist_ok=True)
    stub.write_text(STUB.format(url=url, js=json.dumps(url)))
    print(f"{old}/ -> {url}")
