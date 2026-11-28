"""Rodapé padrão das páginas geradas (termos, privacidade e cursos), igual ao da página principal."""

CSS = """footer.sf{margin-top:40px;border-top:1px solid var(--line);background:var(--panel)}
footer.sf .in{display:grid;gap:18px;padding-top:28px;padding-bottom:40px;font-size:12.5px;line-height:1.6;color:var(--mute)}
.sf-top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px 28px;padding-bottom:18px;border-bottom:1px solid var(--line)}
.sf-b b{display:block;font-size:16px;font-weight:800;letter-spacing:-.03em;line-height:1.15;color:var(--ink)}.sf-b b em{font-style:normal;color:var(--ufsc)}.sf-b small{display:block;font-size:12px;color:var(--mute)}
.sf-u{display:flex;align-items:center;gap:12px}.sf-u>small{font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--mute)}
.sf-u>span{display:inline-flex;align-items:center;gap:10px;font-size:18px;font-weight:800;letter-spacing:-.03em;line-height:1;color:var(--ink);white-space:nowrap}
.sf-u img{display:block;flex:none;border-radius:10px}.sf-u em{font-style:normal;background:linear-gradient(135deg,#ffb020,#ff5e3a);-webkit-background-clip:text;background-clip:text;color:transparent}
.sf nav{display:flex;flex-wrap:wrap;gap:8px 24px}.sf nav a{color:var(--ink);font-weight:600;font-size:13px;text-decoration:none}.sf nav a:hover{text-decoration:underline}
.sf p{margin:0;max-width:760px;text-align:left}.sf .cp{font-size:12px}"""


def css():
    return CSS + "\n" + DEV_CSS


def html(base="", extra=""):
    """base: prefixo dos links ("" na raiz, "../" em cursos/). extra: texto adicional (ex.: data de atualização)."""
    return f"""<footer class="sf"><div class="in">
  <div class="sf-top"><span class="sf-b"><b>Grade <em>UFSC</em></b><small>Mapa de pré-requisitos da graduação</small></span>
    <span class="sf-u"><small>Em parceria com</small><span><img src="{base}unilux.svg" alt="" width="34" height="34"><span>Uni<em>-lux</em></span></span></span></div>
  <nav aria-label="Links do rodapé"><a href="{base}./">Mapa interativo</a><a href="{base}cursos/">Grades de todos os cursos</a><a href="{base}privacidade.html">Política de Privacidade</a><a href="{base}termos.html">Termos de Uso</a></nav>
  <p>Dados extraídos dos currículos oficiais publicados no CAGR/UFSC (consulta em novembro de 2026). Projeto independente, sem vínculo oficial com a UFSC. Confira sempre com a coordenação do seu curso antes de planejar a matrícula.{(" " + extra) if extra else ""}</p>
  <p class="cp">© 2026 Grade UFSC · Uni-lux</p>
</div></footer>"""


# Crédito da Uni-lux e contato para parcerias (usado também no index.html)
from urllib.parse import quote as _q
MSG = "Olá! Vim pelo site Grade UFSC (ufscgradeinterativo.github.io) e quero falar sobre uma parceria com a Uni-lux."
_IG = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>'
_WA = '<svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.6.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2s.2-1.1.2-1.2-.2-.2-.5-.3z"/></svg>'
DEV = (
    '<div class="dev"><p>A <b class="ux">Uni<em>-lux</em></b> colaborou no desenvolvimento do código, do design e da parte técnica.</p>'
    '<div class="dev-c"><span>Parcerias</span>'
    f'<a class="dv ig" href="https://ig.me/m/d.joseph_07" target="_blank" rel="noopener" data-msg="{MSG}" aria-label="Instagram para parcerias: @d.joseph_07" title="Instagram @d.joseph_07 (a mensagem é copiada; cole no direct)">{_IG}</a>'
    f'<a class="dv wa" href="https://wa.me/5587981352848?text={_q(MSG)}" target="_blank" rel="noopener" aria-label="WhatsApp para parcerias: (87) 98135-2848">{_WA}<span>(87) 98135-2848</span></a>'
    '</div></div>'
    '<script>document.querySelectorAll(".dv[data-msg]").forEach(function(a){a.addEventListener("click",function(){try{navigator.clipboard.writeText(a.dataset.msg)}catch(e){}})})</script>')
DEV_CSS = """.dev{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 20px;padding:14px 16px;border-radius:16px;border:1px solid color-mix(in srgb,#ff8a1c 35%,var(--line));background:color-mix(in srgb,#ff8a1c 7%,transparent)}
.dev p{margin:0;font-size:13px;line-height:1.5;color:var(--ink);max-width:none;text-align:left}.dev .ux em{font-style:normal;color:#ff8a1c}
.dev-c{display:flex;align-items:center;gap:8px}.dev-c>span{margin-right:4px;font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--mute)}
.dv{display:inline-flex;align-items:center;justify-content:center;gap:7px;height:38px;padding:0 14px;border-radius:99px;color:#fff;font-size:13px;font-weight:700;text-decoration:none;white-space:nowrap;transition:transform .15s,filter .2s}.dv:hover{filter:brightness(1.08)}.dv:active{transform:scale(.97)}
.dv.ig{width:38px;padding:0;background:radial-gradient(circle at 30% 107%,#fdf497 0%,#fdf497 5%,#fd5949 45%,#d6249f 60%,#285aeb 90%)}.dv.wa{background:#25d366;color:#05250f}"""
