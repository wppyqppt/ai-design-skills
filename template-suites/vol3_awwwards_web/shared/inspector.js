/* Vol.3 Universal Theme, Brand Token, FX Overlay & Keyboard Inspector (Shift+D) */
(function () {
  if (window.__VOL3_INSPECTOR_LOADED__) return;
  window.__VOL3_INSPECTOR_LOADED__ = true;

  const isSubpage = location.pathname.includes('/01_') || location.pathname.includes('/02_') || location.pathname.includes('/03_');
  const root = document.documentElement;
  if (!root.dataset.theme) root.dataset.theme = localStorage.getItem('vol3_theme') || 'dark';
  if (!root.dataset.brand) root.dataset.brand = localStorage.getItem('vol3_brand') || 'obsidian';

  const brands = [
    { id: 'obsidian', label: 'Obsidian' },
    { id: 'emerald', label: 'Emerald' },
    { id: 'vermilion', label: 'Vermilion' },
    { id: 'amber', label: 'Amber' },
    { id: 'acid', label: 'Acid' },
    { id: 'cobalt', label: 'Cobalt' }
  ];

  const toggle = document.createElement('button');
  toggle.id = 'vol3-inspector-toggle';
  toggle.type = 'button';
  toggle.setAttribute('aria-label', '打开设计系统调试浮窗 (Shift+D)');
  toggle.innerHTML = '<span>◆</span><span>Tokens · Shift+D</span>';

  const panel = document.createElement('aside');
  panel.id = 'vol3-inspector-panel';
  panel.setAttribute('aria-label', 'Design System Token Inspector');
  panel.innerHTML = `
    <div class="v3-row" style="margin-top:0">
      <strong style="font-size:13px">Design Token Inspector</strong>
      ${isSubpage ? '<a class="v3-link" href="../index.html">← 返回总览</a>' : '<span style="opacity:.6">Vol.3</span>'}
    </div>
    <div class="v3-row">
      <span>昼夜主题</span>
      <div>
        <button class="v3-chip" data-set-theme="dark">Dark</button>
        <button class="v3-chip" data-set-theme="light">Light</button>
      </div>
    </div>
    <div>
      <span style="opacity:.75">品牌 Token 预设</span>
      <div class="v3-chips" id="v3-brand-chips"></div>
    </div>
    <div class="v3-row" style="margin-top:12px">
      <span>叠层 FX</span>
      <div class="v3-chips" style="margin:0">
        <button class="v3-chip" data-fx="fx-grain">颗粒</button>
        <button class="v3-chip" data-fx="fx-paper">纸纹</button>
        <button class="v3-chip" data-fx="fx-grid">网格</button>
      </div>
    </div>
  `;

  document.addEventListener('DOMContentLoaded', () => {
    document.body.appendChild(toggle);
    document.body.appendChild(panel);

    const brandWrap = panel.querySelector('#v3-brand-chips');
    brands.forEach(b => {
      const btn = document.createElement('button');
      btn.className = 'v3-chip';
      btn.dataset.setBrand = b.id;
      btn.textContent = b.label;
      brandWrap.appendChild(btn);
    });

    function syncUI() {
      panel.querySelectorAll('[data-set-theme]').forEach(el => {
        el.classList.toggle('active', el.dataset.setTheme === root.dataset.theme);
      });
      panel.querySelectorAll('[data-set-brand]').forEach(el => {
        el.classList.toggle('active', el.dataset.setBrand === root.dataset.brand);
      });
      panel.querySelectorAll('[data-fx]').forEach(el => {
        el.classList.toggle('active', document.body.classList.contains(el.dataset.fx));
      });
    }

    toggle.addEventListener('click', () => {
      panel.classList.toggle('open');
      syncUI();
    });

    panel.addEventListener('click', (e) => {
      const t = e.target.closest('button');
      if (!t) return;
      if (t.dataset.setTheme) {
        root.dataset.theme = t.dataset.setTheme;
        localStorage.setItem('vol3_theme', t.dataset.setTheme);
      }
      if (t.dataset.setBrand) {
        root.dataset.brand = t.dataset.setBrand;
        localStorage.setItem('vol3_brand', t.dataset.setBrand);
      }
      if (t.dataset.fx) {
        document.body.classList.toggle(t.dataset.fx);
      }
      syncUI();
    });

    document.addEventListener('keydown', (e) => {
      if (e.shiftKey && e.key.toLowerCase() === 'd' && !['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) {
        e.preventDefault();
        panel.classList.toggle('open');
        syncUI();
      } else if (e.key === 'Escape' && panel.classList.contains('open')) {
        panel.classList.remove('open');
      }
    });

    syncUI();
  });
})();
