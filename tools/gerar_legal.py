#!/usr/bin/env python3
"""Gera privacidade.html e termos.html. Uso: python3 tools/gerar_legal.py"""
import os, re
import rodape, csp
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://ufscgradeinterativo.github.io/"
VIG = "27 de novembro de 2026"
ATU = "12 de dezembro de 2026"

CSS = """:root{color-scheme:light dark;--bg:light-dark(#f6f7f9,#000);--panel:light-dark(#fff,#0c0d10);--soft:light-dark(#eceef2,#16171c);--ink:light-dark(#0d0e12,#f4f5f7);--txt:light-dark(#2b2f38,#c9ced8);--mute:light-dark(#5f6470,#8b8f99);--line:light-dark(#e1e4e9,#1d1f24);--line2:light-dark(#c4c9d2,#2f3138);--ufsc:light-dark(#0855a1,#3d8fe0);--av:light-dark(#2563eb,#4d8dff)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.7 Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
a{color:var(--av)}.in{max-width:1100px;margin:0 auto;padding:0 max(4vw,16px)}
.bar{height:4px;background:linear-gradient(90deg,#0855a1 0 33.3%,#1fa855 33.3% 66.6%,#f5c542 66.6%)}
header.top{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--panel) 92%,transparent);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
header.top .in{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:64px}
.brand{display:flex;align-items:center;gap:10px;color:var(--ink);text-decoration:none;font-weight:800;font-size:18px;letter-spacing:-.03em}.brand img{border-radius:10px}.brand em{font-style:normal;color:var(--ufsc)}
.back{display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:0 16px;border-radius:99px;border:1px solid var(--line2);color:var(--ink);text-decoration:none;font-weight:700;font-size:14px}
.hero{padding:36px 0 26px;border-bottom:1px solid var(--line)}
.eyebrow{margin:0 0 8px;font-size:12px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--mute)}
h1{font-size:clamp(30px,5vw,46px);line-height:1.08;letter-spacing:-.04em;margin:0 0 12px}
.lead{color:var(--mute);margin:0;max-width:720px;font-size:17px}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0;padding:0;list-style:none}.meta li{padding:6px 12px;border-radius:99px;background:var(--panel);border:1px solid var(--line);font-size:13px;color:var(--mute)}.meta b{color:var(--ink)}
.tabs{display:flex;gap:6px;margin:20px 0 0}.tabs a{padding:9px 16px;border-radius:99px;border:1px solid var(--line2);color:var(--ink);text-decoration:none;font-weight:700;font-size:14px}.tabs a[aria-current]{background:var(--ink);border-color:var(--ink);color:var(--bg)}
.wrapg{display:grid;grid-template-columns:240px minmax(0,1fr);gap:48px;padding:32px 0 20px}
@media(max-width:860px){.wrapg{grid-template-columns:1fr;gap:20px}}
.toc{position:sticky;top:84px;align-self:start;font-size:14px}
.toc p{margin:0 0 8px;font-size:11.5px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--mute)}
.toc ol{margin:0;padding:0;list-style:none;counter-reset:t;border-left:1px solid var(--line)}
.toc li{counter-increment:t}.toc a{display:block;padding:6px 0 6px 14px;margin-left:-1px;border-left:2px solid transparent;color:var(--mute);text-decoration:none;line-height:1.35}
.toc a::before{content:counter(t) ". ";font-weight:700}.toc a:hover{color:var(--ink);border-left-color:var(--ink)}
@media(max-width:860px){.toc{position:static;padding:14px 16px;border-radius:16px;background:var(--panel);border:1px solid var(--line)}.toc ol{columns:2;column-gap:16px;border:0}.toc a{padding:4px 0;border:0}}
@media(max-width:480px){.toc ol{columns:1}}
.summary{margin:0 0 30px;padding:18px 20px;border-radius:18px;background:var(--panel);border:1px solid var(--line)}
.summary h2{margin:0 0 10px;font-size:16px;letter-spacing:-.01em;border:0;padding:0}
.summary ul{margin:0;padding:0;list-style:none;display:grid;gap:10px}
.summary li{display:grid;grid-template-columns:22px 1fr;gap:10px;color:var(--txt);line-height:1.5;font-size:15px}
.summary li::before{content:"";width:22px;height:22px;border-radius:99px;background:color-mix(in srgb,#16a34a 18%,transparent) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2316a34a' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M20 6 9 17l-5-5'/%3E%3C/svg%3E") center/13px no-repeat}
article section{padding:22px 0 8px;border-top:1px solid var(--line);scroll-margin-top:80px;counter-increment:s}
article{counter-reset:s}
article h2{display:flex;gap:12px;align-items:baseline;font-size:21px;letter-spacing:-.02em;margin:0 0 10px}
article h2::before{content:counter(s);flex:none;display:inline-grid;place-items:center;width:30px;height:30px;border-radius:10px;background:var(--soft);border:1px solid var(--line2);font-size:14px;color:var(--ink)}
article h3{font-size:16px;margin:16px 0 4px}
article p,article li{color:var(--txt)}
article p,article li,.lead{text-align:justify;hyphens:auto;-webkit-hyphens:auto;text-wrap:pretty}article ul{padding-left:20px}article li{margin:5px 0}
.note{margin:14px 0;padding:12px 14px;border-radius:14px;border:1px solid color-mix(in srgb,#ca8a04 40%,transparent);background:color-mix(in srgb,#ca8a04 9%,transparent);font-size:14.5px;color:var(--txt)}
table{width:100%;border-collapse:collapse;margin:12px 0;font-size:14px;background:var(--panel);border:1px solid var(--line);border-radius:14px;overflow:hidden;display:block;overflow-x:auto}
th,td{text-align:left;padding:10px 12px;border-top:1px solid var(--line);vertical-align:top}th{background:var(--soft);font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--mute);border-top:0}
td{color:var(--txt)}td b{color:var(--ink)}
footer nav{display:flex;flex-wrap:wrap;gap:6px 18px}footer nav a{color:var(--ink);text-decoration:none;font-weight:600}
.ulx{font-weight:800;color:var(--ink);white-space:nowrap}.ulx em{font-style:normal;color:#ff8a1c}
.ctc{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:14px 0 6px}@media(max-width:560px){.ctc{grid-template-columns:1fr}}
.ctc a{display:flex;align-items:center;gap:14px;min-height:72px;padding:12px 14px;border-radius:16px;border:1px solid var(--line);background:var(--panel);color:var(--ink);text-decoration:none;transition:border-color .2s}.ctc a:hover{border-color:var(--line2)}
.ctc i{flex:none;display:grid;place-items:center;width:44px;height:44px;border-radius:13px;color:#fff}.ctc .wa i{background:#25d366}.ctc .ig i{background:radial-gradient(circle at 30% 107%,#fdf497 0%,#fdf497 5%,#fd5949 45%,#d6249f 60%,#285aeb 90%)}
.ctc span{flex:1;min-width:0;display:flex;flex-direction:column;line-height:1.3}.ctc small{font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--mute)}.ctc b{font-size:15.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ctc svg.go{flex:none;color:var(--mute)}
/* Proteção: sem seleção, cópia e menu de toque longo (exceto em campos de texto) */
body{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}input,textarea{-webkit-user-select:text;user-select:text}img{-webkit-user-drag:none}"""
STATS = r"""<script>(function(){if(location.hostname!=="ufscgradeinterativo.github.io"||navigator.webdriver)return;var f=function(){var l=location,p=l.pathname;if(/\/(index\.html)?$/.test(p)&&l.hash)p+=l.hash;new Image().src="https://gradeufsc.goatcounter.com/count?p="+encodeURIComponent(p)+"&t="+encodeURIComponent(document.title)+"&r="+encodeURIComponent(document.referrer)+"&s="+screen.width+","+screen.height+","+(window.devicePixelRatio||1)+"&rnd="+Math.random().toString(36).slice(2)};document.readyState==="complete"?setTimeout(f,800):addEventListener("load",function(){setTimeout(f,800)})})();</script>"""

GUARD = """<script>try{var t=localStorage.getItem("grade-tema");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t}catch(e){}(function(){var ok=["ufscgradeinterativo.github.io","localhost","127.0.0.1",""];if(ok.indexOf(location.hostname)<0){location.replace("%s"+location.pathname.split("/").pop());return}if(window.top===window.self){var a=document.getElementById("acj");a&&a.parentNode.removeChild(a)}else{try{window.top.location.replace(location.href)}catch(e){}}var livre=function(t){return t&&t.closest&&t.closest("input,textarea")};["copy","cut","contextmenu","dragstart","selectstart"].forEach(function(ev){document.addEventListener(ev,function(e){if(!livre(e.target))e.preventDefault()},true)});})();</script>""" % SITE

def page(fn, title, desc, eyebrow, h1, lead, summary, sections):
    toc = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t, _ in sections)
    body = "".join(f'<section id="{i}"><h2>{t}</h2>{c}</section>' for i, t, c in sections)
    summ = "".join(f"<li><span>{x}</span></li>" for x in summary)
    tabs = "".join(f'<a href="{f}"{" aria-current=\"page\"" if f==fn else ""}>{n}</a>' for f, n in [("privacidade.html","Privacidade"),("termos.html","Termos de uso")])
    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data: https://gradeufsc.goatcounter.com; connect-src 'none'; frame-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'">
<style id="acj">html{{display:none!important}}</style>
<noscript><style>html{{display:block!important}}</style></noscript>
{GUARD}
{STATS}
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="index,follow">
<link rel="canonical" href="{SITE}{fn}">
<link rel="icon" href="logo.svg" type="image/svg+xml"><link rel="icon" href="logo-192.png" sizes="192x192" type="image/png"><link rel="apple-touch-icon" href="logo-apple.png">
<meta name="theme-color" content="#000000">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}
{rodape.css()}
article .dev{{margin:10px 0 4px}}</style>
</head>
<body>
<div class="bar" aria-hidden="true"></div>
<header class="top"><div class="in"><a class="brand" href="./"><span>Grade <em>UFSC</em></span></a><a class="back" href="./">← Voltar ao mapa</a></div></header>
<main class="in">
<div class="hero"><p class="eyebrow">{eyebrow}</p><h1>{h1}</h1><p class="lead">{lead}</p>
<ul class="meta"><li>Vigente desde <b>{VIG}</b></li><li>Última atualização <b>{ATU}</b></li></ul>
<nav class="tabs" aria-label="Documentos legais">{tabs}</nav></div>
<div class="wrapg">
<nav class="toc" aria-label="Nesta página"><p>Nesta página</p><ol>{toc}</ol></nav>
<div><div class="summary"><h2>Em resumo</h2><ul>{summ}</ul></div><article>{body}</article></div>
</div>
</main>
{rodape.html()}
</body>
</html>
"""
    open(os.path.join(R, fn), "w", encoding="utf-8").write(csp.atualizar(html))

CONTATO = ('<div class="ctc">'
 '<a class="wa" href="https://wa.me/5511982664943" target="_blank" rel="noopener" aria-label="WhatsApp: (11) 98266-4943"><i><svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.6.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2s.2-1.1.2-1.2-.2-.2-.5-.3z"/></svg></i><span><small>WhatsApp</small><b>(11) 98266-4943</b></span><svg class="go" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg></a>'
 '<a class="ig" href="https://www.instagram.com/edils.ondavid/" target="_blank" rel="noopener" aria-label="Instagram: @edils.ondavid"><i><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg></i><span><small>Instagram</small><b>@edils.ondavid</b></span><svg class="go" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg></a>'
 '</div>')

page("privacidade.html", "Política de Privacidade – Grade UFSC",
 "Como a Grade UFSC trata informações pessoais, em conformidade com a LGPD e o Marco Civil da Internet.",
 "Documento legal", "Política de Privacidade",
 "Como a Grade UFSC trata informações ao usar o site e o aplicativo, de acordo com a Lei Geral de Proteção de Dados (Lei nº 13.709/2018) e o Marco Civil da Internet (Lei nº 12.965/2014).",
 ["Não pedimos cadastro, nome, e-mail nem senha.",
  "Seu progresso fica <b>somente no seu aparelho</b>. Nós não recebemos nem armazenamos essas informações.",
  "Não usamos cookies nem anúncios. Contamos apenas <b>visitas de forma anônima</b>, sem identificar você.",
  "Você pode apagar tudo quando quiser, direto no site ou no navegador."],
 [("controlador","Quem somos",
   "<p>A Grade UFSC é um projeto independente, gratuito e sem fins lucrativos, desenvolvido por estudante em parceria com a Uni-lux. O projeto <b>não tem vínculo oficial com a Universidade Federal de Santa Catarina</b>.</p>" + rodape.DEV + "<p>Para assuntos desta política, fale conosco pelos canais da seção <a href=\"#contato\">Contato</a>.</p>"),
  ("dados","Informações guardadas no seu aparelho",
   "<p>Para funcionar, o site usa o armazenamento local (<i>localStorage</i>) do seu navegador. Nada disso é enviado para nós.</p><table><thead><tr><th>Informação</th><th>Para quê</th><th>Onde fica</th></tr></thead><tbody>"
   "<tr><td><b>Situação das disciplinas</b> (aprovada, validada, cursando, reprovada) e optativas escolhidas</td><td>Mostrar seu progresso e o que você pode cursar</td><td>Seu navegador, separado por curso</td></tr>"
   "<tr><td><b>Último curso aberto</b></td><td>Reabrir o mesmo curso</td><td>Seu navegador</td></tr>"
   "<tr><td><b>Fase atual</b> indicada por você</td><td>Destacar “Você está aqui” no mapa</td><td>Seu navegador</td></tr>"
   "<tr><td><b>Preferências da sugestão de grade</b> (quantidade de disciplinas, turno e opções escolhidas)</td><td>Manter a mesma configuração na próxima visita</td><td>Seu navegador</td></tr>"
   "<tr><td><b>Tema</b> (claro ou escuro)</td><td>Manter a aparência escolhida</td><td>Seu navegador</td></tr>"
   "<tr><td><b>Cópia das páginas e imagens</b> (app instalado)</td><td>Abrir sem internet</td><td>Cache do aparelho, sem dados pessoais</td></tr>"
   "</tbody></table><p>Se você limpar os dados do navegador, desinstalar o app ou trocar de aparelho, essas informações são perdidas e não podem ser recuperadas por nós.</p>"),
  ("terceiros","Serviços de terceiros",
   "<ul><li><b>Hospedagem (GitHub Pages):</b> ao acessar qualquer site, o servidor recebe dados técnicos da conexão (endereço IP, navegador, data e hora) para entregar as páginas e manter a segurança. Esse tratamento é feito pelo GitHub, conforme a política de privacidade dele.</li>"
   "<li><b>Fontes (Google Fonts):</b> a fonte do texto é carregada dos servidores do Google, que recebem seu IP e dados do navegador para entregar o arquivo.</li>"
   "<li><b>Contagem de visitas (GoatCounter):</b> para saber quantas pessoas usam o site, cada página aberta é contada de forma anônima pelo GoatCounter, serviço sem cookies e sem anúncios. São registrados apenas a página, o site de origem do acesso, o tamanho da tela, o tipo de navegador e a região aproximada. Quando o site é aberto pelo app instalado na tela do celular, é contado também um evento anônimo \"Abriu pelo app\", só para sabermos quantas pessoas usam o app. O endereço IP não é armazenado e nenhum perfil individual é criado.</li>"
   "<li><b>Links externos:</b> WhatsApp, Instagram e outros sites mencionados são serviços independentes, com suas próprias políticas. Não temos controle sobre eles.</li></ul>"),
  ("contato-voluntario","Quando você entra em contato",
   "<p>Se você nos procurar (por exemplo, para pedir um curso ou relatar um erro), receberemos apenas o que você mesmo enviar: nome, telefone ou usuário, mensagem e eventuais arquivos, como o PDF do currículo.</p><p>Usamos essas informações só para responder e melhorar o site, com base no seu consentimento e no legítimo interesse (art. 7º, I e IX, da LGPD). Não vendemos nem compartilhamos, e apagamos quando deixam de ser necessárias ou quando você pedir.</p>"),
  ("nao-fazemos","O que não fazemos",
   "<ul><li>Não criamos contas nem pedimos login.</li><li>Não usamos cookies, publicidade nem rastreamento entre sites. A contagem de visitas é anônima e agregada.</li><li>Não vendemos, alugamos nem compartilhamos dados pessoais.</li><li>Não tomamos decisões automatizadas sobre você.</li></ul>"),
  ("direitos","Seus direitos",
   "<p>Pela LGPD (art. 18), você pode pedir: confirmação de que tratamos seus dados, acesso, correção, anonimização ou eliminação, portabilidade, informação sobre compartilhamento e revogação do consentimento.</p><p>Como o progresso fica só no seu aparelho, você mesmo pode vê-lo e apagá-lo a qualquer momento pelo botão <b>“Apagar progresso deste curso”</b>. Você também pode apresentar reclamação à Autoridade Nacional de Proteção de Dados (ANPD).</p>"),
  ("seguranca","Segurança",
   "<p>O site usa conexão segura (HTTPS), política de segurança de conteúdo que bloqueia scripts de terceiros e o envio de dados para fora (exceto a contagem anônima de visitas), e não pode ser aberto dentro de outros sites. Nenhum sistema é totalmente imune a falhas: mantenha seu navegador e aparelho atualizados.</p>"),
  ("menores","Crianças e adolescentes",
   "<p>O site é voltado a estudantes de graduação e não coleta dados pessoais no uso normal, por isso pode ser usado com segurança por qualquer idade.</p>"),
  ("alteracoes","Alterações desta política",
   "<p>Podemos atualizar esta política para refletir mudanças no site ou na lei. A data de atualização no topo indica a versão vigente. Se o site passar a coletar novos dados, esta página será atualizada antes.</p>"),
  ("contato","Contato",
   f"<p>Para dúvidas, pedidos sobre dados pessoais ou relatos de problemas, fale com a gente por um dos canais abaixo. Respondemos o quanto antes.</p>{CONTATO}"),
 ])

page("termos.html", "Termos de Uso – Grade UFSC",
 "Regras de uso da Grade UFSC: o que o serviço oferece, limites de responsabilidade, propriedade intelectual e parceria.",
 "Documento legal", "Termos de Uso",
 "Ao usar a Grade UFSC (site ou aplicativo) você concorda com estes termos. Se não concordar, não utilize o serviço.",
 ["O serviço é gratuito e serve para <b>apoiar o planejamento</b> do seu curso.",
  "Não é um site oficial da UFSC. <b>Confira sempre o currículo no CAGR</b> e com a coordenação.",
  "É proibido copiar, clonar ou republicar o site em outro endereço.",
  "Projeto independente, desenvolvido em parceria com a Uni-lux."],
 [("servico","O serviço",
   "<p>A Grade UFSC é uma ferramenta gratuita para visualizar as disciplinas de cada fase dos cursos de graduação da UFSC, seus pré-requisitos e o seu progresso. Inclui mapa interativo, marcação individual e em lote, indicação da fase atual, ranking das disciplinas que mais travam o curso, sugestão de grade de horários para o próximo semestre e páginas de consulta por curso.</p>"),
  ("vinculo","Sem vínculo oficial",
   "<p>A Grade UFSC é um projeto independente e <b>não é mantida, endossada nem representa</b> a Universidade Federal de Santa Catarina. Os nomes “UFSC”, “Universidade Federal de Santa Catarina” e “CAGR” pertencem aos seus titulares e são citados apenas para identificar a instituição e os cursos. Ferramentas externas eventualmente indicadas no site também não têm vínculo nem parceria com o projeto.</p>"),
  ("precisao","Precisão das informações",
   "<p>Os dados foram extraídos dos currículos publicados no CAGR (consulta em novembro de 2026) e podem conter erros, estar desatualizados ou não refletir regras específicas, como quebras de pré-requisito, equivalências, validações e mudanças de currículo.</p><p>A sugestão de grade usa uma cópia da oferta de turmas publicada pela UFSC no Cadastro de Turmas (CAGR), obtida por meio do projeto independente MatrUFSC. Horários, vagas, salas e professores podem mudar até a matrícula, e a sugestão não garante vaga nem matrícula.</p><p class=\"note\"><b>Importante:</b> o site é uma ferramenta de apoio. A responsabilidade pela matrícula e pela conferência com o currículo oficial e a coordenação do curso é do estudante.</p>"),
  ("responsabilidade","Limitação de responsabilidade",
   "<p>O serviço é oferecido “no estado em que se encontra”, sem garantia de disponibilidade contínua ou de ausência de erros. Na máxima extensão permitida pela lei, os responsáveis pelo projeto não respondem por prejuízos acadêmicos ou de qualquer natureza decorrentes do uso das informações, como problemas de matrícula, perda de prazos ou atraso na formatura, nem pela perda das marcações salvas no navegador.</p>"),
  ("uso","Uso permitido e proibido",
   "<h3>Você pode</h3><ul><li>usar o site e o aplicativo para fins pessoais e acadêmicos;</li><li>compartilhar o link oficial com colegas.</li></ul><h3>Não é permitido</h3><ul><li>copiar, clonar ou republicar o site, seu código, layout ou identidade visual em outro endereço, ou exibi-lo dentro de outros sites;</li><li>injetar código, explorar falhas, sobrecarregar o serviço ou burlar as proteções;</li><li>apresentar o conteúdo como oficial da UFSC ou usá-lo de forma enganosa.</li></ul><p>Se encontrar uma falha de segurança, avise pelos canais de contato.</p>"),
  ("propriedade","Propriedade intelectual",
   "<p>O código, o design, a marca “Grade UFSC” e sua logo, as páginas e os textos pertencem aos responsáveis pelo projeto. A marca e a logo <b>Uni-lux</b> pertencem à Uni-lux. As informações curriculares e a oferta de turmas são de natureza pública e foram organizadas pelo projeto.</p><p><b>Todos os direitos reservados.</b> Nenhuma licença de uso do código ou do design é concedida, além do uso pessoal do site descrito em “Uso permitido e proibido”. O fato de o código-fonte estar visível publicamente no GitHub não autoriza copiá-lo, modificá-lo, redistribuí-lo ou usá-lo em outro projeto sem autorização por escrito. O arquivo LICENSE do repositório repete estas regras.</p>"),
  ("parceria","Parceria e participação",
   "<p>O projeto é desenvolvido em parceria com a <span class=\"ulx\">Uni<em>-lux</em></span>, que participou do desenvolvimento do código, do design e da parte técnica do site. Estudantes podem colaborar enviando currículos de novos cursos ou relatando erros. Ao enviar material, você declara que pode compartilhá-lo e autoriza seu uso, sem remuneração, para manter e melhorar o site.</p>" + re.sub(r"<p>.*?</p>", "", rodape.DEV, count=1)),
  ("privacidade","Privacidade",
   "<p>O tratamento de informações está descrito na <a href=\"privacidade.html\">Política de Privacidade</a>, que faz parte destes termos.</p>"),
  ("alteracoes","Alterações",
   "<p>Estes termos podem ser atualizados. A data no topo indica a versão vigente. O uso continuado após a atualização significa concordância com a nova versão.</p>"),
  ("lei","Lei aplicável",
   "<p>Aplicam-se as leis da República Federativa do Brasil, incluindo o Código de Defesa do Consumidor no que couber. Fica eleito o foro do domicílio do usuário para resolver eventuais controvérsias.</p>"),
  ("contato","Contato",
   f"<p>Dúvidas sobre estes termos, sugestões ou relatos de erros podem ser enviados por um dos canais abaixo.</p>{CONTATO}"),
 ])
print("ok")
