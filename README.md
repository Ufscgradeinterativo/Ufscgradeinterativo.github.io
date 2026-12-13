# Grade Curricular UFSC

Mapa interativo das disciplinas de cada fase dos cursos de graduação da UFSC, com linhas ligando os pré-requisitos.

## Cursos

### Engenharias

- Engenharia Civil — currículo 20201
- Engenharia de Alimentos — currículo 19911
- Engenharia de Aquicultura — currículo 20241
- Engenharia de Controle e Automação — currículo 20241
- Engenharia de Materiais — currículo 20181
- Engenharia de Produção — currículo 20231
- Engenharia Elétrica — currículo 20051
- Engenharia Eletrônica — currículo 20092 (em transição: o PDF lista disciplinas antigas e novas juntas)
- Engenharia Mecânica — currículos 20061 e 20251
- Engenharia Química — currículo 19911
- Engenharia Sanitária e Ambiental — currículo 20151

### Campus Curitibanos

- Agronomia — currículos 20141 e 20212
- Engenharia Florestal — currículos 20141 e 20211
- Medicina — currículo 20251
- Medicina Veterinária — currículos 20122 e 20231

### Outros cursos
- Administração (diurno) — currículo 20081
- Administração (noturno) — currículo 20231
- Agronomia — currículo 20251
- Animação — currículo 20161
- Antropologia — currículo 20101
- Arquitetura e Urbanismo — currículo 20261
- Arquivologia — currículo 20261
- Artes Cênicas — currículo 20131
- Biblioteconomia (noturno) — currículo 20161
- Ciência da Informação — currículo 20261
- Ciência de Dados — currículo 20261
- Ciência e Tecnologia de Alimentos — currículo 20241
- Ciências Biológicas – Bacharelado e Licenciatura (diurno) — currículo 20061
- Ciências Biológicas – Licenciatura (noturno) — currículo 20101
- Ciências Contábeis (diurno e noturno) — currículo 20191
- Ciências da Computação — currículo 20071
- Ciências Econômicas (diurno e noturno) — currículo 20191
- Ciências Sociais – Bacharelado e Licenciatura (diurno e noturno) — currículo 20071
- Cinema — currículo 20151
- Design — currículo 20221
- Design de Produto — currículo 20191
- Direito (diurno e noturno) — currículo 20231
- Educação do Campo — currículo 20092
- Educação Física – Bacharelado e Licenciatura — currículo 20061
- Enfermagem — currículo 20221
- Farmácia — currículo 20221
- Filosofia – Bacharelado (noturno) e Licenciatura — currículo 20191
- Física – Bacharelado (20241) e Licenciatura noturno (20231)
- Fonoaudiologia — currículo 20242
- Geografia – Bacharelado e Licenciatura (diurno e noturno) — currículo 20071
- Geologia — currículo 20181
- História – Bacharelado e Licenciatura (matutino e noturno) — currículo 20231
- Jornalismo — currículo 20201
- Licenciatura Intercultural Indígena do Sul da Mata Atlântica — currículo 20221
- Letras Alemão, Espanhol, Francês, Inglês e Italiano – Bacharelado e Licenciatura — currículo 20191
- Letras Libras – Bacharelado e Licenciatura — currículo 20121
- Matemática – Bacharelado e Licenciatura — currículo 20241
- Medicina — currículo 20241
- Meteorologia — currículo 20261
- Museologia — currículo 20161
- Nutrição — currículo 20251
- Oceanografia — currículo 20081
- Odontologia — currículo 20071
- Pedagogia — currículo 20091
- Química – Bacharelado, Licenciatura e Tecnológica — currículo 20211
- Relações Internacionais — currículo 20091
- Serviço Social (diurno e noturno) — currículo 20132
- Sistemas de Informação (noturno) — currículo 20111
- Zootecnia — currículo 20241

## Funcionalidades

- Marcar cada disciplina como aprovada, validada, reprovada, cursando ou não cursada (validada conta como aprovada para horas e pré-requisitos)
- Marcar várias disciplinas de uma vez (ou uma fase inteira)
- Marcar a fase em que você está ("Você está aqui") e navegar entre as fases
- Ao selecionar uma disciplina, a energia corre pelos cabos mostrando o caminho de pré-requisitos
- Botão voltar inteligente: fecha painéis abertos (painel da disciplina, seletor de curso, modo de marcação)
- Tema claro/escuro
- Instalável como app (PWA) e funciona sem internet depois da primeira visita
- Proteções: só roda no endereço oficial, não abre dentro de outros sites, política de segurança de conteúdo (CSP) e bloqueio de seleção/cópia
- Disciplinas com pré-requisito pendente ficam em vermelho, mas podem ser marcadas (validação ou quebra de pré-requisito)
- Destaque da cadeia de pré-requisitos e do que cada disciplina libera
- Lista de gargalos: disciplinas pendentes que mais travam o curso
- Pré-requisitos por carga horária (ex.: estágio, TCC)
- Pré-requisitos alternativos ("A ou B") conforme o currículo oficial
- Optativas por carga horária: marque as optativas cursadas até completar o mínimo do curso
- Escolha de optativas e projetos nos campos correspondentes
- Progresso salvo no navegador, separado por curso, com backup por copiar/colar

## Como usar

Abra o `index.html` no navegador, ou publique com GitHub Pages:
Settings → Pages → Source: `Deploy from a branch` → Branch: `main` / `(root)`.

## Observações

As equivalências com códigos de currículos antigos não são consideradas. Os dados foram extraídos dos PDFs oficiais do currículo (CAGR/UFSC).

## SEO

- Página estática por curso em `cursos/` (título, descrição, tabela de disciplinas por fase, pré-requisitos, optativas, dados estruturados `Course` e `BreadcrumbList`) e índice em `cursos/index.html`
- `sitemap.xml`, `robots.txt`, URL canônica, Open Graph/Twitter com `og-image.png` e dados estruturados `WebSite`, `WebApplication` e `FAQPage` na página principal
- Política de Privacidade (`privacidade.html`) e Termos de Uso (`termos.html`), gerados por `python3 tools/gerar_legal.py`
- Para atualizar depois de mudar cursos no `index.html`: `python3 tools/gerar_paginas.py` (precisa do Node.js)
- Sugestão de grade (seção "Próximo passo"): usa a oferta de turmas guardada em `oferta/turmas.json` (Florianópolis) e `oferta/turmas-CBS.json` (Curitibanos). Para atualizar quando sair um semestre novo ou mudarem as vagas: `python3 tools/baixar_oferta.py` (precisa do Node.js). A fonte padrão é a cópia em JSON do MatrUFSC; se ela sair do ar, use `python3 tools/baixar_oferta.py --fonte cagr --semestre 20271`, que lê direto o Cadastro de Turmas do CAGR

## Testes

`node tools/testar_site.js` testa dados dos currículos, oferta de turmas, os 98 currículos no navegador, as regras da sugestão de grade (sem choque de horário, pré-requisitos, turno, turmas do curso), interações, celular, segurança e o app offline. Precisa do Node.js e do Playwright, com o site servido em `http://127.0.0.1:8765/` (`python3 -m http.server 8765 --bind 127.0.0.1`). Gera `relatorio-testes.html` com o resultado.

Depois de editar qualquer `<script>` embutido numa página, rode `python3 tools/csp.py`: a política de segurança (CSP) só deixa rodar scripts cujo hash está listado.

## Licença

Todos os direitos reservados. Veja o arquivo [LICENSE](LICENSE) e os [Termos de Uso](https://ufscgradeinterativo.github.io/termos.html).
