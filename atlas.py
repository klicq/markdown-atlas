"""Map inline links between local Markdown files."""

import argparse
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

LINK = re.compile(r'(?<!!)\[[^]]*]\(\s*(<[^>]+>|[^\s)]+)(?:\s+"[^"]*")?\s*\)')


def links(text):
    fence = None
    for n, line in enumerate(text.splitlines(), 1):
        marker = re.match(r"^\s*(\x60{3,}|~{3,})", line)
        if marker:
            token = marker[1]
            if not fence:
                fence = token
            elif token.startswith(fence):
                fence = None
            continue
        if fence:
            continue
        line = re.sub(r"\x60[^\x60]*\x60", "", line)
        for match in LINK.finditer(line):
            url = urlsplit(match[1].strip("<>"))
            if not url.scheme and not url.netloc and url.path.lower().endswith(".md"):
                yield n, unquote(url.path)


def scan(root):
    root = root.resolve()
    files = {p for p in root.rglob("*.md") if p.is_file() and p.resolve().is_relative_to(root)
             and not any(x.startswith(".") for x in p.relative_to(root).parts)}
    graph, broken = {}, []
    for path in sorted(files):
        source = path.relative_to(root).as_posix()
        outgoing = set()
        for line, link in links(path.read_text(encoding="utf-8-sig")):
            target = ((root if link.startswith("/") else path.parent) / link.lstrip("/")).resolve()
            if target not in files:
                broken.append(f"{source}:{line} -> {link}")
            elif target != path:
                outgoing.add(target.relative_to(root).as_posix())
        graph[source] = sorted(outgoing)
    incoming = {target for targets in graph.values() for target in targets}
    return {"links": graph, "orphans": sorted(set(graph) - incoming), "broken": broken}


def dot(graph):
    yield "digraph notes {"
    for source, targets in graph.items():
        yield f"  {json.dumps(source)};"
        for target in targets:
            yield f"  {json.dumps(source)} -> {json.dumps(target)};"
    yield "}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--dot", action="store_true")
    args = parser.parse_args()
    if not args.folder.is_dir():
        parser.error("Expected a directory")
    report = scan(args.folder)
    print("\n".join(dot(report["links"])) if args.dot else json.dumps(report, indent=2))
    raise SystemExit(int(bool(report["broken"])))
