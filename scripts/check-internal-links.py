#!/usr/bin/env python3
"""check-internal-links.py — verificador de links internos (repo-relative).

Checa todas as ocorrencias de `href`/`src` em *.html do repo que aponte para
arquivos ou diretorios do proprio repo:
  * links relativos (`../trilha2/index.html`, `modulo-1-2.html`, `capa/...`)
  * links site-absolute (`/capa/favicon.ico`) — em Pages subpath, '/' == raiz do repo

Ignora links externos (http/https, mailto:, javascript:, data:, tel:, protocolo-relative
`//`) e fragments puros (`#anchor`). Query strings e fragments sao descartados antes
da resolucao.

Um link que escape da raiz do repo (ex.: `../../../../etc/passwd`) e marcado como
invalido — protege contra referencias fora do site.

Bloqueante no job `Validate` do ci-fast.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# Prefixos que NAO sao link interno de repo
EXTERNAL = re.compile(r"^(https?:|mailto:|javascript:|data:|tel:|ftp:|//)", re.I)
ATTR = re.compile(r"\b(?:href|src)\s*=\s*[\"']([^\"']*)[\"']", re.I)
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build"}


def iter_html() -> list[Path]:
    out = []
    for p in REPO.rglob("*.html"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        out.append(p)
    return sorted(out)


def resolve(base: Path, val: str) -> Path:
    """Resolve um valor de href/src contra o diretório do HTML (ou a raiz, se '/...')."""
    clean = val.split("?", 1)[0].split("#", 1)[0]
    if clean.endswith("/"):
        clean += "index.html"
    if clean.startswith("/"):
        return REPO / clean.lstrip("/")
    return base.parent / clean


def check_links() -> list[str]:
    errors: list[str] = []
    for html in iter_html():
        text = html.read_text(encoding="utf-8")
        for m in ATTR.finditer(text):
            val = m.group(1).strip()
            if not val or EXTERNAL.match(val):
                continue
            # Placeholder de template (preenchido no render, ex. assets/banners/deprecation.html)
            if "{{" in val or "}}" in val:
                continue
            target = resolve(html, val)
            try:
                target.relative_to(REPO)
            except ValueError:
                errors.append(f"{html.relative_to(REPO)}: link escapa o repo: {val}")
                continue
            if not target.exists():
                errors.append(f"{html.relative_to(REPO)}: link interno ausente: {val}")
    return errors


def main() -> int:
    errors = check_links()
    if errors:
        print("--- INTERNAL LINK ERRORS ---", file=sys.stderr)
        for e in errors:
            print(f"  • {e}", file=sys.stderr)
        print(f"\n{len(errors)} link(s) interno(s) quebrado(s). Corrija os alvos ou remova os links.", file=sys.stderr)
        return 1
    print("OK — todos os links internos resolvem para arquivos do repo.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
