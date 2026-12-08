#!/usr/bin/env python3
"""Leitor do Cadastro de Turmas do CAGR (UFSC). Fonte reserva do tools/baixar_oferta.py.

Página pública: https://cagr.sistemas.ufsc.br/modules/comunidade/cadastroTurmas/

Também funciona sozinho e grava um JSON com as turmas:
    python3 tools/cagr_turmas.py --semestre 20271 --campus FLO
Se a página do CAGR mudar e o download falhar, salve as páginas de resultado pelo
navegador (Ctrl+S) e leia-as assim:
    python3 tools/cagr_turmas.py --semestre 20271 --de-arquivos pagina1.html pagina2.html

Só usa a biblioteca padrão do Python 3.
dia: 2 = segunda ... 7 = sábado (padrão do CAGR).
"""
import argparse
import datetime
import html
import http.cookiejar
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser

URL = "https://cagr.sistemas.ufsc.br/modules/comunidade/cadastroTurmas/"
CAMPI = {"EAD": "0", "FLO": "1", "JOI": "2", "CBS": "3", "ARA": "4", "BLN": "5"}
PAUSA = 1.5  # segundos entre páginas, para não sobrecarregar o CAGR


# ---------------------------------------------------------------- HTML -----

class Formulario(HTMLParser):
    """Lê os campos do formulário formBusca (inputs, selects e botões)."""

    def __init__(self):
        super().__init__()
        self.campos = {}        # nome -> valor
        self.botoes = {}        # nome -> rótulo
        self.opcoes = {}        # nome do select -> [(valor, texto)]
        self._select = None
        self._opt = None
        self._sel_marcado = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        nome = a.get("name")
        if tag == "input" and nome:
            tipo = (a.get("type") or "text").lower()
            if tipo in ("submit", "button", "image"):
                self.botoes[nome] = a.get("value", "")
            elif tipo in ("checkbox", "radio"):
                if "checked" in a:
                    self.campos[nome] = a.get("value", "on")
            else:
                self.campos[nome] = a.get("value", "")
        elif tag == "select" and nome:
            self._select = nome
            self.opcoes[nome] = []
        elif tag == "option" and self._select:
            self._opt = [a.get("value", ""), ""]
            if "selected" in a:
                self._sel_marcado[self._select] = a.get("value", "")

    def handle_data(self, data):
        if self._opt is not None:
            self._opt[1] += data

    def handle_endtag(self, tag):
        if tag == "option" and self._opt is not None and self._select:
            self.opcoes[self._select].append((self._opt[0], self._opt[1].strip()))
            self._opt = None
        elif tag == "select" and self._select:
            nome = self._select
            if nome in self._sel_marcado:
                self.campos[nome] = self._sel_marcado[nome]
            elif self.opcoes[nome]:
                self.campos[nome] = self.opcoes[nome][0][0]
            else:
                self.campos[nome] = ""
            self._select = None


class Tabelas(HTMLParser):
    """Extrai todas as tabelas como listas de linhas; <br> vira quebra de linha."""

    def __init__(self):
        super().__init__()
        self.tabelas = []
        self._pilha = []
        self._linha = None
        self._celula = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self._pilha.append([])
        elif tag == "tr" and self._pilha:
            self._linha = []
        elif tag in ("td", "th") and self._linha is not None:
            self._celula = ""
        elif tag == "br" and self._celula is not None:
            self._celula += "\n"

    def handle_data(self, data):
        if self._celula is not None:
            self._celula += data

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._celula is not None and self._linha is not None:
            texto = "\n".join(re.sub(r"[ \t\r\xa0]+", " ", l).strip()
                              for l in self._celula.split("\n"))
            self._linha.append(texto.strip("\n "))
            self._celula = None
        elif tag == "tr" and self._linha is not None and self._pilha:
            if self._linha:
                self._pilha[-1].append(self._linha)
            self._linha = None
        elif tag == "table" and self._pilha:
            self.tabelas.append(self._pilha.pop())


# ------------------------------------------------------ leitura das turmas --

HORARIO = re.compile(r"(\d)\.(\d{2})(\d{2})-(\d+)\s*(?:/\s*(\S+))?")

COLUNAS = {  # chave -> trechos que identificam o cabeçalho
    "codigo": ["código", "codigo"],
    "turma": ["turma"],
    "nome": ["nome"],
    "horas": ["horas"],
    "vagas": ["ofertadas"],
    "ocupadas": ["ocupadas"],
    "saldo": ["saldo"],
    "horarios": ["horário", "horario"],
    "professor": ["professor"],
}


def _int(s):
    m = re.search(r"-?\d+", s or "")
    return int(m.group()) if m else None


def _mapear_cabecalho(linha):
    mapa = {}
    for i, txt in enumerate(linha):
        t = txt.lower()
        for chave, trechos in COLUNAS.items():
            if chave not in mapa and any(x in t for x in trechos):
                # "Nome da Disciplina" contém "disciplina", "Código da Disciplina" também:
                # por isso "nome" e "codigo" procuram palavras diferentes.
                mapa[chave] = i
                break
    return mapa


def ler_turmas(pagina_html):
    """Devolve a lista de turmas encontradas numa página de resultados."""
    p = Tabelas()
    p.feed(pagina_html)
    turmas = []
    for tab in p.tabelas:
        mapa = None
        for linha in tab:
            if mapa is None:
                m = _mapear_cabecalho(linha)
                if {"codigo", "turma", "horarios"} <= m.keys():
                    mapa = m
                continue
            if len(linha) <= max(mapa.values()):
                continue
            codigo = linha[mapa["codigo"]].strip()
            if not re.fullmatch(r"[A-Z]{3}\d{4}", codigo):
                continue
            horarios = [
                {"dia": int(d), "inicio": f"{hh}:{mm}", "aulas": int(n), "sala": sala or ""}
                for d, hh, mm, n, sala in HORARIO.findall(linha[mapa["horarios"]])
            ]
            prof = linha[mapa["professor"]] if "professor" in mapa else ""
            turmas.append({
                "codigo": codigo,
                "nome": linha[mapa["nome"]].split("\n")[0].strip() if "nome" in mapa else "",
                "turma": linha[mapa["turma"]].strip(),
                "horas_aula": _int(linha[mapa["horas"]]) if "horas" in mapa else None,
                "vagas": _int(linha[mapa["vagas"]]) if "vagas" in mapa else None,
                "ocupadas": _int(linha[mapa["ocupadas"]]) if "ocupadas" in mapa else None,
                "saldo": _int(linha[mapa["saldo"]]) if "saldo" in mapa else None,
                "professores": [x.strip() for x in prof.split("\n") if x.strip()],
                "horarios": horarios,
            })
    return turmas


def total_paginas(pagina_html):
    """Maior número de página que aparece no paginador (dataScroller)."""
    trecho = pagina_html
    i = pagina_html.find("dataScroller")
    if i >= 0:
        trecho = pagina_html[i:i + 20000]
    nums = [int(n) for n in re.findall(r">\s*(\d{1,3})\s*<", trecho)]
    return max(nums) if nums else 1


# ------------------------------------------------------------- download -----

class Cagr:
    def __init__(self):
        self.op = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        self.op.addheaders = [("User-Agent", "grade-sugestao/1.0 (script academico)")]

    def _ler(self, resp):
        bruto = resp.read()
        cs = resp.headers.get_content_charset()
        for enc in filter(None, [cs, "utf-8", "iso-8859-1"]):
            try:
                return bruto.decode(enc)
            except (UnicodeDecodeError, LookupError):
                pass
        return bruto.decode("iso-8859-1", "replace")

    def get(self):
        with self.op.open(URL, timeout=60) as r:
            return self._ler(r)

    def post(self, dados):
        corpo = urllib.parse.urlencode(dados).encode("iso-8859-1", "replace")
        req = urllib.request.Request(URL, data=corpo, headers={
            "Content-Type": "application/x-www-form-urlencoded; charset=ISO-8859-1"})
        with self.op.open(req, timeout=120) as r:
            return self._ler(r)


def _viewstate(pagina_html, atual):
    m = re.search(r'name="javax\.faces\.ViewState"[^>]*value="([^"]*)"', pagina_html) or \
        re.search(r'value="([^"]*)"[^>]*name="javax\.faces\.ViewState"', pagina_html)
    return html.unescape(m.group(1)) if m else atual


def baixar(semestre, campus):
    cagr = Cagr()
    inicio = cagr.get()
    f = Formulario()
    f.feed(inicio)

    sem = next((k for k in f.campos if k.endswith("selectSemestre")), None)
    cam = next((k for k in f.campos if k.endswith("selectCampus")), None)
    if not sem or not cam:
        sys.exit("Não achei os campos de semestre/campus na página. "
                 "A página do CAGR pode ter mudado: use --de-arquivos.")
    semestres = [v for v, _ in f.opcoes.get(sem, [])]
    if semestres and semestre not in semestres:
        sys.exit(f"Semestre {semestre} ainda não está no CAGR. Disponíveis: {', '.join(semestres)}")

    dados = dict(f.campos)
    dados[sem] = semestre
    dados[cam] = CAMPI.get(campus.upper(), campus)
    botao = next((k for k, v in f.botoes.items() if "buscar" in v.lower()), None)
    if botao:
        dados[botao] = f.botoes[botao]
    vs = dados.get("javax.faces.ViewState", "")

    print(f"Buscando {semestre} / {campus}...", file=sys.stderr)
    pagina = cagr.post(dados)
    vs = _viewstate(pagina, vs)
    turmas = ler_turmas(pagina)
    n = total_paginas(pagina)
    print(f"  página 1/{n}: {len(turmas)} turmas", file=sys.stderr)

    scroller = next((m for m in re.findall(r'(formBusca:dataScroller\d*)', pagina)), "formBusca:dataScroller1")
    form_id = "formBusca"
    for p in range(2, n + 1):
        time.sleep(PAUSA)
        d = dict(dados)
        if botao:
            d.pop(botao, None)
        d.update({"AJAXREQUEST": "_viewRoot", form_id: form_id,
                  "javax.faces.ViewState": vs, scroller: str(p), "autoScroll": ""})
        pagina = cagr.post(d)
        vs = _viewstate(pagina, vs)
        novas = ler_turmas(pagina)
        print(f"  página {p}/{n}: {len(novas)} turmas", file=sys.stderr)
        turmas += novas
    return turmas


# ------------------------------------------------------------------ saída ---

def agrupar(turmas, semestre, campus):
    disc = {}
    vistas = set()
    for t in turmas:
        chave = (t["codigo"], t["turma"])
        if chave in vistas:
            continue
        vistas.add(chave)
        d = disc.setdefault(t["codigo"], {"nome": t["nome"], "turmas": []})
        d["turmas"].append({k: v for k, v in t.items() if k not in ("codigo", "nome")})
    return {
        "semestre": semestre,
        "campus": campus.upper(),
        "gerado_em": datetime.datetime.now().isoformat(timespec="seconds"),
        "fonte": URL,
        "disciplinas": dict(sorted(disc.items())),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--semestre", required=True, help="ex.: 20271 (2027/1)")
    ap.add_argument("--campus", default="FLO", help="FLO, JOI, CBS, ARA, BLN ou EAD (padrão FLO)")
    ap.add_argument("--saida", help="arquivo JSON (padrão: turmas-<semestre>-<campus>.json)")
    ap.add_argument("--de-arquivos", nargs="+", metavar="HTML",
                    help="ler páginas salvas pelo navegador em vez de baixar")
    a = ap.parse_args()

    if a.de_arquivos:
        turmas = []
        for arq in a.de_arquivos:
            bruto = open(arq, "rb").read()
            try:
                txt = bruto.decode("utf-8")
            except UnicodeDecodeError:
                txt = bruto.decode("iso-8859-1")
            achadas = ler_turmas(txt)
            print(f"{arq}: {len(achadas)} turmas", file=sys.stderr)
            turmas += achadas
    else:
        turmas = baixar(a.semestre, a.campus)

    if not turmas:
        sys.exit("Nenhuma turma encontrada. Confira o semestre ou use --de-arquivos.")
    saida = a.saida or f"turmas-{a.semestre}-{a.campus.upper()}.json"
    res = agrupar(turmas, a.semestre, a.campus)
    with open(saida, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print(f"OK: {len(res['disciplinas'])} disciplinas, {len(turmas)} turmas -> {saida}", file=sys.stderr)


if __name__ == "__main__":
    main()
