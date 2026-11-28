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


def html(base="", extra=""):
    """base: prefixo dos links ("" na raiz, "../" em cursos/). extra: texto adicional (ex.: data de atualização)."""
    return f"""<footer class="sf"><div class="in">
  <div class="sf-top"><span class="sf-b"><b>Grade <em>UFSC</em></b><small>Mapa de pré-requisitos da graduação</small></span>
    <span class="sf-u"><small>Em parceria com</small><span><img src="{base}unilux.svg" alt="" width="34" height="34"><span>Uni<em>-lux</em></span></span></span></div>
  <nav aria-label="Links do rodapé"><a href="{base}./">Mapa interativo</a><a href="{base}cursos/">Grades de todos os cursos</a><a href="{base}privacidade.html">Política de Privacidade</a><a href="{base}termos.html">Termos de Uso</a></nav>
  <p>Dados extraídos dos currículos oficiais publicados no CAGR/UFSC (consulta em novembro de 2026). Projeto independente, sem vínculo oficial com a UFSC. Confira sempre com a coordenação do seu curso antes de planejar a matrícula.{(" " + extra) if extra else ""}</p>
  <p class="cp">© 2026 Grade UFSC · Uni-lux</p>
</div></footer>"""
