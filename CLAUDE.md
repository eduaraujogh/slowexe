# Slowexe: site (memória do projeto)

Site do estúdio **Slowexe**: HTML/CSS/JS estático, poucas páginas, **bilíngue PT/EN**
(português no HTML, inglês em `data-en`, `data-en-label`, `data-en-alt`).
Desde 10/12/2026 é o site novo (redesign preto e branco). O site antigo está na tag `site-antigo`.

## Antes de mexer

1. Ler `docs/DESIGN_SYSTEM.md` (sistema novo: preto e branco, Inter Tight).
2. Depois de mexer: `python3 tools/build.py` e `python3 tools/check.py` (tem que sair com 0).
3. Prévia local: `python3 -m http.server 8765` na raiz e abrir `http://127.0.0.1:8765/`.

## Publicação

- O domínio slowexe.com aponta para a **Hostinger** (o `.htaccess` vale lá). Push na `main`
  também publica no GitHub Pages pelo `.github/workflows/deploy.yml`, que roda o `tools/check.py` antes.
- **Push na `main` = publicar.** Commit e push só com o OK do Eduardo.
- Voltar ao site antigo, se preciso: a tag `site-antigo`.

## Páginas

| Arquivo | O que é |
|---|---|
| `index.html` | home |
| `servicos.html` | serviços: marca (`#marca`), sites (`#sites`), produto digital (`#produto`) |
| `projetos.html` | índice dos cases |
| `projeto-*.html` | **gerados** por `tools/gerar-projetos.py` (texto em `tools/arquivo/build-cases.py`, CASES). Não editar à mão |
| `contato.html` | contato com formulário |
| `privacidade.html` | política de privacidade |

O blog, `servico-branding`, `servico-rebranding`, `projeto-gedisa` e os templates saíram;
o `.htaccess` redireciona (301) cada um. A Gedisa não aparece como projeto (o logo na faixa de clientes fica).

## Ferramentas (`tools/`)

- `build.py`: roda `gerar-projetos.py` e depois `seo.py`.
- `seo.py`: título, descrição, canonical, Open Graph, JSON-LD de cada página, `sitemap.xml`,
  `robots.txt` e `llms.txt`. Fica entre `<!-- seo:inicio -->` e `<!-- seo:fim -->`: mudar no script, não no HTML.
- `siteconfig.py`: o **único** lugar com o endereço do site (`SITE_URL`).
- `check.py`: links, âncoras, SEO, travessão, formulários e sitemap. O CI roda.
- `arquivo/`: ferramentas do site antigo. Não rodam mais.

## Inegociáveis

- **Nunca inventar número, depoimento, cliente ou resultado.**
- **Nunca usar travessão no texto.** Vírgula, dois-pontos ou ponto.
- A Slowexe precisa parecer grande. Só o Eduardo aparece no site.
- Todo texto novo entra nos dois idiomas.
- Formulários enviam pelo Web3Forms (`window.Envio` no topo do `assets/novo.js`) para `hello@slowexe.com`.
- Não ler nem copiar `.env.local`, senha ou chave; nunca a chave SSH `~/.ssh/slowexe_hostinger`.
- Mandar prévia antes de produzir; um passo aprovado por vez.
