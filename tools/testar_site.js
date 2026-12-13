#!/usr/bin/env node
/*
 Testes do site Grade UFSC: dados, cada curso, sugestão de grade, interações e segurança.

 Uso (com o site servido localmente):
   python3 -m http.server 8765 --bind 127.0.0.1      (em outro terminal, na raiz do repositório)
   node tools/testar_site.js [pasta-do-relatorio]

 Precisa do Node.js e do Playwright (com Chromium). Gera relatorio-testes.html e relatorio-testes.json
 na pasta indicada (padrão: pasta atual). Sai com código 1 se algum teste falhar.
*/
const fs = require("fs"), path = require("path"), vm = require("vm");
const { chromium, devices } = require("playwright");

const RAIZ = path.resolve(__dirname, "..");
const BASE = process.env.BASE_URL || "http://127.0.0.1:8765/";
const SAIDA = path.resolve(process.argv[2] || ".");
const R = []; // resultados: {grupo, nome, ok, nivel, detalhe}
const add = (grupo, nome, ok, detalhe = "", nivel) => R.push({ grupo, nome, ok: !!ok, nivel: nivel || (ok ? "ok" : "erro"), detalhe: String(detalhe || "") });
const aviso = (grupo, nome, detalhe) => R.push({ grupo, nome, ok: true, nivel: "aviso", detalhe });

// ---------------------------------------------------------------- dados ----
const SRC = fs.readFileSync(path.join(RAIZ, "index.html"), "utf8");
function cursos() {
  const ini = SRC.indexOf("const P1="), fim = SRC.indexOf("\n", SRC.indexOf("Object.assign(C,", ini));
  const ctx = {}; vm.createContext(ctx);
  vm.runInContext(SRC.slice(ini, fim) + "\n;globalThis.__C=C;", ctx);
  return ctx.__C;
}
const C = cursos();
// Uma oferta por campus: oferta/turmas.json (Florianópolis) e oferta/turmas-<CAMPUS>.json
const OFS = {};
for (const f of fs.readdirSync(path.join(RAIZ, "oferta")).filter(f => /^turmas(-[A-Z]{3})?\.json$/.test(f)))
  OFS[(f.match(/-([A-Z]{3})/) || [, "FLO"])[1]] = JSON.parse(fs.readFileSync(path.join(RAIZ, "oferta", f), "utf8"));
const OF = OFS.FLO, campo = k => C[k].campus || "FLO", OFc = k => OFS[campo(k)];
const especial = c => /^(OPT|PROJ|ESC|POOL)/.test(c);
const SLOT = ["0730", "0820", "0910", "1010", "1100", "1330", "1420", "1510", "1620", "1710", "1830", "1920", "2020", "2110"];

function testarDados() {
  const G = "Dados dos currículos";
  const keys = Object.keys(C);
  add(G, `${keys.length} cursos carregados do index.html`, keys.length > 0);
  const dup = (arr) => arr.filter((x, i) => arr.indexOf(x) !== i);
  const slugs = keys.map(k => C[k].slug), lkeys = keys.map(k => C[k].key);
  add(G, "Endereços (#slug) únicos", !dup(slugs).length, dup(slugs).join(", "));
  add(G, "Chaves de progresso (localStorage) únicas", !dup(lkeys).length, dup(lkeys).join(", "));
  const prob = { cod: [], pre: [], fase: [], ciclo: [], h: [] };
  for (const k of keys) {
    const D = C[k].D, cods = D.map(d => d[0]), set = new Set(cods);
    if (dup(cods).length) prob.cod.push(`${k}: ${[...new Set(dup(cods))].join(", ")}`);
    for (const d of D) for (const p of (d[4] || []).flat()) if (!set.has(p)) prob.pre.push(`${k}: ${d[0]} pede ${p}`);
    const fs_ = [...new Set(D.map(d => d[3]))].sort((a, b) => a - b);
    if (fs_.some((f, i) => f !== i + 1)) prob.fase.push(`${k}: fases ${fs_.join(",")}`);
    if (D.some(d => !(d[2] >= 0))) prob.h.push(k);
    // ciclo de pré-requisitos
    const M = Object.fromEntries(D.map(d => [d[0], (d[4] || []).flat()])), cor = {};
    const dfs = c => { cor[c] = 1; for (const p of M[c] || []) { if (cor[p] === 1) return c + "→" + p; if (!cor[p]) { const r = dfs(p); if (r) return r } } cor[c] = 2; return null };
    for (const c of cods) if (!cor[c]) { const r = dfs(c); if (r) { prob.ciclo.push(`${k}: ${r}`); break } }
    // pré-requisito em fase igual ou posterior (suspeito, não erro)
    for (const d of D) for (const p of (d[4] || []).flat()) { const dp = D.find(x => x[0] === p); if (dp && dp[3] >= d[3] && !especial(d[0])) prob.fasePre = (prob.fasePre || []).concat(`${k}: ${d[0]} (fase ${d[3]}) pede ${p} (fase ${dp[3]})`) }
  }
  add(G, "Códigos de disciplina sem repetição dentro do curso", !prob.cod.length, prob.cod.join("; "));
  add(G, "Todo pré-requisito existe no próprio currículo", !prob.pre.length, prob.pre.slice(0, 30).join("; "));
  add(G, "Fases em sequência (1, 2, 3…)", !prob.fase.length, prob.fase.join("; "));
  add(G, "Sem ciclos de pré-requisito", !prob.ciclo.length, prob.ciclo.join("; "));
  add(G, "Carga horária válida", !prob.h.length, prob.h.join(", "));
  if (prob.fasePre && prob.fasePre.length) aviso(G, `${prob.fasePre.length} pré-requisito(s) na mesma fase ou em fase posterior`, prob.fasePre.slice(0, 15).join("; ") + (prob.fasePre.length > 15 ? " …" : ""));

  // páginas geradas e sitemap
  const G2 = "Páginas e sitemap";
  const sm = fs.readFileSync(path.join(RAIZ, "sitemap.xml"), "utf8");
  const locs = [...sm.matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => m[1]);
  const falta = locs.filter(u => { let p = u.replace(/^https:\/\/ufscgradeinterativo\.github\.io\//, ""); if (!p || p.endsWith("/")) p += "index.html"; return !fs.existsSync(path.join(RAIZ, p)) });
  add(G2, `${locs.length} endereços do sitemap existem no repositório`, !falta.length, falta.join(", "));
  const pags = fs.readdirSync(path.join(RAIZ, "cursos")).filter(f => f.endsWith(".html"));
  const ruins = [];
  for (const f of pags) {
    const h = fs.readFileSync(path.join(RAIZ, "cursos", f), "utf8");
    for (const m of h.matchAll(/href="\.\.\/(?:index\.html)?#([^"]+)"/g)) if (!slugs.includes(m[1])) ruins.push(`${f} → #${m[1]}`);
    if (!/Content-Security-Policy/.test(h)) ruins.push(`${f}: sem CSP`);
  }
  add(G2, `${pags.length} páginas de curso: links para o mapa válidos e com CSP`, !ruins.length, ruins.join("; "));
  const semPag = keys.filter(k => !pags.some(f => fs.readFileSync(path.join(RAIZ, "cursos", f), "utf8").includes(`#${C[k].slug}"`)));
  add(G2, "Todo curso do mapa tem página própria em cursos/", !semPag.length, semPag.join(", "));
}

function testarOferta() {
  const G = "Oferta de turmas (oferta/turmas*.json)";
  const semOf = [...new Set(Object.keys(C).map(campo))].filter(cp => !OFS[cp]);
  add(G, "Todo campus com curso no site tem arquivo de oferta", !semOf.length, semOf.join(", "));
  const re = /^([2-7])\.(\d{4})-([1-9]\d*) \/ (.+)$/, ruins = [], foraSlot = [], estoura = [];
  let n = 0;
  for (const [cp, OF] of Object.entries(OFS)) {
  add(G, `${cp}: semestre ${OF.sem}, extraído em ${OF.extraido}`, /^\d{5}$/.test(OF.sem) && OF.campus === cp);
  const ks = Object.keys(C).filter(k => campo(k) === cp);
  const cods = new Set(ks.flatMap(k => [...C[k].D.map(d => d[0]), ...Object.values(C[k].eq || {})]));
  const fora = Object.keys(OF.d).filter(c => !cods.has(c));
  add(G, `${cp}: ${Object.keys(OF.d).length} disciplinas, todas de algum currículo do campus`, !fora.length, fora.slice(0, 20).join(", "));
  const semMapa = ks.filter(k => !(OF.cursos[k] || []).length);
  add(G, `${cp}: todo curso tem código do CAGR para priorizar as próprias turmas`, !semMapa.length, semMapa.join(", "));
  for (const [c, ts] of Object.entries(OF.d)) for (const t of ts) {
    n++;
    if (t.length !== 8) ruins.push(`${c} ${t[0]}: ${t.length} campos`);
    for (const a of t[4]) {
      const m = re.exec(a);
      if (!m) { ruins.push(`${c} ${t[0]}: "${a}"`); continue }
      const i = SLOT.indexOf(m[2]);
      if (i < 0) foraSlot.push(`${c} ${t[0]}: ${a}`);
      else if (i + +m[3] > SLOT.length) estoura.push(`${c} ${t[0]}: ${a}`);
    }
    if (["Cancelada", "Bloqueada (inativa)"].includes(t[7])) ruins.push(`${c} ${t[0]}: turma ${t[7]} no arquivo`);
  }
  }
  add(G, `${n} turmas com formato válido`, !ruins.length, ruins.slice(0, 20).join("; "));
  if (foraSlot.length) aviso(G, `${foraSlot.length} aula(s) começam fora dos horários padrão da UFSC (não entram na grade desenhada)`, foraSlot.slice(0, 15).join("; "));
  else add(G, "Todas as aulas começam nos horários padrão da UFSC", true);
  add(G, "Nenhuma aula passa das 22:00", !estoura.length, estoura.slice(0, 15).join("; "));
}

// ------------------------------------------------------------- navegador ---
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function novaPagina(b, opts = {}) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, ...opts });
  // fontes do Google podem estar bloqueadas na rede de teste: responde vazio para não gerar erro falso
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/, r => r.fulfill({ status: 200, contentType: "text/css", body: "" }));
  await ctx.route(/goatcounter\.com/, r => r.fulfill({ status: 204, body: "" }));
  const p = await ctx.newPage();
  p.__erros = [];
  p.on("pageerror", e => p.__erros.push(e.message));
  p.on("console", m => { if (m.type() === "error") p.__erros.push(m.text()) });
  p.on("requestfailed", r => { if (!r.url().includes("goatcounter")) p.__erros.push("falhou: " + r.url()) });
  return p;
}
// abre um curso com carregamento completo (trocar só o # não troca o curso: o site bloqueia isso de propósito)
let NAV = 0;
async function abrir(p, slug, prep, arg) {
  if (prep) { await p.goto(BASE + "?n=" + (++NAV) + "#" + slug); await p.evaluate(prep, arg) }
  await p.goto(BASE + "?n=" + (++NAV) + "#" + slug);
}
async function esperaSug(p) {
  await p.waitForFunction(() => { const r = document.getElementById("sgr"); return r && (r.querySelector(".sgg") || (r.querySelector(".sgmsg") && !/Carregando/.test(r.innerText))) }, null, { timeout: 15000 });
}

async function testarCursos(b) {
  const G = "Cada curso abre e sugere grade (aluno novo)";
  const p = await novaPagina(b);
  await p.goto(BASE);
  const falhas = [], semSug = [], lentos = [], calouro = [];
  for (const k of Object.keys(C)) {
    const c = C[k];
    p.__erros.length = 0;
    await abrir(p, c.slug, () => localStorage.clear());
    try { await esperaSug(p) } catch (e) { falhas.push(`${k}: sugestão não terminou`); continue }
    const r = await p.evaluate(() => ({ t: document.getElementById("ttl").textContent, n: document.querySelectorAll("#board .c").length, g: !!document.querySelector("#sgr .sgg"), msg: (document.querySelector("#sgr .sgmsg") || {}).innerText || "" }));
    if (r.t !== c.nome) falhas.push(`${k}: título "${r.t}"`);
    if (r.n !== c.D.length) falhas.push(`${k}: ${r.n} de ${c.D.length} disciplinas no mapa`);
    if (p.__erros.length) falhas.push(`${k}: ${p.__erros.join(" | ")}`);
    if (!r.g) (/reservadas para os calouros/.test(r.msg || "") ? calouro : semSug).push(k === undefined ? r.msg : `${k}: ${r.msg}`);
    const t0 = Date.now(); await p.click('[data-sgn="8"]'); const dt = Date.now() - t0; if (dt > 1500) lentos.push(`${k}: ${dt} ms`);
    await p.click('[data-sgn="5"]');
  }
  add(G, `${Object.keys(C).length} cursos: título, mapa completo e sem erros no console`, !falhas.length, falhas.join("; "));
  add(G, "Aluno novo recebe uma grade sugerida em todos os cursos", !semSug.length, semSug.join("; "), semSug.length ? "aviso" : "ok");
  // Sem nada marcado, só a 1ª fase está liberada; as turmas dela são reservadas aos calouros
  if (calouro.length) add(G, `${calouro.length} curso(s) só com 1ª fase liberada mostram o aviso de turmas de calouros`, true, calouro.map(x => x.split(":")[0]).join(", "), "ok");
  add(G, "Sugestão com 8 disciplinas responde em menos de 1,5 s", !lentos.length, lentos.join("; "), lentos.length ? "aviso" : "ok");
  await p.context().close();
}

// confere cada opção mostrada contra os dados oficiais
const DIA = { Seg: 2, Ter: 3, Qua: 4, Qui: 5, Sex: 6, "Sáb": 7 };
const min = t => +t.slice(0, 2) * 60 + +t.slice(3);
function turnoOk(t, turno) {
  const lim = { int: [0, 13], man: [0, 4], tar: [5, 9], noi: [10, 13] }[turno];
  return turno === "int" || t[4].every(a => { const m = /^(\d)\.(\d{4})-(\d+)/.exec(a), i = SLOT.indexOf(m[2]); return i >= lim[0] && i + +m[3] - 1 <= lim[1] });
}
async function testarSugestao(b) {
  const G = "Sugestão de grade: regras";
  const p = await novaPagina(b);
  await p.goto(BASE);
  const amostra = ["computacao", "civil", "direito-noturno", "si-not", "medicina", "eq", "administracao-noturno", "letras-ingles-lic", "historia-bac", "arquitetura", "fisica-bac", "pedagogia", "agronomia-cbs", "veterinaria-2012", "medicina-cbs"].filter(k => C[k]);
  const erros = { choque: [], pre: [], aprov: [], turma: [], hora: [], turno: [], outro: [], reserv: [], qtd: [] };
  let opcoes = 0, rnd = 7;
  const rand = () => (rnd = (rnd * 1103515245 + 12345) % 2147483648) / 2147483648;
  for (const k of amostra) {
    const OF = OFc(k), c = C[k], NF = Math.max(...c.D.map(d => d[3])), own = OF.cursos[k] || [];
    for (const [fase, turno, n] of [[2, "int", 5], [Math.ceil(NF / 2), "int", 6], [Math.max(1, NF - 2), "man", 4], [3, "noi", 3], [3, "tar", 5]]) {
      const s = {};
      for (const d of c.D) if (!especial(d[0]) && d[3] < fase && rand() > 0.15) s[d[0]] = "ap";
      await abrir(p, c.slug, ([key, st, sg]) => { localStorage.clear(); localStorage.setItem(key, st); localStorage.setItem("grade-sug", sg) }, [c.key, JSON.stringify({ s, o: {}, p: {}, e: {} }), JSON.stringify({ n, cu: true, meu: true, turno })]);
      await esperaSug(p);
      const ap = new Set(Object.keys(s)), hrs = c.D.reduce((a, d) => a + (ap.has(d[0]) ? d[2] : 0), 0);
      for (let o = 0; o < 3; o++) {
        const itens = await p.evaluate(() => [...document.querySelectorAll("#sgr .sgl li")].map(li => ({ m: li.querySelector(".m").innerText, hs: li.querySelector(".hs").innerText, out: !!li.querySelector(".tag.out") })));
        if (!itens.length) break;
        opcoes++;
        const tag = `${k} fase ${fase} ${turno} opção ${o + 1}`;
        const aviso_ = await p.evaluate(() => (document.querySelector("#sgr .sgtop + p.sub") || {}).innerText || "");
        if (itens.length !== n && !aviso_) erros.qtd.push(`${tag}: ${itens.length} de ${n} sem explicação`);
        const blocos = [];
        for (const it of itens) {
          const cod = (it.m.match(/^[A-Z]{3}\d{4}/) || [it.m.split(" · ")[0]])[0], ofc = OF.d[cod] ? cod : (c.eq || {})[cod], tid = (it.m.match(/turma (\S+)/) || [])[1];
          const d = c.D.find(x => x[0] === cod);
          if (!d) { erros.pre.push(`${tag}: ${cod} não é do curso`); continue }
          if (ap.has(cod)) erros.aprov.push(`${tag}: ${cod} já aprovada`);
          if (!(d[4] || []).every(g => [].concat(g).some(x => ap.has(x)))) erros.pre.push(`${tag}: ${cod} sem pré-requisito`);
          if ((d[5] || 0) > hrs) erros.pre.push(`${tag}: ${cod} exige ${d[5]} h/a (aluno tem ${hrs})`);
          const t = (OF.d[ofc] || []).find(x => x[0] === tid);
          if (!t) { erros.turma.push(`${tag}: ${cod} turma ${tid} não existe na oferta`); continue }
          if (!turnoOk(t, turno)) erros.turno.push(`${tag}: ${cod} ${tid} fora do turno`);
          if (!own.includes(t[6]) && t[7] === "Reservada Curso") erros.reserv.push(`${tag}: ${cod} ${tid} reservada para outro curso`);
          const temPropria = (OF.d[ofc] || []).some(x => own.includes(x[6]) && turnoOk(x, turno));
          if (it.out && temPropria) erros.outro.push(`${tag}: ${cod} usou turma de outro curso tendo a própria`);
          if (!it.out && !own.includes(t[6])) erros.outro.push(`${tag}: ${cod} ${tid} é de outro curso sem aviso`);
          const linhas = it.hs.split(/\n| · /).filter(l => /^(Seg|Ter|Qua|Qui|Sex|Sáb) /.test(l));
          if (linhas.length !== t[4].length) erros.hora.push(`${tag}: ${cod} mostra ${linhas.length} de ${t[4].length} aulas`);
          for (const l of linhas) {
            const m = /^(\S+) (\d\d:\d\d)–(\d\d:\d\d)/.exec(l);
            if (!m) { erros.hora.push(`${tag}: "${l}"`); continue }
            if (!t[4].some(a => a.startsWith(`${DIA[m[1]]}.${m[2].replace(":", "")}-`))) erros.hora.push(`${tag}: ${cod} ${l} não bate com o CAGR`);
            blocos.push({ cod, d: DIA[m[1]], i: min(m[2]), f: min(m[3]) });
          }
        }
        for (let i = 0; i < blocos.length; i++) for (let j = i + 1; j < blocos.length; j++) { const a = blocos[i], z = blocos[j]; if (a.d === z.d && a.i < z.f && z.i < a.f) erros.choque.push(`${tag}: ${a.cod} × ${z.cod}`) }
        const prox = await p.$('[data-sgv="1"]:not([disabled])'); if (!prox) break; await prox.click();
      }
    }
  }
  add(G, `${opcoes} opções conferidas em ${amostra.length} cursos: nenhuma com choque de horário`, !erros.choque.length, erros.choque.join("; "));
  add(G, "Só sugere disciplinas com pré-requisitos e carga mínima cumpridos", !erros.pre.length, erros.pre.join("; "));
  add(G, "Nunca sugere disciplina já aprovada", !erros.aprov.length, erros.aprov.join("; "));
  add(G, "Turma e horários batem com a oferta do CAGR", !erros.turma.length && !erros.hora.length, erros.turma.concat(erros.hora).join("; "));
  add(G, "Turno escolhido é respeitado", !erros.turno.length, erros.turno.join("; "));
  add(G, "Prioriza turmas do próprio curso e avisa quando usa de outro", !erros.outro.length, erros.outro.join("; "));
  add(G, "Não usa turma reservada para outro curso", !erros.reserv.length, erros.reserv.join("; "));
  add(G, "Quantidade pedida é atendida ou explicada", !erros.qtd.length, erros.qtd.join("; "));
  if (p.__erros.length) add(G, "Sem erros no console durante os testes", false, p.__erros.join("; "));
  await p.context().close();
}

async function testarInteracoes(b) {
  const G = "Interações";
  const c = C.computacao, cod = c.D.find(d => d[3] === 1 && !especial(d[0]))[0];
  const p = await novaPagina(b);
  await abrir(p, "computacao", () => localStorage.clear()); await esperaSug(p);
  // marcar aprovada pelo painel
  await p.click(`#n-${cod}`); await p.waitForSelector("#sheet.on");
  await p.click('#sheet [data-s="ap"]'); await sleep(300);
  const salvo = await p.evaluate(k => (JSON.parse(localStorage.getItem(k)) || { s: {} }).s, c.key);
  add(G, "Marcar disciplina como aprovada salva o progresso", salvo[cod] === "ap", JSON.stringify(salvo));
  await p.reload(); await esperaSug(p);
  add(G, "Progresso continua depois de recarregar", await p.$eval(`#n-${cod}`, e => e.classList.contains("ap")));
  const sugTem = await p.evaluate(cd => [...document.querySelectorAll("#sgr .sgl .m")].some(m => m.innerText.startsWith(cd + " ")), cod);
  add(G, "Sugestão se atualiza: disciplina aprovada sai da grade", !sugTem);
  // Esc fecha painel
  await p.click(`#n-${cod}`); await p.waitForSelector("#sheet.on"); await p.keyboard.press("Escape"); await sleep(200);
  add(G, "Tecla Esc fecha o painel da disciplina", !(await p.$("#sheet.on")));
  // trocar curso pela busca
  await p.click("#cbtn"); await p.fill("#cq", "civil"); await p.keyboard.press("Enter"); await sleep(400);
  add(G, "Busca de curso troca para Engenharia Civil", (await p.textContent("#ttl")) === C.civil.nome && (await p.evaluate(() => location.hash)) === "#" + C.civil.slug);
  await p.click("#cbtn"); await p.fill("#cq", "zzzz");
  add(G, "Busca sem resultado mostra aviso", /Nenhum curso/.test(await p.textContent("#clist")));
  await p.keyboard.press("Escape");
  // tema
  const t0 = await p.evaluate(() => document.documentElement.dataset.theme || "auto"); await p.click("#tbtn");
  const t1 = await p.evaluate(() => [document.documentElement.dataset.theme, localStorage.getItem("grade-tema")]);
  add(G, "Botão de tema alterna e salva a escolha", t1[0] && t1[0] !== t0 && t1[1] === t1[0], `${t0} → ${t1}`);
  // apagar progresso (dois toques)
  await abrir(p, "computacao"); await esperaSug(p);
  await p.click("#rs"); await p.click("#rs"); await sleep(200);
  const vazio = await p.evaluate(k => JSON.stringify((JSON.parse(localStorage.getItem(k)) || {}).s || {}), c.key);
  add(G, "Apagar progresso pede confirmação e limpa o curso", vazio === "{}", vazio);
  // marcar várias + desfazer
  await p.click("#mbtn"); await p.click(`#n-${cod}`); await sleep(200); const m1 = await p.$eval(`#n-${cod}`, e => e.classList.contains("ap"));
  await p.click("#mundo"); await sleep(200); const m2 = await p.$eval(`#n-${cod}`, e => e.classList.contains("ap")); await p.click("#mdone");
  add(G, "Modo \"marcar várias\" marca e desfaz", m1 && !m2);
  // opções da sugestão salvas
  await p.click('[data-sgt="noi"]'); await p.click('[data-sgn="3"]'); await p.reload(); await esperaSug(p);
  const sg = await p.evaluate(() => [document.querySelector('[data-sgt="noi"]').getAttribute("aria-pressed"), document.querySelector('[data-sgn="3"]').getAttribute("aria-pressed")]);
  add(G, "Escolhas da sugestão (turno, quantidade) ficam salvas", sg[0] === "true" && sg[1] === "true", sg.join(","));
  add(G, "Sem erros no console nas interações", !p.__erros.length, p.__erros.join("; "));
  await p.context().close();

  // celular
  const G2 = "Celular";
  const m = await novaPagina(b, { ...devices["iPhone 13"] });
  await abrir(m, "computacao"); await esperaSug(m);
  const larg = await m.evaluate(() => [document.documentElement.scrollWidth, innerWidth]);
  add(G2, "Página não rola para o lado no celular", larg[0] <= larg[1] + 1, `${larg[0]} px de conteúdo em tela de ${larg[1]} px`);
  const peq = await m.evaluate(() => [...document.querySelectorAll("#sugestao button")].filter(b => { const r = b.getBoundingClientRect(); return r.width && r.height < 36 }).map(b => b.innerText.trim()));
  add(G2, "Botões da sugestão com altura de toque adequada (≥ 36 px)", !peq.length, peq.join(", "), peq.length ? "aviso" : "ok");
  const corta = await m.evaluate(() => [...document.querySelectorAll(".sgb b")].filter(b => b.scrollWidth > b.clientWidth + 1).map(b => b.innerText));
  add(G2, "Códigos nos blocos da grade não ficam cortados", !corta.length, corta.join(", "), corta.length ? "aviso" : "ok");
  await m.context().close();
}

async function testarSeguranca(b) {
  const G = "Segurança";
  const XSS = `"><img src=x onerror="window.__xss=1"><svg onload="window.__xss=1">`;
  // 1) endereço com código malicioso
  let p = await novaPagina(b);
  await p.goto(BASE + "#" + encodeURIComponent(XSS)); await sleep(800);
  add(G, "Código malicioso no endereço (#) não executa", !(await p.evaluate(() => window.__xss)));
  await p.goto(BASE + "?q=" + encodeURIComponent(XSS) + "#computacao"); await sleep(500);
  add(G, "Código malicioso em parâmetro (?q=) não executa", !(await p.evaluate(() => window.__xss)));
  // 2) dados salvos adulterados (o que um atacante conseguiria se o usuário colasse um backup malicioso)
  const c = C.computacao, cod = c.D[0][0], slot = c.D.find(d => /^OPT/.test(d[0]));
  const ruim = { s: { [cod]: `ap" onmouseover="window.__xss=1` }, o: slot ? { [slot[0]]: XSS } : {}, p: {}, e: slot ? { [slot[0]]: { n: XSS, h: 72, o: "out", a: "sim" } } : {} };
  await abrir(p, "computacao", ([k, v, x]) => { localStorage.setItem(k, v); localStorage.setItem("grade-sug", JSON.stringify({ n: `<img src=x onerror="window.__xss=1">`, turno: x })) }, [c.key, JSON.stringify(ruim), XSS]);
  await sleep(1200);
  await p.hover(`#n-${cod}`).catch(() => { });
  if (slot) { await p.click(`#n-${slot[0]}`).catch(() => { }); await sleep(300) }
  const x2 = await p.evaluate(() => window.__xss);
  add(G, "Progresso salvo adulterado (localStorage) não executa código", !x2,
    x2 ? "O valor do status da disciplina vai direto para o atributo class do HTML. Só explorável por quem já mexe no navegador da vítima (self-XSS), mas vale validar os valores ao carregar." : "");
  const quebrou = p.__erros.slice(); p.__erros.length = 0;
  add(G, "Página não quebra com dados salvos inválidos", !quebrou.length, quebrou.join("; "), quebrou.length ? "aviso" : "ok");
  await p.context().close();
  // 3) JSON corrompido
  p = await novaPagina(b);
  await abrir(p, "computacao", k => { localStorage.setItem(k, "{não é json"); localStorage.setItem("grade-sug", "[[[") }, c.key);
  await esperaSug(p).catch(() => { });
  const ok3 = await p.evaluate(() => document.querySelectorAll("#board .c").length > 0 && !!document.querySelector("#sgr .sgg,#sgr .sgmsg"));
  add(G, "Dados salvos corrompidos não travam o site", ok3 && !p.__erros.length, p.__erros.join("; "));
  // 3b) curso salvo inválido ("__proto__") sem # no endereço
  p = await novaPagina(b);
  await p.goto(BASE + "?n=" + (++NAV)); await p.evaluate(() => localStorage.setItem("grade-curso", "__proto__"));
  await p.goto(BASE + "?n=" + (++NAV)); await sleep(1200);
  const ok3b = await p.evaluate(() => document.querySelectorAll("#board .c").length > 0);
  add(G, "Curso salvo inválido no navegador não trava o site", ok3b && !p.__erros.length, p.__erros.join("; "));
  await p.context().close();
  // 3c) trocar o curso pelo # com a página aberta
  p = await novaPagina(b);
  await abrir(p, "computacao"); await sleep(400);
  await p.evaluate(() => { location.hash = "#civil" }); await sleep(600);
  const h = await p.evaluate(() => [location.hash, document.getElementById("ttl").textContent]);
  aviso(G, "Trocar o curso digitando outro #curso no endereço, com o site aberto",
    h[1] === C.civil.nome ? "Troca normalmente." : `Não troca: o endereço volta para ${h[0]} e continua em "${h[1]}". É efeito da proteção "Voltar não deve trocar o curso" (início do index.html), que bloqueia toda mudança de # feita com a página aberta. Links de fora e das páginas cursos/ funcionam, porque abrem a página do zero.`);
  await p.context().close();
  p = await novaPagina(b);
  // 4) proteção contra outro site embutir a página (iframe / clickjacking)
  // A página começa oculta (<style id="acj">) e só aparece quando está fora de iframe.
  const visivel = [];
  for (const u of ["?n=vis#computacao", "termos.html", "cursos/index.html", "cursos/geologia.html"]) {
    const q = await novaPagina(b);
    try { await q.goto(BASE + u); await sleep(300); visivel.push([u, await q.evaluate(() => getComputedStyle(document.documentElement).display !== "none" && !document.getElementById("acj"))]) }
    catch (e) { visivel.push([u, false]) }
    await q.context().close();
  }
  for (const u of ["termos.html", "cursos/geologia.html", ""]) {
    const cx = await b.newContext({ javaScriptEnabled: false }), q = await cx.newPage();
    try { await q.goto(BASE + u); visivel.push([u + " (sem JavaScript)", await q.locator("body").isVisible()]) }
    catch (e) { visivel.push([u + " (sem JavaScript)", false]) }
    await cx.close();
  }
  add(G, "Páginas aparecem normalmente quando abertas direto (fora de iframe)", visivel.every(v => v[1]), visivel.filter(v => !v[1]).map(v => v[0]).join(", "));
  // 4a) sem copiar, selecionar ou menu de toque longo em todas as páginas (campos de texto continuam livres)
  const copia = [];
  for (const u of ["?n=cp#computacao", "termos.html", "privacidade.html", "cursos/index.html", "cursos/geologia.html"]) {
    const q = await novaPagina(b);
    try {
      await q.goto(BASE + u); await sleep(300);
      const r = await q.evaluate(() => {
        const ev = (t, el) => { const e = new Event(t, { bubbles: true, cancelable: true }); el.dispatchEvent(e); return e.defaultPrevented };
        const txt = document.querySelector("h1,h2,p") || document.body, bt = document.querySelector("a,button") || document.body;
        const inp = document.querySelector("input"), us = getComputedStyle(document.body).userSelect;
        return { us, copy: ev("copy", txt), menu: ev("contextmenu", txt), sel: ev("selectstart", txt), btn: ev("contextmenu", bt), inp: inp ? !ev("selectstart", inp) && getComputedStyle(inp).userSelect !== "none" : true };
      });
      const ok = r.us === "none" && r.copy && r.menu && r.sel && r.btn && r.inp;
      if (!ok) copia.push(`${u}: ${JSON.stringify(r)}`);
    } catch (e) { copia.push(`${u}: ${e.message}`) }
    await q.context().close();
  }
  add(G, "Sem copiar, selecionar texto ou menu de toque longo (textos e botões), em todas as páginas", !copia.length, copia.join("; "));
  const emIframe = async (sandbox, alvo) => {
    const q = await novaPagina(b);
    try {
      await q.goto(BASE + "robots.txt");
      await q.evaluate(([u, sb]) => { const f = document.createElement("iframe"); if (sb !== null) f.setAttribute("sandbox", sb); f.src = u; f.style.cssText = "width:600px;height:600px"; document.body.appendChild(f) }, [BASE + alvo, sandbox]);
      await sleep(2000);
      const topo = q.url(), fr = q.frames().find(f => f !== q.mainFrame());
      let disp = "sem frame";
      if (fr) disp = await fr.evaluate(() => getComputedStyle(document.documentElement).display).catch(e => "erro: " + e.message.slice(0, 80));
      return { topo, disp };
    } finally { await q.context().close() }
  };
  const ifs = [];
  for (const alvo of ["?n=if#computacao", "termos.html", "cursos/geologia.html"]) {
    const r0 = await emIframe(null, alvo);
    ifs.push([`${alvo} em iframe comum`, r0.topo.startsWith(BASE + alvo.split("#")[0]) || r0.disp === "none", `janela de cima: ${r0.topo}; página: ${r0.disp}`]);
    for (const sb of ["", "allow-scripts", "allow-scripts allow-forms"]) {
      const r = await emIframe(sb, alvo);
      // sandbox="" desliga o JavaScript: a página aparece (como para quem usa sem JS), mas fica inerte; com scripts, fica oculta
      ifs.push([`${alvo} em iframe sandbox="${sb}"`, (sb === "" || r.disp === "none") && r.topo.endsWith("robots.txt"), `janela de cima: ${r.topo}; página: ${r.disp}`]);
    }
  }
  add(G, "Outro site não consegue exibir a página num iframe (comum ou sandbox)", ifs.every(x => x[1]),
    ifs.filter(x => !x[1]).map(x => `${x[0]}: ${x[2]}`).join("; "));
  // 4b) script injetado na página não roda (CSP sem 'unsafe-inline')
  {
    const q = await novaPagina(b);
    await q.goto(BASE + "?n=inj#computacao"); await sleep(400);
    const r = await q.evaluate(async () => {
      window.__inj = 0;
      document.body.insertAdjacentHTML("beforeend", '<img src="data:," onload="window.__inj++"><img src="x:" onerror="window.__inj++"><a id="__l" href="javascript:window.__inj++">x</a>');
      const s = document.createElement("script"); s.textContent = "window.__inj++"; document.body.appendChild(s);
      document.getElementById("__l").click();
      await new Promise(r => setTimeout(r, 500));
      return window.__inj;
    });
    add(G, "Script ou atributo on...= injetado na página é bloqueado pela CSP", r === 0, `${r} trecho(s) injetado(s) rodaram`);
    await q.context().close();
  }
  await p.context().close();

  // 5) varredura estática
  const html = ["index.html", "privacidade.html", "termos.html", ...fs.readdirSync(path.join(RAIZ, "cursos")).map(f => "cursos/" + f)];
  const blank = [], ext = [], segredo = [];
  for (const f of html) {
    const h = fs.readFileSync(path.join(RAIZ, f), "utf8");
    for (const m of h.matchAll(/<a\b[^>]*target="_blank"[^>]*>/g)) if (!/rel="[^"]*noopener/.test(m[0])) blank.push(`${f}: ${m[0].slice(0, 80)}`);
    for (const m of h.matchAll(/<script\b[^>]*src="(https?:)?\/\/[^"]+"/g)) ext.push(`${f}: ${m[0]}`);
  }
  for (const f of fs.readdirSync(RAIZ).concat(fs.readdirSync(path.join(RAIZ, "tools")).map(x => "tools/" + x))) {
    const p_ = path.join(RAIZ, f); if (!fs.statSync(p_).isFile() || /\.(png|webp|ico)$/.test(f) || f === "tools/testar_site.js") continue;
    const t = fs.readFileSync(p_, "utf8");
    if (/(ghp_[A-Za-z0-9]{20,}|github_pat_|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|api[_-]?key\s*[:=]\s*["'][A-Za-z0-9]{16,})/i.test(t)) segredo.push(f);
  }
  add(G, "Links que abrem nova aba usam rel=\"noopener\"", !blank.length, blank.join("; "));
  add(G, "Nenhum script carregado de outro site", !ext.length, ext.join("; "));
  add(G, "Nenhuma senha, token ou chave no repositório", !segredo.length, segredo.join(", "));
  const csp = (SRC.match(/Content-Security-Policy" content="([^"]+)"/) || [])[1] || "";
  add(G, "CSP bloqueia conexões e scripts de fora", /connect-src 'self'/.test(csp) && /script-src 'self' /.test(csp) && /object-src 'none'/.test(csp) && /base-uri 'none'/.test(csp) && /frame-src 'none'/.test(csp), csp);
  // cada página: sem 'unsafe-inline' em script-src e com o hash de todo <script> embutido (tools/csp.py)
  const cspRuim = [];
  for (const f of html) {
    const h = fs.readFileSync(path.join(RAIZ, f), "utf8");
    const src = ((h.match(/Content-Security-Policy" content="[^"]*?script-src ([^;"]*)/) || [])[1] || "").split(/\s+/);
    if (!src.length || src.includes("'unsafe-inline'") || src.includes("'unsafe-eval'")) { cspRuim.push(`${f}: script-src ${src.join(" ")}`); continue }
    for (const m of h.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/gi)) {
      if (/src=|application\/ld\+json/.test(m[1])) continue;
      const hs = "'sha256-" + require("crypto").createHash("sha256").update(m[2], "utf8").digest("base64") + "'";
      if (!src.includes(hs)) { cspRuim.push(`${f}: script sem hash na CSP (rode python3 tools/csp.py)`); break }
    }
  }
  add(G, "CSP sem 'unsafe-inline' para scripts; todos os scripts embutidos têm hash", !cspRuim.length, cspRuim.slice(0, 6).join("; "));

  // 6) service worker
  const sw = fs.readFileSync(path.join(RAIZ, "sw.js"), "utf8");
  const guardaErro = !/res\.ok/.test(sw);
  add(G, "App offline não guarda páginas de erro (404/500) no cache", !guardaErro,
    guardaErro ? "sw.js guarda qualquer resposta no cache, até erro 404 ou 500, e para imagens/arquivos usa o cache primeiro. Uma falha passageira do GitHub Pages pode ficar presa no aparelho do usuário até a próxima versão do cache. Correção: só guardar quando res.ok." : "",
    guardaErro ? "aviso" : "ok");
}

async function testarOffline(b) {
  const G = "App offline (service worker)";
  const ctx = await b.newContext();
  await ctx.route(/fonts\.(googleapis|gstatic)\.com|goatcounter/, r => r.fulfill({ status: 200, body: "" }));
  const p = await ctx.newPage();
  await p.goto(BASE + "#computacao");
  const sw = await p.evaluate(async () => { if (!navigator.serviceWorker) return "sem suporte"; const r = await navigator.serviceWorker.ready; return r.active ? "ativo" : "inativo" }).catch(e => e.message);
  add(G, "Service worker instala e fica ativo", sw === "ativo", sw);
  await p.reload(); await esperaSug(p).catch(() => { });
  const pag = fs.readdirSync(path.join(RAIZ, "cursos")).find(f => f !== "index.html");
  await p.goto(BASE + "cursos/" + pag); await sleep(500);
  await ctx.setOffline(true);
  await p.goto(BASE + "#computacao").catch(() => { }); await sleep(1500);
  const r1 = await p.evaluate(() => ({ mapa: document.querySelectorAll("#board .c").length, sug: !!document.querySelector("#sgr .sgg") })).catch(() => ({ mapa: 0 }));
  add(G, "Sem internet, o mapa abre (não outra página guardada no lugar)", r1.mapa > 0, JSON.stringify(r1));
  add(G, "Sem internet, a sugestão de grade usa as turmas guardadas", !!r1.sug, JSON.stringify(r1));
  await p.goto(BASE + "cursos/" + pag).catch(() => { }); await sleep(800);
  const r2 = await p.evaluate(() => location.pathname + " | " + document.title).catch(e => e.message);
  add(G, "Sem internet, a página de curso já visitada abre", /cursos\//.test(r2) && !/Mapa de pré-requisitos dos cursos/.test(r2), r2);
  await ctx.close();
}

// --------------------------------------------------------------- relatório --
function relatorio(t0) {
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const tot = { ok: R.filter(r => r.nivel === "ok").length, aviso: R.filter(r => r.nivel === "aviso").length, erro: R.filter(r => r.nivel === "erro").length };
  const grupos = [...new Set(R.map(r => r.grupo))];
  const quando = new Date().toLocaleString("pt-BR", { timeZone: "America/Sao_Paulo" });
  const ICON = { ok: "✓", aviso: "!", erro: "✕" };
  const html = `<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Testes · Grade UFSC</title>
<style>:root{color-scheme:light dark;--bg:light-dark(#f6f7f9,#000);--card:light-dark(#fff,#131418);--ink:light-dark(#0d0e12,#f4f5f7);--mute:light-dark(#5f6470,#8b8f99);--line:light-dark(#e1e4e9,#1d1f24);--ok:light-dark(#16a34a,#22c55e);--warn:light-dark(#b45309,#f5c542);--bad:light-dark(#dc2626,#f05252)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 Inter,system-ui,sans-serif}.w{max-width:980px;margin:0 auto;padding:28px 18px 60px}
h1{font-size:28px;margin:0 0 4px;letter-spacing:-.03em}.sub{color:var(--mute);margin:0 0 20px}
.tot{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:24px}.tot div{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px}.tot b{display:block;font-size:28px;line-height:1.1}.tot span{color:var(--mute);font-size:13px}
.tot .o b{color:var(--ok)}.tot .a b{color:var(--warn)}.tot .e b{color:var(--bad)}
h2{font-size:17px;margin:26px 0 8px}ul{list-style:none;margin:0;padding:0;border:1px solid var(--line);border-radius:14px;overflow:hidden;background:var(--card)}
li{display:grid;grid-template-columns:26px 1fr;gap:4px 10px;padding:10px 14px;border-top:1px solid var(--line)}li:first-child{border-top:0}
li i{font-style:normal;font-weight:800;display:grid;place-items:center;width:22px;height:22px;border-radius:7px;color:#fff;font-size:13px}
li.ok i{background:var(--ok)}li.aviso i{background:var(--warn)}li.erro i{background:var(--bad)}
li p{grid-column:2;margin:0;color:var(--mute);font-size:13px;white-space:pre-wrap;word-break:break-word}</style></head>
<body><div class="w"><h1>Relatório de testes · Grade UFSC</h1><p class="sub">${esc(quando)} · ${esc(BASE)} · ${((Date.now() - t0) / 1000).toFixed(0)} s · oferta ${esc(OF.sem)}</p>
<div class="tot"><div class="o"><b>${tot.ok}</b><span>passaram</span></div><div class="a"><b>${tot.aviso}</b><span>avisos (não quebram, mas vale olhar)</span></div><div class="e"><b>${tot.erro}</b><span>falharam</span></div></div>
${grupos.map(g => `<h2>${esc(g)}</h2><ul>${R.filter(r => r.grupo === g).map(r => `<li class="${r.nivel}"><i>${ICON[r.nivel]}</i><span>${esc(r.nome)}</span>${r.detalhe ? `<p>${esc(r.detalhe)}</p>` : ""}</li>`).join("")}</ul>`).join("")}
</div></body></html>`;
  fs.mkdirSync(SAIDA, { recursive: true });
  fs.writeFileSync(path.join(SAIDA, "relatorio-testes.html"), html);
  fs.writeFileSync(path.join(SAIDA, "relatorio-testes.json"), JSON.stringify({ quando, base: BASE, total: tot, resultados: R }, null, 1));
  return tot;
}

(async () => {
  const t0 = Date.now();
  testarDados(); testarOferta();
  const b = await chromium.launch();
  try {
    for (const [nome, f] of [["cursos", testarCursos], ["sugestão", testarSugestao], ["interações", testarInteracoes], ["segurança", testarSeguranca], ["offline", testarOffline]]) {
      try { await f(b) } catch (e) { add("Execução dos testes", `Bloco "${nome}" parou com erro`, false, e.stack || e.message) }
    }
  } finally { await b.close() }
  const tot = relatorio(t0);
  for (const r of R) if (r.nivel !== "ok") console.log(`[${r.nivel}] ${r.grupo} · ${r.nome}${r.detalhe ? "\n    " + r.detalhe.slice(0, 600) : ""}`);
  console.log(`\n${tot.ok} ok, ${tot.aviso} avisos, ${tot.erro} falhas · relatório em ${path.join(SAIDA, "relatorio-testes.html")}`);
  process.exit(tot.erro ? 1 : 0);
})();
