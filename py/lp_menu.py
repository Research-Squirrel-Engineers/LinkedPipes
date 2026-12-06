"""The main menu of the site: one source, put into every page by py/build_pipes.py.

Generated pages call menu(prefix, current). The hand-kept pages (docs/index.html, viewer.html, playground.html) carry the markers
<!--menu--> ... <!--/menu--> and are filled by inject(). Keys: start, pipes, viewer, playground, tools, ontology."""
from __future__ import annotations

import re
from pathlib import Path

ITEMS = [("start", "Start", "index.html"), ("pipes", "Pipes", "pipe/index.html"), ("viewer", "Viewer", "viewer.html"),
         ("playground", "Playground", "playground.html"), ("tools", "Tool registry", "tools/index.html"), ("ontology", "Ontology", "ontology.html")]
GITHUB = "https://github.com/Research-Squirrel-Engineers/LinkedPipes"


def menu(prefix: str, current: str) -> str:
    links = "".join(f'<a href="{prefix}{href}"' + (' class="on" aria-current="page"' if key == current else "") + f">{label}</a>" for key, label, href in ITEMS)
    return f'<nav class="menu" aria-label="Main menu">{links}<a class="ext" href="{GITHUB}">GitHub</a></nav>'


def inject(path: Path, prefix: str, current: str) -> None:
    text = path.read_text(encoding="utf8")
    new = re.sub(r"<!--menu-->.*?<!--/menu-->", lambda m: "<!--menu-->" + menu(prefix, current) + "<!--/menu-->", text, flags=re.S)
    if new != text:
        path.write_text(new, encoding="utf8")
