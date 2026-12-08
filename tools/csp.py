#!/usr/bin/env python3
"""Atualiza a CSP (Content-Security-Policy) das páginas do site.

O site não usa 'unsafe-inline' para scripts: cada <script> embutido na página
só roda se o hash SHA-256 dele estiver listado em script-src. Assim, um script
injetado (por exemplo, via innerHTML) é bloqueado pelo navegador.

Rode depois de editar qualquer <script> embutido (os geradores já chamam):

    python3 tools/csp.py            # recalcula os hashes de todas as páginas
    python3 tools/csp.py --checar   # só confere; sai com erro se algo estiver desatualizado
"""
import base64, glob, hashlib, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = re.compile(r"<script([^>]*)>(.*?)</script>", re.S | re.I)
SRC = re.compile(r"(<meta http-equiv=\"Content-Security-Policy\" content=\"[^\"]*?script-src )[^;\"]*")


def hashes(html):
    out = []
    for attrs, corpo in SCRIPT.findall(html):
        if "src=" in attrs or "application/ld+json" in attrs:
            continue  # arquivo externo do próprio site ou dados (não executa)
        h = base64.b64encode(hashlib.sha256(corpo.encode("utf-8")).digest()).decode()
        if f"'sha256-{h}'" not in out:
            out.append(f"'sha256-{h}'")
    return out


def atualizar(html):
    if not SRC.search(html):
        raise ValueError("página sem CSP com script-src")
    return SRC.sub(lambda m: m.group(1) + " ".join(["'self'"] + hashes(html)), html, count=1)


def paginas():
    return [os.path.join(RAIZ, f) for f in ("index.html", "privacidade.html", "termos.html")] + \
        sorted(glob.glob(os.path.join(RAIZ, "cursos", "*.html")))


def main(checar=False):
    ruins = []
    for p in paginas():
        s = open(p, encoding="utf-8").read()
        novo = atualizar(s)
        if novo != s:
            ruins.append(os.path.relpath(p, RAIZ))
            if not checar:
                open(p, "w", encoding="utf-8").write(novo)
    if checar:
        for r in ruins:
            print("CSP desatualizada:", r)
        return 1 if ruins else 0
    print(f"CSP atualizada em {len(ruins)} página(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main("--checar" in sys.argv))
