/* Landing page de sites (sites.html). O resto (idioma, menu, formulário, entradas) é o novo.js. */
(() => {
  // a esteira de sites e a rolagem dentro das janelas só rodam com a vitrine na tela
  const vitrine = document.querySelector('.lp-vitrine');
  if (vitrine && 'IntersectionObserver' in window)
    new IntersectionObserver(([e]) => {
      vitrine.classList.toggle('rodando', e.isIntersecting);
      vitrine.querySelectorAll('video').forEach(v => {
        if (e.isIntersecting && !matchMedia('(prefers-reduced-motion: reduce)').matches) v.play().catch(() => {});
        else v.pause();
      });
    }, { rootMargin: '100px' }).observe(vitrine);
  else if (vitrine) vitrine.classList.add('rodando');

  // dúvidas: abrir uma fecha a que estava aberta
  const perguntas = [...document.querySelectorAll('.lp-perguntas details')];
  perguntas.forEach(d => d.addEventListener('toggle', () => {
    if (d.open) perguntas.forEach(o => { if (o !== d) o.open = false; });
  }));
})();
