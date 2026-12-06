/* Universal Brand Token Bridge + Multi-Slide Controller */
window.applyBrandTokens = function (tokensOrVars) {
  if (!tokensOrVars || typeof tokensOrVars !== 'object') return;
  const vars = tokensOrVars.css_variables || tokensOrVars;
  const root = document.documentElement;
  Object.entries(vars).forEach(([k, v]) => {
    if (k.startsWith('--')) root.style.setProperty(k, String(v));
  });
};

window.activateSlide = function (slideIndex) {
  const slides = Array.from(document.querySelectorAll('[data-slide]'));
  if (!slides.length) return;
  const idx = Math.max(1, Math.min(slides.length, Number(slideIndex) || 1));
  slides.forEach((el) => {
    const isTarget = Number(el.getAttribute('data-slide')) === idx;
    el.classList.toggle('active', isTarget);
    el.style.display = isTarget ? '' : 'none';
  });
};

(function initSlidesFromQuery() {
  const slides = document.querySelectorAll('[data-slide]');
  if (!slides.length) return;
  const params = new URLSearchParams(window.location.search);
  window.activateSlide(params.get('slide') || '1');
})();
