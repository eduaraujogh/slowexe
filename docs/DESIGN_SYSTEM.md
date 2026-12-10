# Design system do site (redesign 2026)

Fonte da verdade visual: `assets/novo.css` e `assets/novo.js`. Este documento resume o que não pode mudar.
O sistema antigo (salmão, Bricolage) está em `docs/arquivo/DESIGN_SYSTEM-site-antigo.md`, só para consulta.

## Essência
- Preto e branco, uma fonte só, muito espaço. Cor quase nunca: a cor vem das imagens dos projetos.
- O símbolo da Slowexe trabalha sozinho, separado da palavra "Slowexe®".
- A Slowexe precisa parecer grande. Só o Eduardo aparece no site; nunca inventar número, depoimento ou resultado.
- Nunca usar travessão no texto (vírgula, dois-pontos ou ponto). O `tools/check.py` acusa.

## Tokens (`:root` em `assets/novo.css`)
| Token | Valor | Uso |
|---|---|---|
| `--papel` | `#f3f2ef` | fundo do site |
| `--branco` | `#ffffff` | cartões e superfícies claras |
| `--tinta` | `#121211` | texto e elementos principais |
| `--cinza` | `#6b6a66` | texto secundário pequeno (contraste AA) |
| `--apagado` | `#878681` | segunda linha dos títulos grandes |
| `--linha` | `rgba(18,18,17,.12)` | divisórias |
| `--raio` | `6px` | cantos |
| `--margem` | `max(clamp(16px, 7.2vw, 104px), calc((100vw - 2240px) / 2))` | margem lateral; o conteúdo para de alargar em 2240px |
| `--ease` | `cubic-bezier(.22, 1, .36, 1)` | todas as transições |
| `--fonte` | `"Inter Tight"` (Google Fonts, 400/500/600) | tudo |

## Tipografia
- Títulos grandes em peso 500, entrelinha ~0.95 a 1, tracking negativo (`-.045em` a `-.05em`), tamanho com `clamp()`.
- Texto corrido em 15 a 16px, entrelinha 1.5 a 1.65, linhas de no máximo ~65 letras.
- `text-wrap: balance` nos títulos. Contra viúva, o `amarrar()` do `novo.js` cola as últimas palavras com NBSP e solta se o bloco estourar.

## Componentes
- **Topo:** palavra "Slowexe®" à esquerda; PT/EN e "Vamos começar" à direita.
- **Menu em pílula** (`.pilula`): sempre à vista (no celular, embaixo, perto do polegar). Uma marca preta desliza até o item sob o mouse e volta para a página atual. Não existe mais dropdown de serviços.
- **Links** `.linha-link`: sublinhado de 1px que recolhe no hover. A seta (`.seta`) é sempre o mesmo traço fino.
- **Chamada com formulário** (`.chamada`): frase com campos embutidos ("Oi, meu nome é…"); ao enviar, o botão vira um check e o agradecimento entra palavra por palavra. O envio é o `window.Envio` (Web3Forms), no topo do `novo.js`.
- **Rodapé** (`.rodape`): sticky embaixo; ocupa a tela inteira só em telas largas (`min-aspect-ratio: 3/2`). Se for mais alto que a tela, o JS põe `.alto` e ele rola junto.
- **Entrada ao rolar:** `[data-revela]`. Respeita `prefers-reduced-motion`.

## Breakpoints
- `max-width: 1100px` e `max-width: 860px` (celular e tablet).
- `(min-width: 861px) and (max-aspect-ratio: 3/2)` para telas altas.
- `max-width: 374px` para celulares estreitos.
- `(hover: none), (pointer: coarse)`: áreas de toque maiores.

## Bilíngue
Português no HTML; inglês em `data-en` (conteúdo), `data-en-label` (aria-label) e `data-en-alt` (alt). O `novo.js` troca e guarda a escolha no `localStorage` (`slowexe-lang`).
