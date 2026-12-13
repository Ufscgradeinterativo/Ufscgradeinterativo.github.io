# Notas para o próximo agente

Leia isto antes de abrir o código. Resume o que é o projeto, onde fica cada coisa e onde paramos.
Atualize a seção "Onde paramos" ao terminar uma tarefa.

O dono do projeto escreve em português e prefere respostas simples e diretas, em português.
Antes de mudar o site publicado, ele quer ver uma prévia (imagem, página de teste ou PR).

## O que é

**Grade UFSC** (https://ufscgradeinterativo.github.io): mapa interativo dos currículos de 94 cursos de graduação da UFSC (90 em Florianópolis e 4 em Curitibanos; 98 currículos),
com pré-requisitos, progresso do aluno e sugestão de grade de horários para o próximo semestre.
Site estático no GitHub Pages: o que entra no `main` vai para o ar em 1–2 minutos (workflow "pages build and deployment").
Este arquivo, o README e tudo no repositório ficam públicos no site.

## Mapa dos arquivos

| Arquivo | O que tem |
|---|---|
| `index.html` | O app inteiro (≈650 KB): CSS, HTML e JS num arquivo só. Os dados dos cursos ficam no próprio JS. |
| `oferta/turmas.json`, `oferta/turmas-CBS.json` | Turmas do semestre (Florianópolis; Curitibanos) usadas pela sugestão de grade. Gerados por script. |
| `sw.js` | Service worker (PWA offline). Ao mudar arquivos do "shell", suba a versão em `CACHE`. |
| `cursos/*.html`, `sitemap.xml`, `robots.txt` | Páginas de SEO, uma por curso. Geradas por `tools/gerar_paginas.py`. Não editar à mão. |
| `privacidade.html`, `termos.html` | Gerados por `tools/gerar_legal.py`. |
| `tools/baixar_oferta.py` | Baixa a oferta de turmas de cada campus do site e grava `oferta/turmas*.json`. |
| `tools/cagr_turmas.py` | Leitor do Cadastro de Turmas do CAGR (fonte reserva do script acima). |
| `tools/rodape.py` | Rodapé comum das páginas geradas. |
| `tools/csp.py` | Recalcula os hashes dos scripts na CSP de todas as páginas. |
| `LICENSE` | Todos os direitos reservados (de acordo com os Termos de Uso). |
| `tools/testar_site.js` | Bateria de testes (ver "Como testar"). |

Os scripts de `tools/` que leem o `index.html` precisam do Node.js (executam o trecho de dados com `node`).

## Como o `index.html` funciona (sem precisar ler tudo)

- **Dados:** do `const P1=` até a linha de `Object.assign(C,{...})`. `C[chave]` = curso, com
  `nome`, `cur` ("currículo 20071"), `total` (h/a), `key` (chave do localStorage), `slug` (usado no `#` da URL),
  `D` = lista de disciplinas `[código, nome, h/a, fase, pré-requisitos, h/a mínima]`.
  Pré-requisito pode ser um código ou uma lista (alternativa "A ou B").
  Códigos que começam com `OPT`, `PROJ`, `ESC` (vagas de optativa/escolha) e `POOL` (carga de optativas) são especiais.
- **Estado do aluno:** `S = {s:{}, o:{}, p:{}, e:{}}`, salvo em `localStorage[C[K].key]`.
  `S.s[código]` = `ap` aprovada, `va` validada, `cu` cursando, `rp` reprovada.
- **Funções úteis (escopo do bloco principal, não são globais):** `st(c)` status, `avail(c)` disponível,
  `missing(c)` pré-requisitos faltando, `hours()` h/a aprovadas, `getDesc(c)` quantas ela trava,
  `getH(c)` tamanho da cadeia até o fim do curso, `render()` redesenha, `K` curso atual.
- **Outras chaves do localStorage:** `grade-curso`, `grade-tema`, `grade-fase-<key>`, `grade-sug` (opções da sugestão).
- **Validação:** `limpaS()` filtra o progresso salvo e o backup colado (só status `ap/va/cu/rp`, códigos simples, textos limitados).
  Todo texto de dado que vai para `innerHTML` deve passar por `escH()`.
- **CSP** no `<head>`: `connect-src 'self'` (só lê arquivos do próprio site). Não liberar sites de fora sem pedir.
  `script-src` **não tem `'unsafe-inline'`**: cada `<script>` embutido roda só se o hash dele estiver na CSP.
  **Depois de editar qualquer `<script>` embutido, rode `python3 tools/csp.py`** (os geradores já chamam sozinhos).
  `python3 tools/csp.py --checar` confere. Atributos `onclick="..."` e links `javascript:` não funcionam: use `addEventListener`.
- **Proteções:** o site só roda no endereço oficial e em `localhost`/`127.0.0.1` (para testes).
  Sem copiar/selecionar/menu de toque longo em todas as páginas (CSS `user-select:none` + bloqueio de copy/contextmenu/selectstart;
  campos de texto ficam livres). O botão "Copiar" do backup do progresso continua funcionando de propósito.
  Contra iframe: toda página começa oculta (`<style id="acj">html{display:none}`) e o primeiro script remove esse estilo
  só se `window.top===window.self`. Funciona até com `iframe sandbox`. Um `<noscript>` mostra a página para quem está
  sem JavaScript (num iframe sandbox sem scripts ela aparece, mas fica inerte: nada de clique pode ser sequestrado).

## Sugestão de grade (seção "Próximo passo", `#sugestao`)

Feita em dez/2026 (PRs #21 e #22). O código fica no fim do bloco `<script>` principal, comentado com "Sugestão de grade".

- Lê `oferta/turmas.json` com `fetch` e usa as marcações do mapa.
- **Disciplinas candidatas:** obrigatórias não aprovadas, com pré-requisitos cumpridos e a h/a mínima atingida.
  Por padrão, as marcadas como "cursando" contam como aprovadas (opção do usuário).
- **Prioridade (para formar mais rápido):** `getH` (maior cadeia até o fim), depois `getDesc` (trava mais), depois fase menor.
- **Turmas:** primeiro as do curso do aluno (mapa `cursos` do JSON: chave do site → códigos de curso no CAGR).
  Turmas "Reservada Curso" de outro curso ficam de fora.
- **Turno:** Integral (qualquer horário), Só manhã (07:30–11:50), Só tarde (13:30–18:00), Só noite (18:30–22:00).
  Não há opção de sábado (pedido do dono). Se uma turma tiver sábado, a coluna aparece sozinha.
- **Busca:** backtracking por até 8 combinações sem choque. Se não couber a quantidade pedida, mostra o máximo que couber e avisa.
- **Fora da sugestão:** optativas e disciplinas de escolha (não temos os pré-requisitos delas). O site avisa e indica o MatrUFSC.

### Formato de `oferta/turmas.json`

```
{"sem":"20271","campus":"FLO","extraido":"07/12/26 - 18:54","fonte":"matrufsc",
 "cursos":{"computacao":[208],...},
 "d":{"INE5408":[["03208A",vagas,ocupadas,pedidos_sem_vaga,["3.1510-3 / CTC-CTC202",...],["Professor"],208,null],...]}}
```

Horário `"3.1510-3 / CTC-CTC202"` = dia 3 (terça; 2 = segunda … 7 = sábado), início 15:10, 3 aulas seguidas, sala.
O id da turma também traz o curso: `03208A` = 3ª fase, curso 208.
Antes da matrícula, `ocupadas` vem 0 (as vagas mostradas são as ofertadas).

### Atualizar a oferta

```
python3 tools/baixar_oferta.py                  # semestre mais novo publicado no MatrUFSC
python3 tools/baixar_oferta.py --semestre 20272
python3 tools/baixar_oferta.py --fonte cagr --semestre 20272   # direto do CAGR, se o MatrUFSC sair do ar
```

Depois, commitar `oferta/turmas.json`. O site não depende do MatrUFSC no ar: só da cópia no repositório.
O dono pediu para **não depender do MatrUFSC**: o JSON dele é só a fonte de download, nunca lido pelo site.
Fonte original dos dados: https://matrufsc.github.io/data/index.json e `/data/<ano>/<semestre>-<campus>.json`.
Se aparecer curso novo no site, inclua o código dele no CAGR em `CURSOS` dentro de `tools/baixar_oferta.py`
(o script avisa quando falta algum).

## Como testar

**Bateria completa:** com o site servido em `127.0.0.1:8765`, rode `node tools/testar_site.js <pasta>`.
Gera `relatorio-testes.html` (página com o resultado) e `.json`. Sai com erro se algo falhar.
Rode antes de abrir PR. Ao mudar regras da sugestão de grade, ajuste `testarSugestao` no mesmo arquivo.

Para testes manuais:

1. Servir o repositório: `python3 -m http.server 8765 --bind 127.0.0.1` (em segundo plano).
2. Playwright (já instalado): abrir `http://127.0.0.1:8765/?n=1#<slug>` (mude o `?n=` a cada vez). O `#slug` manda no curso aberto,
   mas **trocar só o `#` com a página aberta não troca o curso**: o site bloqueia de propósito (proteção "Voltar não deve trocar o curso")
   (ex.: `#computacao`, `#civil`, `#direito-noturno`, `#sistemas-de-informacao`).
3. Para simular um aluno, gravar `localStorage.setItem("<key do curso>", JSON.stringify({s:{"MTM3110":"ap",...},o:{},p:{},e:{}}))`
   e recarregar. Ex.: a key de Ciências da Computação é `computacao-ufsc-20071`.
   `C` não é global: não dá para ler pelo console do Playwright; pegue a key no `index.html`.
4. Conferir celular (`devices['iPhone 13']`) e tema escuro (`colorScheme:'dark'`).
   Num print de elemento muito alto, o aviso flutuante (`.toast`) pode aparecer por cima: é só do print.

## Ambiente das sessões na nuvem

- Rede: ambiente pessoal "ufscgradeinterativo" libera só `matrufsc.github.io` (mais registros de pacotes).
  O CAGR (`cagr.sistemas.ufsc.br`) e o próprio site publicado estão bloqueados, então a opção `--fonte cagr` nunca foi
  testada contra o CAGR de verdade (só com uma página de exemplo).
- Git: trabalhar no branch da sessão e abrir PR para o `main`. Force push foi bloqueado pelas regras da sessão.
  Se o PR anterior já foi mergeado, abra um PR novo do mesmo branch: ele mostra só os commits que faltam.

## Onde paramos (13/12/2026)

- **No ar:** sugestão de grade com a oferta real de 2027/1 (PRs #21 e #22) e as correções da bateria de testes (PR #23, mergeado):
  Geologia sem a DGL7180 duplicada, curso salvo inválido, progresso salvo adulterado (self-XSS), escolhas da sugestão, app offline.
- **PR #24 (mergeado em 08/12/2026, deploy ok):** licença "todos os direitos reservados" (`LICENSE`), Termos e Privacidade atualizados
  (sugestão de grade, oferta de turmas com crédito ao MatrUFSC, preferências da sugestão no localStorage, data 08/12/2026),
  proteção contra iframe que funciona até com sandbox e CSP sem `'unsafe-inline'` (hashes por `tools/csp.py`).
  Testes: 61 ok, 0 falhas, 2 avisos. Cache do app offline subiu para `grade-ufsc-v16`.
- **PR #25 (mergeado):** bloqueio de cópia/seleção também nas páginas de curso, Termos e Privacidade (o mapa já tinha). Cache v17.
- **Letras Italiano – Bacharelado e Licenciatura (currículo 20191, PR #26 mergeado em 09/12/2026, deploy ok):** chaves `letras-italiano-bac`/`-lic`, cursos 473/474 (+472) no CAGR.
  Os PDFs misturam a versão antiga e a nova (Portaria 146/2026/PROGRAD, vale a partir de 2027/1). O site usa só a nova:
  LLE858x no lugar de LLE859x, LLE853x no lugar de LLE852x, LLE8505–8508 no lugar de LLE8595/8596/8517.
  Pré-requisitos do PDF que ainda citam códigos antigos foram trocados pelos equivalentes novos (cada troca tem um aviso em `notes`).
  TCC do Bacharelado (LLE8562) com 144 h/a (o PDF lista 72, mas o resumo conta 144); Licenciatura sem a vaga de optativa de 36 h/a (regra de 2027/1).
  Oferta atualizada (08/12/26 17:58). Cache v18. Testes: 62 ok, 2 avisos.
- **Convite para instalar o app (PR #27, mergeado em 09/12/2026, deploy ok):** cartão `#inst` no rodapé da tela, 2,5 s depois de abrir o site pelo navegador, a cada visita.
  Android/Chrome/Edge: usa o evento `beforeinstallprompt` (botão "Instalar" abre o pedido do navegador).
  iPhone/iPad: não existe esse evento, então mostra a instrução "Compartilhar → Adicionar à Tela de Início".
  Não aparece no app instalado (`display-mode: standalone`), nem em navegadores sem suporte (Firefox, Safari no Mac).
  Some enquanto o painel da disciplina, a barra de marcação ou o seletor de curso estão abertos. Nada é salvo: o × vale só para aquela visita.
  Script separado antes do registro do service worker. Cache v19 (v20 com a seção Compartilhe).
- **Seção "Compartilhe" (PR #28, mergeado em 09/12/2026, deploy ok):** `#compartilhe`, antes do Contato. Mostra o link `ufscgradeinterativo.github.io`,
  um cartão "Enviar pelo WhatsApp" (`wa.me/?text=` com mensagem pronta e o link) e um botão `#shbt`:
  no celular abre o menu de compartilhar do sistema (`navigator.share`); no computador copia o link (`navigator.clipboard`).
- **Oferta 2027/1 de 10/12/26 22:15 (PR #29):** o CAGR bloqueou as turmas da 1ª fase ("Bloqueada (inativa)", reservadas aos calouros, que entram já matriculados).
  O script tira turmas bloqueadas, então aluno sem nada marcado fica sem sugestão em 8 cursos (antropologia, medicina, odontologia, letras-*-bac).
  Nesse caso o site agora explica que as turmas da 1ª fase são dos calouros, e o aviso separa as disciplinas da 1ª fase sem turma. Cache v21.
  Outras mudanças da oferta: vagas menores em MTM3120/3121/3131, 8 turmas com horário novo (DAS5102, DAS5307, EEL7061, HST8427, HST8457). Testes: 63 ok, 2 avisos.
- **Engenharia Mecânica currículo 2025.1 (PR #30):** chave `mecanica-2025`, slug `mecanica-20251`, key `mecanica-ufsc-20251`, curso 203 no CAGR.
  O currículo antigo continua (`mecanica`). Os dois têm o mesmo nome e `"grupo":"mecanica"` com `"rot":"2006.1"`/`"2025.1"`:
  na lista de cursos aparecem como um item só ("2 currículos"), e dentro do curso há os botões "Seu currículo" (`#cvsw`).
  A lista abre o último currículo escolhido (`grade-cur-<grupo>` no localStorage) ou o mais novo. Serve para outros cursos: basta usar `grupo`/`rot`.
  Nas páginas de SEO cada currículo tem a sua (nome + "(currículo X)"); o antigo mantém `cursos/engenharia-mecanica.html` (mapa `fixa` em `tools/gerar_paginas.py`).
  Optativas: vaga `POOL1` de 288 h/a; extensão: vaga `EXT` de 432 h/a (EMC7000) + EMC5500 (36 h/a). Total 4608 h/a confere com o PDF. Cache v23.
- **Aviso "Em breve: avaliação de professores" (PR #31):** cartão `#anu` abaixo do nome do curso, em toda visita (site e app). O × fecha só naquela visita (nada salvo).
  Botão `#anubt`: no celular abre o compartilhar do sistema (`navigator.share`), no computador copia o link. Cache v24.
  A avaliação ainda não existe: o dono decidiu esperar (risco legal de notas com nome de professor; ver conversa de 11–12/12/2026).
  Se for fazer: sem comentários escritos, sem ranking de "melhores/piores", média só com 5+ avaliações, Forms com 1 resposta por conta, canal de remoção.
- **Contagem "Abriu pelo app" (PR #32):** no script do GoatCounter do `index.html`, quando o site abre como app instalado
  (`display-mode: standalone` ou `navigator.standalone`), manda também um evento `app-aberto` ("Abriu pelo app").
  No painel do GoatCounter, os visitantes únicos desse evento mostram quantas pessoas usam o app (inclui iPhone). Só conta a partir de 12/12/2026.
  Privacidade atualizada (data 12/12/2026). Cache v25.
- **Campus Curitibanos (PR #33):** botões de campus na lista de cursos (`#camps`; só aparecem campi que têm curso; com busca, procura em todos).
  Cursos com `"campus":"CBS"`: `agronomia-cbs` (2021.2) e `agronomia-cbs-2014`, `florestal` (2021.1) e `florestal-2014`, `medicina-cbs` (2025.1),
  `veterinaria` (2023.1) e `veterinaria-2012`. Cabeçalho "UFSC · Campus Curitibanos", botão do curso "Agronomia · Curitibanos".
  Oferta em `oferta/turmas-CBS.json` (o site carrega a do campus do curso). Currículos antigos têm `eq` (código antigo → equivalente novo com turma),
  usado pela sugestão. Lidos dos PDFs do CAGR com um leitor próprio (não está no repositório): quando o PDF lista a versão antiga e a nova da mesma
  disciplina, ficou a que tem turma em 2027/1. Medicina: trilha atual (Sequencial 288 h/a + Internato 1062 h/a; soma fecha com 8676).
  Ficaram de fora Agronomia 2012.2 e Florestal 2012.2 (prazo máximo de conclusão já passou). Somas diferentes do PDF (banner no curso):
  agronomia-cbs +126 (3 disciplinas da 10ª fase), agronomia-cbs-2014 +54, veterinaria-2012 +72; veterinaria +18 (sem banner).
  Revisão: listas "todas as disciplinas até a fase N" cortadas no PDF foram completadas (CNS7134, BSU7402, BSU7227); Vet 2012.2 lista
  ABF7508, CBA7223, ABF7501 e BSU7172 em duas fases (ficou a primeira); Florestal 2014.1: ABF7105 na 3ª e CBA7209 na 6ª. Cache v26. Testes: 67 ok, 2 avisos.
- **Outros campi "em breve" (PR #34):** os botões de campus mostram os 5 campi (`CAMPI`); Joinville, Blumenau e Araranguá têm a etiqueta "em breve"
  (`campTem(c)` = campus tem algum curso). Ao escolher um deles, a lista mostra o cartão `.cbreve` (ilustração SVG + "Os cursos do Campus X estão chegando").
  Quando os cursos chegarem, basta incluir com `"campus":"JOI"` etc. que a etiqueta e o aviso somem sozinhos. Cache v27.
- **Prioridades e lista da sugestão mais curtas (PR #35):** no celular, "Disciplinas que mais travam o curso" mostra 4 (antes 6; computador continua 6),
  texto "CNS7112 · 1ª fase · 6 sem. até o fim" numa linha e etiqueta "Falta pré-req.". Na lista da sugestão: vagas ao lado do nome, sem "trava N disciplinas"
  (já está nas Prioridades), horários na mesma linha separados por "·" e sala sem o prefixo do centro ("CBS-CC1104" → "CC1104"; a grade continua com a sala inteira).
  O teste da sugestão lê os horários separados por quebra de linha ou " · ". Cache v28.
- **Divulgação:** artes (2 stories com prints reais do site e 1 quadrada para WhatsApp) refeitas em 10/12/2026; ficaram só na pasta temporária, não no repositório.
- **Avisos que ficaram (decisão do dono):** trocar o `#curso` com o site aberto não troca o curso (efeito da proteção do botão voltar);
  pré-requisitos na mesma fase em fono (FON7307), geologia (MTM3101, DGL7519) e quimica-bac (QMC5511), conferir com o PDF.

## Para resolver no próximo dia (em ordem)

1. **Conferir o site no ar** depois do PR #24 (a sessão na nuvem não acessa o site publicado): mapa, páginas de curso, Termos e Privacidade abrindo normalmente.
2. **Decidir: trocar o curso pelo `#` com o site aberto.** Hoje não troca (proteção do botão voltar).
   Proposta: deixar trocar quando a pessoa digita/clica um link `#curso`, e continuar bloqueando só o botão voltar.
3. **Conferir dados no PDF do currículo (CAGR):**
   - Geologia: existe um segundo estágio? (DGL7181 "Estágio Supervisionado" aparece na oferta de 2027/1.)
   - Pré-requisitos na mesma fase: fono FON7307 → FON7808; geologia MTM3101 → MTM3100 e DGL7519 → DGL7518; quimica-bac QMC5511 → QMC5239.
   - Total de horas declarado diferente da soma das disciplinas: eletronica, artes-cenicas, cta, direito/direito-noturno, geologia, ri.
4. **Atualizar a oferta perto da matrícula de 2027/1:** `python3 tools/baixar_oferta.py`, rodar os testes e abrir PR.
5. **Artes de divulgação:** estão só na pasta temporária da sessão; se forem úteis de novo, refazer ou guardar fora do site.
6. **Outros campi:** Joinville, Blumenau e Araranguá (o dono vai mandar os PDFs). Basta `"campus":"JOI"` etc., códigos em `CURSOS` e `python3 tools/baixar_oferta.py`.
7. **Ideias para depois:** optativas na sugestão (precisa dos pré-requisitos delas); testar `--fonte cagr` num computador
   com acesso ao CAGR.
