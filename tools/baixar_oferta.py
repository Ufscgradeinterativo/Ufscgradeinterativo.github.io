#!/usr/bin/env python3
"""Baixa a oferta de turmas do próximo semestre e grava oferta/turmas.json para a sugestão de grade.

Uso:
    python3 tools/baixar_oferta.py                      # último semestre publicado, fonte MatrUFSC
    python3 tools/baixar_oferta.py --semestre 20271
    python3 tools/baixar_oferta.py --fonte cagr --semestre 20271    # direto do CAGR (reserva)
    python3 tools/baixar_oferta.py --arquivo 20271-FLO.json         # arquivo do MatrUFSC já baixado
    python3 tools/baixar_oferta.py --campus CBS                     # só um campus (padrão: todos os do site)

Os dados são os do Cadastro de Turmas do CAGR. O MatrUFSC publica uma cópia em JSON
(https://matrufsc.github.io/data/...), que é a fonte padrão por ser mais simples e estável.
O resultado fica guardado no repositório: o site lê só oferta/turmas.json e não depende
de nenhum site externo estar no ar.

Só guarda as disciplinas que aparecem nos currículos do index.html (precisa do Node.js,
igual ao tools/gerar_paginas.py). Turmas canceladas ou bloqueadas ficam de fora.

Formato de oferta/turmas.json:
{
  "sem": "20271", "campus": "FLO", "extraido": "07/12/26 - 18:54", "fonte": "matrufsc",
  "cursos": {"computacao": [208], ...},      # chave do curso no site -> códigos de curso no CAGR
  "d": {"INE5408": [[turma, vagas, ocupadas, pedidos_sem_vaga, [aulas], [professores], curso, situacao], ...]}
}
aulas: "3.1510-3 / CTC-CTC202" = terça (3), 15:10, 3 aulas seguidas, sala CTC-CTC202.
curso: código do curso dono da turma no CAGR (208 = Ciências da Computação).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def saida(campus):
    """Florianópolis fica em oferta/turmas.json; os outros campi em oferta/turmas-<CAMPUS>.json."""
    return os.path.join(RAIZ, "oferta", "turmas.json" if campus == "FLO" else f"turmas-{campus}.json")
MATRUFSC = "https://matrufsc.github.io/data/"

# Curso do site -> códigos do curso no CAGR (o dono de cada turma).
# Inclui o código do ciclo básico (ABI) onde ele existe, porque as turmas das primeiras fases ficam nele.
CURSOS = {
    "administracao": [301], "administracao-noturno": [316], "agronomia": [501], "animacao": [455],
    "antropologia": [337], "arquitetura": [207], "arquivologia": [335], "artes-cenicas": [451],
    "biblioteconomia": [324], "cinema": [450], "ciencia-informacao": [342], "ciencia-dados": [349],
    "cta": [503], "biologicas-bac": [108], "biologicas-lic": [108], "biologicas-not": [110],
    "contabeis": [302], "contabeis-noturno": [317], "economia": [304], "economia-noturno": [318],
    "sociais-bac": [310], "sociais-bac-not": [320], "sociais-lic": [310], "sociais-lic-not": [320],
    "computacao": [208], "design": [454], "design-produto": [452], "direito": [303], "direito-noturno": [5],
    "ef-bac": [444], "ef-lic": [404], "educacao-campo": [334], "enfermagem": [101],
    "civil": [201], "eletronica": [235], "ee": [202], "mecanica": [203], "mecanica-2025": [203], "eq": [216], "sanitaria": [211],
    "alimentos": [215], "aquicultura": [234], "controle": [220], "materiais": [236],
    "producao": [237, 212, 213, 214], "farmacia": [102],
    "filosofia-bac": [323, 329], "filosofia-lic": [307, 328], "fono": [109],
    "fisica-bac": [2], "fisica-lic": [225],
    "geografia-bac": [331], "geografia-bac-not": [332], "geografia-lic": [331], "geografia-lic-not": [332],
    "geologia": [336],
    "historia-bac": [344, 343], "historia-bac-not": [347, 346], "historia-lic": [345, 343], "historia-lic-not": [348, 346],
    "jornalismo": [415],
    "letras-alemao-bac": [461, 460], "letras-alemao-lic": [462, 460],
    "letras-espanhol-bac": [464, 463], "letras-espanhol-lic": [465, 463],
    "letras-frances-bac": [467, 466], "letras-frances-lic": [468, 466],
    "letras-ingles-bac": [470, 469], "letras-ingles-lic": [471, 469],
    "letras-italiano-bac": [473, 472], "letras-italiano-lic": [474, 472],
    "libras-bac": [441], "libras-lic": [440], "intercultural": [341],
    "matematica-bac": [222], "matematica-lic": [223], "medicina": [103], "meteorologia": [230],
    "museologia": [338], "nutricao": [9], "oceanografia": [333], "odontologia": [104], "pedagogia": [308],
    "quimica-tec": [227], "quimica-bac": [226, 3], "quimica-lic": [205], "ri": [340],
    "servico-social": [309], "servico-social-not": [339], "si-not": [238], "zootecnia": [502],
    # Campus Curitibanos (oferta em oferta/turmas-CBS.json)
    "agronomia-cbs": [555], "agronomia-cbs-2014": [555], "florestal": [553], "florestal-2014": [553],
    "medicina-cbs": [556], "veterinaria": [552], "veterinaria-2012": [552],
}
FORA = {"Cancelada", "Bloqueada (inativa)"}


def curriculos():
    """Cursos do index.html (mesma leitura do tools/gerar_paginas.py)."""
    src = open(os.path.join(RAIZ, "index.html"), encoding="utf-8").read()
    ini = src.index("const P1=")
    fim = src.index("\n", src.index("Object.assign(C,", ini))
    js = src[ini:fim] + "\n;process.stdout.write(JSON.stringify(C));"
    return json.loads(subprocess.run(["node", "-"], input=js, capture_output=True, text=True, check=True).stdout)


def baixar_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "grade-ufsc/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def de_matrufsc(dados):
    """[codigo, nome, [[id, carga, vagas, ocupadas, especiais, saldo, pedidos, aulas, profs, curso, status]]]"""
    out = {}
    for cod, _nome, turmas in dados["disciplinas"]:
        for t in turmas:
            tid, _ch, vagas, ocup, _esp, _saldo, ped, aulas, profs, curso, status = t
            out.setdefault(cod, []).append([tid, vagas, ocup, ped, aulas, profs, curso, status])
    return out, dados.get("data_extracao", "")


def de_cagr(semestre, campus):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import cagr_turmas
    out = {}
    for t in cagr_turmas.baixar(semestre, campus):
        aulas = [f'{h["dia"]}.{h["inicio"].replace(":", "")}-{h["aulas"]} / {h["sala"]}' for h in t["horarios"]]
        # O id da turma traz o curso dono: "03208A" = 3ª fase, curso 208.
        m = re.match(r"\d{2}(\d{3})", t["turma"])
        curso = int(m.group(1)) if m else None
        out.setdefault(t["codigo"], []).append(
            [t["turma"], t["vagas"], t["ocupadas"], None, aulas, t["professores"], curso, None])
    import datetime
    return out, datetime.datetime.now().strftime("%d/%m/%y - %H:%M")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--semestre", help="ex.: 20271; padrão: o mais novo publicado no MatrUFSC")
    ap.add_argument("--campus", help="FLO, CBS...; padrão: todos os campi que têm curso no site")
    ap.add_argument("--fonte", choices=["matrufsc", "cagr"], default="matrufsc")
    ap.add_argument("--arquivo", help="arquivo do MatrUFSC já baixado (<semestre>-<campus>.json)")
    a = ap.parse_args()

    C = curriculos()
    falta = sorted(set(C) - set(CURSOS))
    if falta:
        print("Aviso: cursos do site sem código do CAGR em CURSOS:", ", ".join(falta), file=sys.stderr)
    campi = sorted({c.get("campus", "FLO") for c in C.values()})
    if a.arquivo and not a.campus:
        m = re.search(r"-([A-Z]{3})\.json$", os.path.basename(a.arquivo))
        if not m:
            sys.exit("Informe o campus do arquivo com --campus (ex.: --campus CBS).")
        a.campus = m.group(1)
    if a.campus:
        campi = [a.campus.upper()]
    sem = a.semestre
    if not sem and not a.arquivo and a.fonte == "matrufsc":
        sem = baixar_json(MATRUFSC + "index.json")["semesters"][0]
    for campus in campi:
        if a.arquivo:
            dados = json.load(open(a.arquivo, encoding="utf-8"))
            sem = a.semestre or re.search(r"(\d{5})", os.path.basename(a.arquivo)).group(1)
            turmas, extraido = de_matrufsc(dados)
            fonte = "matrufsc"
        elif a.fonte == "cagr":
            if not sem:
                sys.exit("Com --fonte cagr, informe --semestre (ex.: 20271).")
            turmas, extraido = de_cagr(sem, campus)
            fonte = "cagr"
        else:
            dados = baixar_json(f"{MATRUFSC}{sem[:4]}/{sem}-{campus}.json")
            turmas, extraido = de_matrufsc(dados)
            fonte = "matrufsc"
        cs = {k: c for k, c in C.items() if c.get("campus", "FLO") == campus}
        # Disciplinas do mapa e, nos currículos antigos, as equivalentes novas (mapa "eq")
        usados = {d[0] for c in cs.values() for d in c["D"]} | {v for c in cs.values() for v in c.get("eq", {}).values()}
        d = {}
        for cod in sorted(usados & set(turmas)):
            ts = [t for t in turmas[cod] if t[7] not in FORA]
            if ts:
                d[cod] = ts
        res = {"sem": sem, "campus": campus, "extraido": extraido, "fonte": fonte,
               "cursos": {k: v for k, v in CURSOS.items() if k in cs}, "d": d}
        out = saida(campus)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, separators=(",", ":"))
        n = sum(len(v) for v in d.values())
        print(f"OK: {campus} {sem} ({extraido}), {len(d)} disciplinas, {n} turmas -> {os.path.relpath(out, RAIZ)} "
              f"({os.path.getsize(out) // 1024} KB)", file=sys.stderr)


if __name__ == "__main__":
    main()
