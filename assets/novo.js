/* Envio do formulário: o mesmo do site antigo (Web3Forms, mesma chave). A chave é pública por
   definição: ela vive no código do cliente, e o próprio serviço documenta isso. Os formulários
   (chamada da home e contato) usam window.Envio.manda(dados) e só mostram o "obrigado" quando
   a mensagem saiu de verdade. */
window.Envio = (function () {
  var CHAVE = 'ccaae9fa-2c8d-488a-b7d7-adba01014357';
  function manda(dados) {
    return fetch('https://api.web3forms.com/submit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(Object.assign({ access_key: CHAVE }, dados))
    }).then(function (r) {
      return r.json().then(function (j) { return r.ok && j.success === true; })
                     .catch(function () { return false; });
    }).catch(function () { return false; });
  }
  return { manda: manda };
})();

/* Slowexe, redesign: idioma, entrada da hero e o "Fale com a gente" que ganha foco no rodapé. */
/* seguidor: faz um elemento seguir o mouse dentro de uma área, com atraso suave.
   Só mexe em translate (fica no compositor), mede a área ao entrar, no scroll e no resize,
   nunca dentro do quadro, e o atraso é por tempo, então fica igual em tela de 60 ou 120 Hz. */
function seguidor(area, { suave = .2, aoEntrar, aoSair, desenhar }) {
  const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let caixa = null, cx = 0, cy = 0, tx = 0, ty = 0, x = 0, y = 0, dentro = false, raf = 0, antes = 0;
  const medir = () => { caixa = area.getBoundingClientRect(); tx = cx - caixa.left; ty = cy - caixa.top; };
  const quadro = agora => {
    const dt = Math.min(64, agora - (antes || agora - 16.7)); antes = agora;
    const a = calmo ? 1 : 1 - Math.pow(1 - suave, dt / 16.7);
    x += (tx - x) * a; y += (ty - y) * a;
    desenhar(x, y, caixa);
    raf = dentro || Math.abs(tx - x) + Math.abs(ty - y) > .3 ? requestAnimationFrame(quadro) : 0;
    if (!raf) antes = 0;
  };
  const ligar = () => { if (!raf) raf = requestAnimationFrame(quadro); };
  const aoRolar = () => { if (dentro) { medir(); ligar(); } };
  area.addEventListener('pointerenter', e => {
    if (e.pointerType !== 'mouse') return;
    cx = e.clientX; cy = e.clientY; medir(); x = tx; y = ty; dentro = true;
    aoEntrar && aoEntrar(e, caixa); ligar();
  });
  area.addEventListener('pointermove', e => {
    if (!dentro) return;
    cx = e.clientX; cy = e.clientY; tx = cx - caixa.left; ty = cy - caixa.top; ligar();
  });
  area.addEventListener('pointerleave', () => { if (!dentro) return; dentro = false; aoSair && aoSair(); });
  addEventListener('scroll', aoRolar, { passive: true });
  addEventListener('resize', aoRolar, { passive: true });
  return { ponteiro: () => ({ x: cx, y: cy }) };
}

/* tipografia: nada de palavra solta, em títulos e em textos pequenos. Alguns espaços viram espaço que não quebra
   (cada um é um "elo", com uma prioridade):
   3) a palavra logo depois da vírgula (ou ; e :) anda junto com a seguinte; as duas últimas palavras do bloco ficam juntas;
   2,5) se a última linha ainda ficaria curta (menos de ~12 letras, como "a marca."), ela puxa mais uma palavra;
   2) palavras curtas (e, a, de, do, em, com...) grudam na palavra seguinte, então não sobram no fim da linha;
   O limite de cada bloco amarrado depende da largura da coluna (cerca de 70% de uma linha): se passar, solta primeiro
   os elos de menor prioridade, senão a linha fica torta. Roda ao abrir, ao trocar de idioma e ao redimensionar */
const textoOriginal = new WeakMap();
function amarrar() {
  const NBSP = ' ';
  document.querySelectorAll('h1, h2, h3, p, blockquote, li, figcaption').forEach(el => {
    if (el.closest('form, .frase, nav, .rodape-base, .caso-hero')) return;   // nome de case com duas palavras precisa poder quebrar
    const nos = [];
    const andar = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    while (andar.nextNode()) if (andar.currentNode.nodeValue.trim()) nos.push(andar.currentNode);
    if (!nos.length) return;
    const fonte = parseFloat(getComputedStyle(el).fontSize) || 16;
    const porLinha = (el.clientWidth || 600) / (fonte * .5);       // letras que cabem numa linha, aproximado
    const limite = Math.max(14, Math.min(30, Math.round(porLinha * .7)));
    nos.forEach((n, ni) => {
      if (!textoOriginal.has(n)) textoOriginal.set(n, n.nodeValue);
      const original = textoOriginal.get(n);
      const ini = original.match(/^\s*/)[0], fim = original.match(/\s*$/)[0];
      const p = original.trim().split(/ +/);
      if (p.length < 2) { n.nodeValue = original; return; }
      const elo = new Array(p.length - 1).fill(0);
      const pos = (i, v) => { if (i >= 0 && i < elo.length) elo[i] = Math.max(elo[i], v); };
      p.forEach((w, i) => {
        if (/[,;:]$/.test(w)) pos(i + 1, 3);
        if (w.replace(/[^\p{L}\p{N}]/gu, '').length && w.length <= 3) pos(i, 2);
      });
      if (ni === nos.length - 1) {
        // viúva
        pos(elo.length - 1, 3);
        let k = elo.length - 1, tam = p[k].length + 1 + p[k + 1].length;
        while (tam < 12 && k > 0) { k--; pos(k, 2.5); tam += p[k].length + 1; }
      }
      // limite: enquanto algum bloco passar do tamanho, solta o elo mais fraco (o mais à direita, no empate)
      const blocos = () => { const r = []; let s = 0; for (let i = 0; i <= elo.length; i++) if (i === elo.length || !elo[i]) { r.push([s, i]); s = i + 1; } return r; };
      for (let guarda = 0; guarda < 200; guarda++) {
        const longo = blocos().find(([s, e]) => e > s && p.slice(s, e + 1).join(' ').length > limite);
        if (!longo) break;
        let pior = -1;
        for (let i = longo[0]; i < longo[1]; i++) if (elo[i] < 3 && (pior < 0 || elo[i] <= elo[pior])) pior = i;
        // só sobraram elos fortes (depois de vírgula): numa lista como "crachá, caneca, garrafa, ecobag" eles
        // formariam um bloco maior que a linha, então solta também esses, menos o último (o que evita a viúva)
        if (pior < 0) for (let i = longo[0]; i < Math.min(longo[1], elo.length - 1); i++) if (elo[i] && (pior < 0 || elo[i] <= elo[pior])) pior = i;
        if (pior < 0) break;
        elo[pior] = 0;
      }
      n.nodeValue = ini + p.map((w, i) => w + (i < elo.length ? (elo[i] ? NBSP : ' ') : '')).join('') + fim;
    });
    // garantia: se ainda assim algum bloco amarrado passar da largura da coluna, o texto volta ao original
    if (el.scrollWidth > el.clientWidth + 1) nos.forEach(n => { n.nodeValue = textoOriginal.get(n); });
  });
}
let amarrarPedido;
addEventListener('resize', () => { clearTimeout(amarrarPedido); amarrarPedido = setTimeout(amarrar, 200); });

(function () {
  const raiz = document.documentElement;

  // idioma: o texto em português fica guardado em data-pt na primeira troca
  const aplicar = lang => {
    document.querySelectorAll('[data-en]').forEach(el => {
      if (el.dataset.pt === undefined) el.dataset.pt = el.innerHTML;
      el.innerHTML = lang === 'en' ? el.dataset.en : el.dataset.pt;
    });
    document.querySelectorAll('[data-en-label]').forEach(el => {
      if (el.dataset.ptLabel === undefined) el.dataset.ptLabel = el.getAttribute('aria-label');
      el.setAttribute('aria-label', lang === 'en' ? el.dataset.enLabel : el.dataset.ptLabel);
    });
    document.querySelectorAll('[data-en-alt]').forEach(el => {
      if (el.dataset.ptAlt === undefined) el.dataset.ptAlt = el.alt;
      el.alt = lang === 'en' ? el.dataset.enAlt : el.dataset.ptAlt;
    });
    amarrar();
    raiz.lang = lang === 'en' ? 'en' : 'pt-BR';
    raiz.dataset.lang = lang;
    document.querySelectorAll('[data-idioma]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.idioma === lang)));
    try { localStorage.setItem('slowexe-lang', lang); } catch (e) { /* sem armazenamento */ }
  };
  let salvo = 'pt';
  try { salvo = localStorage.getItem('slowexe-lang') || 'pt'; } catch (e) { /* sem armazenamento */ }
  aplicar(salvo);
  document.querySelectorAll('[data-idioma]').forEach(b => b.addEventListener('click', () => aplicar(b.dataset.idioma)));

  // entrada da hero assim que a fonte carrega (sem pulo de tamanho)
  const comecar = () => requestAnimationFrame(() => raiz.classList.add('pronto'));
  if (document.fonts && document.fonts.ready) Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 1200))]).then(comecar);
  else comecar();

  const mouse = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // projetos: o vídeo toca só com o cartão na tela e continua tocando com o mouse em cima (nada troca de imagem)
  const videos = [...document.querySelectorAll('[data-video-cartao], [data-video-area]')];
  if (calmo) videos.forEach(v => v.classList.add('parado'));
  else if (videos.length && 'IntersectionObserver' in window) {
    const naTela = new Set();
    const tocar = v => { if (!naTela.has(v) || v.classList.contains('parado')) return; v.muted = true; v.play().catch(() => {}); };
    const io = new IntersectionObserver(itens => itens.forEach(i => {
      const v = i.target;
      if (i.isIntersecting) { naTela.add(v); if (v.preload === 'none') v.preload = 'auto'; tocar(v); } else { naTela.delete(v); v.pause(); }
    }), { threshold: .2 });
    videos.forEach(v => {
      v.addEventListener('playing', () => v.classList.add('tocando'));
      v.addEventListener('loadeddata', () => tocar(v));
      io.observe(v);
    });
    const tentar = () => videos.forEach(tocar);
    ['touchstart', 'pointerdown', 'scroll'].forEach(ev => addEventListener(ev, tentar, { passive: true, once: true }));
  }
  // visor dos projetos, no mesmo método do portfólio: embaixo o véu desfoca o cartão inteiro e, em cima,
  // uma camada nítida é recortada (clip-path) no formato do visor. Nos cartões com vídeo, a camada nítida
  // é um canvas que copia o quadro atual do próprio vídeo: ele nunca para nem troca de imagem.
  if (mouse) document.querySelectorAll('.obra-cartao').forEach(cartao => {
    const midia = cartao.querySelector('.obra-midia'), vis = cartao.querySelector('.obra-visor');
    const foto = midia.querySelector('.obra-img'), video = midia.querySelector('.obra-video');
    const veu = document.createElement('div');
    veu.className = 'obra-veu';
    veu.setAttribute('aria-hidden', 'true');
    const nitida = document.createElement('div');
    nitida.className = 'obra-zoom obra-nitida';
    nitida.setAttribute('aria-hidden', 'true');
    const copia = foto.cloneNode();
    copia.alt = ''; copia.removeAttribute('loading');
    nitida.appendChild(copia);
    let tela = null, ctx = null;
    if (video) { tela = document.createElement('canvas'); ctx = tela.getContext('2d'); nitida.appendChild(tela); }
    midia.append(veu, nitida);
    let tam = 0, focado = false, pintando = 0;
    const pintar = () => {
      if (!focado) { pintando = 0; return; }
      if (video.readyState >= 2 && video.classList.contains('tocando') && video.videoWidth) {
        const d = Math.min(devicePixelRatio || 1, 2), w = Math.round(nitida.offsetWidth * d), h = Math.round(nitida.offsetHeight * d);
        if (tela.width !== w || tela.height !== h) { tela.width = w; tela.height = h; }
        const k = Math.max(w / video.videoWidth, h / video.videoHeight), dw = video.videoWidth * k, dh = video.videoHeight * k;
        ctx.drawImage(video, (w - dw) / 2, (h - dh) / 2, dw, dh);
        tela.style.opacity = 1;
      } else tela.style.opacity = 0;
      pintando = requestAnimationFrame(pintar);
    };
    seguidor(cartao, {
      aoEntrar: () => {
        tam = vis.offsetWidth; focado = true; cartao.classList.add('em-foco');
        if (tela && !pintando) pintando = requestAnimationFrame(pintar);
      },
      aoSair: () => { focado = false; cartao.classList.remove('em-foco'); nitida.style.clipPath = ''; },
      desenhar: (x, y, caixa) => {
        const esq = x - tam / 2, topo = y - tam / 2;
        vis.style.translate = `${esq}px ${topo}px`;
        if (!focado) return;
        // a camada nítida acompanha o zoom do cartão, então o recorte é convertido para a escala dela
        const r = nitida.getBoundingClientRect(), g = nitida.offsetWidth / r.width;
        const t = (caixa.top + topo - r.top) * g, l = (caixa.left + esq - r.left) * g, lado = tam * g;
        nitida.style.clipPath = `inset(${t}px ${nitida.offsetWidth - l - lado}px ${nitida.offsetHeight - t - lado}px ${l}px)`;
      }
    });
  });
})();

/* serviços: cada pilar mostra trabalhos que trocam sozinhos; o pilar muda ao passar o mouse
   ou, sem ninguém mexendo, depois de mostrar todos os seus trabalhos */
(() => {
  const sec = document.querySelector('.servicos');
  if (!sec) return;
  const itens = [...sec.querySelectorAll('.sv-item')];
  const quadros = [...sec.querySelectorAll('.sv-quadro')];
  const cliente = sec.querySelector('.sv-cliente'), tipo = sec.querySelector('.sv-tipo');
  const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const doGrupo = g => quadros.filter(q => +q.dataset.g === g);
  let g = 0, k = 0, visivel = false, segurando = false, timer;
  const ingles = () => document.documentElement.lang.startsWith('en');

  const mostrar = q => {
    const antigo = quadros.find(x => x.classList.contains('ativo'));
    quadros.forEach(x => { if (x !== antigo) x.classList.remove('saindo'); });
    if (antigo && antigo !== q) {
      antigo.classList.remove('ativo'); antigo.classList.add('saindo');
      clearTimeout(antigo._fim); antigo._fim = setTimeout(() => antigo.classList.remove('saindo'), 1100);
    }
    q.classList.remove('saindo'); clearTimeout(q._fim);
    if (antigo !== q) { void q.offsetWidth; q.classList.add('ativo'); }
    cliente.textContent = q.dataset.cliente;
    tipo.textContent = ingles() ? q.dataset.tipoEn : q.dataset.tipo;
    quadros.forEach(x => { const v = x.querySelector('video'); if (!v) return;
      if (x === q && visivel && !calmo) { v.preload = 'auto'; v.play().catch(() => {}); } else if (x !== antigo) v.pause(); });
    if (antigo && antigo !== q) setTimeout(() => { const v = antigo.querySelector('video'); if (v && !antigo.classList.contains('ativo')) v.pause(); }, 1100);
  };

  const marcarPilar = () => itens.forEach((el, i) => {
    el.classList.toggle('ativo', i === g);
    el.querySelector('.sv-cabeca').setAttribute('aria-expanded', i === g);
    el.classList.remove('contando');
  });

  const contar = () => {
    if (segurando || calmo) return;
    const total = doGrupo(g).slice(k).reduce((s, q) => s + +q.dataset.tempo, 0);
    const el = itens[g]; el.style.setProperty('--dur', total + 'ms');
    el.classList.remove('contando'); void el.offsetWidth; el.classList.add('contando');
  };

  const agendar = () => {
    clearTimeout(timer);
    if (!visivel || calmo) return;
    const lista = doGrupo(g);
    timer = setTimeout(() => {
      k++;
      if (k >= lista.length) {
        k = 0;
        if (!segurando) { g = (g + 1) % itens.length; marcarPilar(); contar(); }
      }
      mostrar(doGrupo(g)[k]); agendar();
    }, +lista[k].dataset.tempo);
  };

  const irPara = i => {
    if (i === g) return;
    g = i; k = 0; marcarPilar(); mostrar(doGrupo(g)[0]); contar(); agendar();
  };

  itens.forEach((el, i) => {
    const cab = el.querySelector('.sv-cabeca');
    el.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') { segurando = true; irPara(i); el.classList.remove('contando'); } });
    cab.addEventListener('click', () => irPara(i));
  });
  sec.querySelector('.sv-lista').addEventListener('pointerleave', () => { if (!segurando) return; segurando = false; contar(); });
  new IntersectionObserver(([e]) => {
    visivel = e.isIntersecting;
    if (visivel) { mostrar(doGrupo(g)[k]); contar(); agendar(); }
    else { clearTimeout(timer); quadros.forEach(x => { const v = x.querySelector('video'); v && v.pause(); }); }
  }, { threshold: .25 }).observe(sec);
})();

/* depoimentos: cursor redondo com seta (clique avança ou volta), arrastar com o mouse e contador */
(() => {
  const trilho = document.querySelector('.depo-trilho');
  if (!trilho) return;
  const sec = trilho.closest('.depoimentos');
  const cursor = sec.querySelector('.depo-cursor');
  const cards = [...trilho.querySelectorAll('.depo-card')];
  const num = sec.querySelector('.depo-contador b');
  const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const base = () => cards[0].offsetLeft;
  const atual = () => {
    if (trilho.scrollLeft + trilho.clientWidth >= trilho.scrollWidth - 4) return cards.length - 1;
    const x = trilho.scrollLeft;
    return cards.reduce((m, c, i) => Math.abs(c.offsetLeft - base() - x) < Math.abs(cards[m].offsetLeft - base() - x) ? i : m, 0);
  };
  const ir = i => {
    i = Math.max(0, Math.min(cards.length - 1, i));
    trilho.scrollTo({ left: cards[i].offsetLeft - base(), behavior: calmo ? 'auto' : 'smooth' });
  };
  trilho.addEventListener('scroll', () => { num.textContent = atual() + 1; }, { passive: true });

  // visor: segue o mouse; metade esquerda volta, metade direita avança
  let volta = false;
  seguidor(trilho, {
    aoEntrar: () => sec.classList.add('com-cursor'),
    aoSair: () => sec.classList.remove('com-cursor'),
    desenhar: (x, y, c) => {
      cursor.style.translate = `${c.left + x}px ${c.top + y}px`;
      const v = x < c.width / 2;
      if (v !== volta) { volta = v; cursor.classList.toggle('volta', volta); }
    }
  });

  let inicio = null, origem = 0, moveu = false;
  trilho.addEventListener('pointerdown', e => {
    if (e.pointerType !== 'mouse' || e.button !== 0) return;
    inicio = e.clientX; origem = trilho.scrollLeft; moveu = false;
    cursor.classList.add('apertado');
  });
  addEventListener('pointermove', e => {
    if (inicio === null) return;
    const dx = e.clientX - inicio;
    if (!moveu && Math.abs(dx) > 5) { moveu = true; trilho.classList.add('arrastando'); }
    if (moveu) trilho.scrollLeft = origem - dx;
  });
  addEventListener('pointerup', () => {
    if (inicio === null) return;
    inicio = null;
    cursor.classList.remove('apertado');
    trilho.classList.remove('arrastando');
    if (moveu) ir(atual()); else ir(atual() + (volta ? -1 : 1));
  });
  trilho.addEventListener('keydown', e => {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
    e.preventDefault();
    ir(atual() + (e.key === 'ArrowRight' ? 1 : -1));
  });
})();

/* chamada final: um formulário em frase. A pessoa completa "Oi, meu nome é ___" com nome,
   e-mail e/ou telefone; ao enviar, o botão vira um círculo, desenha um check, a frase sobe
   desfocando e o agradecimento entra palavra por palavra.
   O envio usa window.Envio (Web3Forms, definido no topo deste arquivo). */
(() => {
  const sec = document.querySelector('.chamada');
  if (!sec) return;
  new IntersectionObserver(([e], o) => { if (e.isIntersecting) { sec.classList.add('visivel'); o.disconnect(); } }, { threshold: .25 }).observe(sec);

  const form = sec.querySelector('.frase-form'), obrigado = sec.querySelector('.frase-obrigado');
  const titulo = obrigado.querySelector('.frase-obrigado-titulo');
  const botao = form.querySelector('.frase-enviar'), status = form.querySelector('.frase-status');
  const campos = [...form.querySelectorAll('.campo')];
  const pega = n => form.elements[n];
  const calmo = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const en = () => document.documentElement.lang.startsWith('en');
  const espera = ms => new Promise(r => setTimeout(r, calmo() ? 0 : ms));

  // o campo cresce com o que é digitado (ou com o placeholder, se vazio)
  const medir = c => { const i = c.querySelector('input'); c.dataset.valor = i.value || i.placeholder; c.classList.toggle('cheio', !!i.value); };
  const longo = form.elements.projeto;   // só na página de contato: o texto do projeto
  const placeholders = () => {
    campos.forEach(c => { const i = c.querySelector('input'); i.placeholder = en() ? i.dataset.enPh : i.dataset.ptPh; medir(c); });
    if (longo) longo.placeholder = en() ? longo.dataset.enPh : longo.dataset.ptPh;
  };
  const crescer = () => { longo.style.height = 'auto'; longo.style.height = longo.scrollHeight + 'px'; };
  if (longo) {
    longo.addEventListener('input', () => { crescer(); longo.closest('.campo-bloco').classList.remove('erro'); status.textContent = ''; });
    addEventListener('resize', crescer);
    requestAnimationFrame(crescer);
  }
  placeholders();
  new MutationObserver(placeholders).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });

  // telefone brasileiro ganha máscara (41) 99999-9999 enquanto digita; em inglês fica livre
  pega('telefone').addEventListener('input', e => {
    if (en()) return;
    const d = e.target.value.replace(/\D/g, '').slice(0, 11);
    e.target.value = d.length < 3 ? d.replace(/^(\d+)/, d ? '($1' : '')
      : d.length < 7 ? `(${d.slice(0, 2)}) ${d.slice(2)}`
      : `(${d.slice(0, 2)}) ${d.slice(2, d.length - 4)}-${d.slice(-4)}`;
  });
  campos.forEach(c => c.querySelector('input').addEventListener('input', () => { medir(c); c.classList.remove('erro'); status.textContent = ''; }));

  const avisa = (campo, pt, ing) => {
    status.textContent = en() ? ing : pt;
    const c = campo.closest('.campo, .campo-bloco'); c.classList.remove('erro'); void c.offsetWidth; c.classList.add('erro');
    campo.focus();
    return false;
  };
  const valida = () => {
    const nome = pega('nome').value.trim(), email = pega('email').value.trim(), tel = pega('telefone').value.replace(/\D/g, '');
    if (nome.length < 2) return avisa(pega('nome'), 'Falta só o seu nome.', 'Just missing your name.');
    if (!email && !tel) return avisa(pega('email'), 'Deixe um e-mail ou um telefone para a gente responder.', 'Leave an email or a phone so we can reply.');
    if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return avisa(pega('email'), 'Esse e-mail parece incompleto.', 'That email looks incomplete.');
    if (tel && tel.length < 10) return avisa(pega('telefone'), 'Confira o telefone, com DDD.', 'Check the phone number.');
    if (longo && longo.hasAttribute('data-obrigatorio') && longo.value.trim().length < 3) return avisa(longo, 'Conte um pouco sobre o projeto.', 'Tell us a little about the project.');
    return true;
  };

  const manda = dados => window.Envio && typeof window.Envio.manda === 'function'
    ? window.Envio.manda(dados)
    : Promise.resolve(false);   // sem o módulo de envio, nunca finge que enviou

  const agradece = nome => {
    const primeiro = nome.split(/\s+/)[0];
    const frase = en()
      ? [`Thanks, ${primeiro}.`, { t: 'We got your message.', apagado: true }]
      : [`Obrigado, ${primeiro}.`, { t: 'Recebemos o seu contato.', apagado: true }];
    let i = 0;
    titulo.innerHTML = frase.map(parte => {
      const t = typeof parte === 'string' ? parte : parte.t;
      const cls = typeof parte === 'string' ? 'p' : 'p apagado';
      return t.split(' ').map(w => `<span class="${cls}" style="--i:${i++}">${w.replace(/[<>&]/g, '')}</span>`).join(' ');
    }).join(' ');
    obrigado.hidden = false;
    requestAnimationFrame(() => requestAnimationFrame(() => obrigado.classList.add('ativo')));
    obrigado.focus({ preventScroll: true });
  };

  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (botao.classList.contains('enviando') || !valida()) return;
    status.textContent = '';
    botao.style.width = botao.offsetWidth + 'px';
    void botao.offsetWidth;
    botao.style.width = '48px';
    botao.classList.add('enviando');
    const nome = pega('nome').value.trim();
    const [ok] = await Promise.all([
      manda(Object.assign(
        { subject: sec.dataset.assunto || 'Novo contato pelo site (home)', from_name: 'Site Slowexe', name: nome, email: pega('email').value.trim(), phone: pega('telefone').value.trim(), origem: sec.dataset.origem || 'home, chamada final' },
        longo ? { projeto: longo.value.trim() } : {}
      )),
      espera(900)
    ]);
    if (!ok) {
      botao.classList.remove('enviando');
      botao.style.width = '';
      status.innerHTML = en()
        ? 'Could not send right now. Try again or write to <a class="linha-link" href="mailto:hello@slowexe.com">hello@slowexe.com</a>.'
        : 'Não deu para enviar agora. Tente de novo ou escreva para <a class="linha-link" href="mailto:hello@slowexe.com">hello@slowexe.com</a>.';
      return;
    }
    botao.classList.add('enviado');
    await espera(750);
    form.classList.add('saindo');
    sec.classList.add('enviada');
    await espera(350);
    agradece(nome);
    await espera(400);
    form.setAttribute('aria-hidden', 'true'); form.inert = true;
  });
})();


/* menu em pílula: a marca preta desliza até o item sob o mouse (ou com foco) e volta para a página atual ao sair */
(() => {
  const nav = document.querySelector('.pilula');
  if (!nav) return;
  const marca = nav.querySelector('.pilula-marca'), links = [...nav.querySelectorAll('a')];
  const atual = links.find(a => a.hasAttribute('aria-current')) || links.find(a => a.classList.contains('ativo')) || links[0];
  const ir = alvo => {
    if (!alvo.offsetWidth) alvo = atual;   // item escondido (ex.: Contato só aparece no celular)
    marca.style.width = alvo.offsetWidth + 'px';
    marca.style.height = alvo.offsetHeight + 'px';
    marca.style.translate = `${alvo.offsetLeft}px ${alvo.offsetTop}px`;
    links.forEach(a => a.classList.toggle('alvo', a === alvo));
  };
  links.forEach(a => { a.addEventListener('pointerenter', () => ir(a)); a.addEventListener('focus', () => ir(a)); });
  nav.addEventListener('pointerleave', () => ir(atual));
  nav.addEventListener('focusout', e => { if (!nav.contains(e.relatedTarget)) ir(atual); });
  // a troca de idioma muda a largura dos itens
  new MutationObserver(() => ir(atual)).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
  addEventListener('resize', () => ir(atual));
  document.fonts.ready.then(() => { ir(atual); setTimeout(() => nav.classList.add('pronta'), 60); });
})();

/* página de projetos: filtros em pílula. A marca desliza até o filtro (com o mouse ou ao escolher);
   ao trocar, a grade some de leve, os cards são filtrados e ela volta */
(() => {
  const caixa = document.querySelector('.filtros'), grade = document.querySelector('.pg-grade');
  if (!caixa || !grade) return;
  const marca = caixa.querySelector('.filtros-marca'), botoes = [...caixa.querySelectorAll('button')];
  const obras = [...grade.querySelectorAll('.obra')];
  const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let atual = botoes.find(b => b.getAttribute('aria-pressed') === 'true');
  const ir = b => {
    marca.style.width = b.offsetWidth + 'px';
    marca.style.height = b.offsetHeight + 'px';
    marca.style.translate = `${b.offsetLeft}px ${b.offsetTop}px`;
    botoes.forEach(o => o.classList.toggle('alvo', o === b));
  };
  const filtrar = f => obras.forEach(o => { o.hidden = f !== 'todos' && !o.dataset.filtros.split(' ').includes(f); });
  botoes.forEach(b => {
    b.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') ir(b); });
    b.addEventListener('click', () => {
      if (b === atual) return;
      atual.setAttribute('aria-pressed', 'false'); b.setAttribute('aria-pressed', 'true'); atual = b; ir(b);
      if (calmo) return filtrar(b.dataset.filtro);
      grade.classList.add('trocando');
      setTimeout(() => { filtrar(b.dataset.filtro); grade.classList.remove('trocando'); }, 320);
    });
  });
  caixa.addEventListener('pointerleave', () => ir(atual));
  new MutationObserver(() => ir(atual)).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
  addEventListener('resize', () => ir(atual));
  document.fonts.ready.then(() => { ir(atual); setTimeout(() => caixa.classList.add('pronta'), 60); });
})();

/* rodapé preso: só fica visível quando o fim do conteúdo está a menos de uma tela de distância.
   Checa no scroll (uma leitura por quadro, no máximo), sem depender do IntersectionObserver */
(() => {
  const rodape = document.querySelector('.rodape'), main = document.querySelector('main');
  if (!rodape || !main) return;
  let pedido = 0;
  const pagina = document.querySelector('.pagina') || main;
  const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const checa = () => {
    pedido = 0;
    // rodapé mais alto que a tela (celular, notebook baixo) não pode ficar preso: o topo dele (símbolo e assinatura) nunca apareceria
    rodape.classList.toggle('alto', rodape.offsetHeight > innerHeight);
    rodape.classList.toggle('perto', main.getBoundingClientRect().bottom < innerHeight * 2);
    // o conteúdo do rodapé entra quando ele começa a aparecer de verdade, não antes
    if (quieto || pagina.getBoundingClientRect().bottom < innerHeight - 120) rodape.classList.add('revelado');
  };
  const agenda = () => { if (!pedido) pedido = requestAnimationFrame(checa); };
  addEventListener('scroll', agenda, { passive: true });
  addEventListener('resize', agenda);
  checa();
})();
/* serviços: cada área fica presa quando o fim dela chega ao pé da tela; a próxima sobe por cima
   e o conteúdo do card de baixo some aos poucos, como uma página virando */
(() => {
  const areas = [...document.querySelectorAll('.area')];
  if (!areas.length) return;
  const largo = matchMedia('(min-width: 861px)');
  let pedido = 0;
  const medir = () => areas.forEach(a => { a.style.top = largo.matches ? Math.min(0, innerHeight - a.offsetHeight) + 'px' : ''; });
  const pintar = () => {
    pedido = 0;
    if (!largo.matches) return;
    areas.forEach((a, i) => {
      const prox = areas[i + 1];
      if (!prox) return;
      const t = prox.getBoundingClientRect().top;
      const p = Math.min(1, Math.max(0, 1 - t / innerHeight));
      a.style.setProperty('--cobre', p.toFixed(3));
    });
  };
  const agenda = () => { if (!pedido) pedido = requestAnimationFrame(pintar); };
  medir(); pintar();
  // o site do card de Sites rola dentro da janela quando o card entra na tela
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(itens => itens.forEach(i => { if (i.isIntersecting) { i.target.classList.add('em-cena'); io.unobserve(i.target); } }), { threshold: .5 });
    areas.forEach(a => io.observe(a));
  } else areas.forEach(a => a.classList.add('em-cena'));
  addEventListener('scroll', agenda, { passive: true });
  addEventListener('resize', () => { medir(); agenda(); });
  largo.addEventListener('change', () => { medir(); areas.forEach(a => a.style.removeProperty('--cobre')); agenda(); });
  if (document.fonts) document.fonts.ready.then(() => { medir(); agenda(); });
})();

/* serviços: setores. Com o mouse em um setor, a foto do projeto sobe à esquerda e os outros nomes apagam */
(() => {
  const lista = document.querySelector('.setores-lista'), foto = document.querySelector('.setores-foto');
  if (!lista || !foto || !matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  const quadros = [...foto.children], itens = [...lista.querySelectorAll('li')];
  const videoDe = q => q.matches('video') ? q : q.querySelector('video');
  // só o vídeo à mostra toca; os outros ficam parados (e só carregam quando aparecem pela primeira vez)
  let visivel = false;
  const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;   // com "reduzir movimento", fica a capa parada
  const mostra = i => quadros.forEach(q => {
    const on = q.dataset.i === String(i), v = videoDe(q);
    q.classList.toggle('ativo', on);
    if (!v) return;
    if (on && visivel && !calmo) { if (v.preload === 'none') v.preload = 'auto'; v.muted = true; v.play().catch(() => {}); } else v.pause();
  });
  let atual = 0;
  itens.forEach(li => li.addEventListener('pointerenter', () => {
    lista.classList.add('focando');
    itens.forEach(x => x.classList.toggle('ativo', x === li));
    atual = li.dataset.i; mostra(atual);
  }));
  // ao sair, os nomes voltam e o último vídeo fica (o primeiro já aparece ao abrir, para o lado não ficar vazio)
  lista.addEventListener('pointerleave', () => {
    lista.classList.remove('focando');
    itens.forEach(x => x.classList.remove('ativo'));
  });
  if ('IntersectionObserver' in window) new IntersectionObserver(([e]) => { visivel = e.isIntersecting; mostra(atual); }, { threshold: .2 }).observe(foto);
  else { visivel = true; mostra(atual); }
})();

/* scroll suave: a roda do mouse (ou o trackpad) define um alvo e a página desliza até ele, desacelerando
   no fim, como nos sites com Lenis. No toque o scroll continua o nativo do aparelho, que já tem inércia;
   com "reduzir movimento" ligado, nada muda. Links internos (#marca, #sites...) também deslizam */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  const raiz = document.documentElement;
  const suavidade = .085;            // quanto do caminho anda a cada quadro (menor = mais macio)
  let alvo = scrollY, atual = scrollY, rodando = false, ultimo = 0;
  const limite = () => raiz.scrollHeight - innerHeight;
  // elementos com scroll próprio (ex.: listas que rolam) continuam com o scroll deles
  const temScrollProprio = el => {
    for (let n = el; n && n !== document.body && n !== raiz; n = n.parentElement) {
      if (n.scrollHeight > n.clientHeight + 1 && /(auto|scroll)/.test(getComputedStyle(n).overflowY)) return true;
    }
    return false;
  };
  const passo = t => {
    const dt = ultimo ? Math.min(64, t - ultimo) : 16.67; ultimo = t;
    atual += (alvo - atual) * (1 - Math.pow(1 - suavidade, dt / 16.67));
    if (Math.abs(alvo - atual) < .4) { atual = alvo; rodando = false; ultimo = 0; }
    scrollTo({ top: atual, behavior: 'instant' });
    if (rodando) requestAnimationFrame(passo);
  };
  const ir = y => {
    if (!rodando) atual = scrollY;
    alvo = Math.max(0, Math.min(limite(), y));
    if (!rodando) { rodando = true; requestAnimationFrame(passo); }
  };
  addEventListener('wheel', e => {
    if (e.ctrlKey || e.defaultPrevented || Math.abs(e.deltaX) > Math.abs(e.deltaY) || temScrollProprio(e.target)) return;
    e.preventDefault();
    const d = e.deltaMode === 1 ? e.deltaY * 40 : e.deltaMode === 2 ? e.deltaY * innerHeight : e.deltaY;
    ir((rodando ? alvo : scrollY) + d);
  }, { passive: false });
  // se a página rolar por outro meio (teclado, barra de rolagem, busca), o alvo acompanha
  addEventListener('scroll', () => { if (!rodando) alvo = atual = scrollY; }, { passive: true });
  addEventListener('keydown', () => { rodando = false; ultimo = 0; });
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]');
    if (!a || a.getAttribute('href').length < 2 || e.metaKey || e.ctrlKey) return;
    const el = document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)));
    if (!el) return;
    e.preventDefault();
    ir(el.getBoundingClientRect().top + scrollY - (parseFloat(getComputedStyle(el).scrollMarginTop) || 0));
    history.replaceState(null, '', a.getAttribute('href'));
  });
})();

/* contato: os desenhos das etapas só animam enquanto a lista está na tela */
(() => {
  const lista = document.querySelector('.etapas-lista');
  if (!lista || !('IntersectionObserver' in window)) return;
  new IntersectionObserver(([e]) => lista.classList.toggle('rodando', e.isIntersecting), { rootMargin: '80px' }).observe(lista);
})();

/* entrada das seções: cada bloco sobe e aparece quando chega na tela, em sequência dentro da mesma leva.
   A abertura de cada página e a chamada final já têm animação própria */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  const blocos = [...document.querySelectorAll([
    '.apresentacao .rotulo', '.sobre-texto', '.clientes .rotulo', '.esteira',
    '.abertura > *', '.obra', '.sv-grade', '.depo-trilho',
    '.area-topo > *', '.area-texto', '.area-midia',
    '.setores-lado .rotulo', '.setores-foto', '.setores-lista li',
    '[data-revela]'
  ].join(','))];
  blocos.forEach(b => b.classList.add('revela'));
  const io = new IntersectionObserver(itens => {
    itens.filter(i => i.isIntersecting).map(i => i.target)
      .sort((a, b) => (a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING) ? -1 : 1)
      .forEach((b, k) => {
        b.style.transitionDelay = Math.min(k, 7) * 80 + 'ms';
        b.classList.add('visto');
        io.unobserve(b);
        setTimeout(() => { b.style.transitionDelay = ''; }, 1400 + k * 80);
      });
  }, { rootMargin: '0px 0px -10% 0px' });
  blocos.forEach(b => io.observe(b));
})();
