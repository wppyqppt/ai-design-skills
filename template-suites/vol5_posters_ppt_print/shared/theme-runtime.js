/* Vol 5 Shared Runtime: Brand JSON Skinning, data-slot Editing & Print/Export */
(function () {
  window.V5_BRANDS = {
  "swiss_editorial": {
    "id": "swiss_editorial",
    "name": "瑞士编辑 · Swiss Editorial",
    "mode": "light",
    "colors": {
      "bg": "#F7F5F0",
      "surface": "#FFFFFF",
      "surface_alt": "#EFECE6",
      "ink": "#141413",
      "ink_muted": "#5A5853",
      "accent": "#D9381E",
      "accent_2": "#1D4ED8",
      "accent_contrast": "#FFFFFF",
      "border": "#141413",
      "border_subtle": "rgba(20, 20, 19, 0.16)"
    },
    "typography": {
      "display": "'Noto Sans SC', 'Helvetica Neue', 'Arial', sans-serif",
      "serif": "'Noto Serif SC', 'Songti SC', Georgia, serif",
      "mono": "'JetBrains Mono', 'SFMono-Regular', Menlo, monospace"
    },
    "brand_meta": {
      "org": "ATELIER HELVETICA",
      "tagline": "DESIGN · ARCHITECTURE · PUBLISHING",
      "website": "atelier-helvetica.design",
      "email": "studio@atelier-helvetica.design"
    }
  },
  "celadon_day": {
    "id": "celadon_day",
    "name": "宋韵天青昼 · Celadon Day",
    "mode": "light",
    "colors": {
      "bg": "#F5F2EA",
      "surface": "#FBF9F4",
      "surface_alt": "#EAE5D9",
      "ink": "#222A28",
      "ink_muted": "#5E6B66",
      "accent": "#B83B2A",
      "accent_2": "#5B7D73",
      "accent_contrast": "#FBF9F4",
      "border": "#222A28",
      "border_subtle": "rgba(34, 42, 40, 0.16)"
    },
    "typography": {
      "display": "'Noto Serif SC', 'Songti SC', Georgia, serif",
      "serif": "'Noto Serif SC', 'Songti SC', Georgia, serif",
      "mono": "'JetBrains Mono', Menlo, monospace"
    },
    "brand_meta": {
      "org": "青瓷雅集 · CELADON STUDIO",
      "tagline": "格物致知 · 东方器物与文化出版",
      "website": "celadon.studio",
      "email": "curate@celadon.studio"
    }
  },
  "celadon_night": {
    "id": "celadon_night",
    "name": "宋韵青瓷夜 · Celadon Night",
    "mode": "dark",
    "colors": {
      "bg": "#111918",
      "surface": "#182321",
      "surface_alt": "#1F2D2B",
      "ink": "#ECEAE2",
      "ink_muted": "#9AA8A3",
      "accent": "#C8A86B",
      "accent_2": "#7CA99C",
      "accent_contrast": "#111918",
      "border": "#7CA99C",
      "border_subtle": "rgba(236, 234, 226, 0.16)"
    },
    "typography": {
      "display": "'Noto Serif SC', 'Songti SC', Georgia, serif",
      "serif": "'Noto Serif SC', 'Songti SC', Georgia, serif",
      "mono": "'JetBrains Mono', Menlo, monospace"
    },
    "brand_meta": {
      "org": "青瓷雅集 · CELADON NIGHT",
      "tagline": "夜游宋韵 · 典藏与策展",
      "website": "celadon.studio",
      "email": "curate@celadon.studio"
    }
  },
  "obsidian_luxury": {
    "id": "obsidian_luxury",
    "name": "暗场奢品 · Obsidian Luxury",
    "mode": "dark",
    "colors": {
      "bg": "#080808",
      "surface": "#121212",
      "surface_alt": "#1B1B1B",
      "ink": "#F4F0E8",
      "ink_muted": "#9D968A",
      "accent": "#C9A96E",
      "accent_2": "#E5D3B3",
      "accent_contrast": "#080808",
      "border": "rgba(201, 169, 110, 0.45)",
      "border_subtle": "rgba(244, 240, 232, 0.14)"
    },
    "typography": {
      "display": "'Noto Serif SC', 'Didot', 'Bodoni MT', Georgia, serif",
      "serif": "'Noto Serif SC', 'Didot', Georgia, serif",
      "mono": "'JetBrains Mono', Menlo, monospace"
    },
    "brand_meta": {
      "org": "MAISON NOIR GENÈVE",
      "tagline": "HAUTE HORLOGERIE · PARFUMS",
      "website": "maisonnoir.ch",
      "email": "concierge@maisonnoir.ch"
    }
  },
  "vibrant_campaign": {
    "id": "vibrant_campaign",
    "name": "高能营销 · Vibrant Campaign",
    "mode": "dark",
    "colors": {
      "bg": "#0D0E12",
      "surface": "#171923",
      "surface_alt": "#222536",
      "ink": "#F8FAFC",
      "ink_muted": "#A1A9C0",
      "accent": "#C8FF00",
      "accent_2": "#FF4D00",
      "accent_contrast": "#0D0E12",
      "border": "#C8FF00",
      "border_subtle": "rgba(248, 250, 252, 0.18)"
    },
    "typography": {
      "display": "'Noto Sans SC', 'Impact', 'Helvetica Neue', sans-serif",
      "serif": "'Noto Serif SC', Georgia, serif",
      "mono": "'JetBrains Mono', Menlo, monospace"
    },
    "brand_meta": {
      "org": "PULSE LABS",
      "tagline": "NEXT-GEN CREATIVE CAMPAIGN",
      "website": "pulselabs.io",
      "email": "hello@pulselabs.io"
    }
  },
  "rams_industrial": {
    "id": "rams_industrial",
    "name": "博朗工业 · Rams Industrial",
    "mode": "light",
    "colors": {
      "bg": "#ECEAE5",
      "surface": "#F6F5F1",
      "surface_alt": "#E0DDD6",
      "ink": "#1C1C1A",
      "ink_muted": "#62605A",
      "accent": "#EA580C",
      "accent_2": "#2E7D32",
      "accent_contrast": "#FFFFFF",
      "border": "#1C1C1A",
      "border_subtle": "rgba(28, 28, 26, 0.18)"
    },
    "typography": {
      "display": "'Noto Sans SC', 'Helvetica Neue', Arial, sans-serif",
      "serif": "'Noto Serif SC', Georgia, serif",
      "mono": "'JetBrains Mono', Menlo, monospace"
    },
    "brand_meta": {
      "org": "BRAUNFORM STUDIO",
      "tagline": "LESS, BUT BETTER · INDUSTRIAL DESIGN",
      "website": "braunform.de",
      "email": "spec@braunform.de"
    }
  }
};

  function applyBrand(brandObj) {
    if (!brandObj || !brandObj.colors) return;
    const root = document.documentElement;
    const c = brandObj.colors;
    const map = {
      '--bg': c.bg,
      '--surface': c.surface,
      '--surface-alt': c.surface_alt,
      '--ink': c.ink,
      '--ink-muted': c.ink_muted,
      '--accent': c.accent,
      '--accent-2': c.accent_2,
      '--accent-contrast': c.accent_contrast,
      '--border': c.border,
      '--border-subtle': c.border_subtle
    };
    Object.entries(map).forEach(([k, v]) => {
      if (v) root.style.setProperty(k, v);
    });
    if (brandObj.typography) {
      if (brandObj.typography.display) root.style.setProperty('--font-display', brandObj.typography.display);
      if (brandObj.typography.serif) root.style.setProperty('--font-serif', brandObj.typography.serif);
      if (brandObj.typography.mono) root.style.setProperty('--font-mono', brandObj.typography.mono);
    }
    root.setAttribute('data-brand', brandObj.id || 'custom');
    root.setAttribute('data-brand-mode', brandObj.mode || 'light');
  }

  async function loadBrandById(id) {
    if (window.V5_BRANDS[id]) {
      applyBrand(window.V5_BRANDS[id]);
    }
    try {
      const resp = await fetch('../brands/' + id + '.json');
      if (resp.ok) {
        const data = await resp.json();
        applyBrand(data);
      }
    } catch (_) {
      // file:// fallback already applied from window.V5_BRANDS
    }
  }

  function initToolbar() {
    const metaId = document.body.getAttribute('data-template-id') || 'V5';
    const defaultBrand = document.body.getAttribute('data-default-brand') || '';
    const params = new URLSearchParams(window.location.search);
    const paramBrand = params.get('brand');

    if (paramBrand) {
      loadBrandById(paramBrand);
    } else if (defaultBrand && window.V5_BRANDS[defaultBrand]) {
      applyBrand(window.V5_BRANDS[defaultBrand]);
    }

    if (params.get('embed') === '1') {
      document.documentElement.classList.add('v5-embed');
      return;
    }

    const bar = document.createElement('div');
    bar.className = 'v5-toolbar';

    const badge = document.createElement('span');
    badge.className = 'v5-badge';
    badge.textContent = metaId;
    bar.appendChild(badge);

    const sel = document.createElement('select');
    sel.title = '一键切换 brands/*.json 品牌皮肤';
    const optDefault = document.createElement('option');
    optDefault.value = '';
    optDefault.textContent = '默认原生配色';
    sel.appendChild(optDefault);

    Object.values(window.V5_BRANDS).forEach((b) => {
      const opt = document.createElement('option');
      opt.value = b.id;
      opt.textContent = b.name;
      if ((paramBrand || defaultBrand) === b.id) opt.selected = true;
      sel.appendChild(opt);
    });

    sel.addEventListener('change', (e) => {
      if (!e.target.value) {
        window.location.search = '';
      } else {
        loadBrandById(e.target.value);
      }
    });
    bar.appendChild(sel);

    // Import custom brands/*.json
    const fileInput = document.createElement('input');
    fileInput.type = 'file';
    fileInput.accept = '.json';
    fileInput.style.display = 'none';
    fileInput.addEventListener('change', (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        try {
          applyBrand(JSON.parse(reader.result));
        } catch (err) {
          alert('JSON 解析失败：' + err.message);
        }
      };
      reader.readAsText(file);
    });
    document.body.appendChild(fileInput);

    const btnImport = document.createElement('button');
    btnImport.textContent = '导入 Brand JSON';
    btnImport.addEventListener('click', () => fileInput.click());
    bar.appendChild(btnImport);

    // Toggle inline editing for all data-slot elements
    let editing = false;
    const btnEdit = document.createElement('button');
    btnEdit.textContent = '编辑文字槽位';
    btnEdit.addEventListener('click', () => {
      editing = !editing;
      btnEdit.classList.toggle('active', editing);
      btnEdit.textContent = editing ? '完成编辑 (data-slot)' : '编辑文字槽位';
      document.querySelectorAll('[data-slot]').forEach((el) => {
        el.contentEditable = editing ? 'true' : 'false';
        el.classList.toggle('v5-editing', editing);
      });
    });
    bar.appendChild(btnEdit);

    // Export / Print PDF
    const btnPrint = document.createElement('button');
    btnPrint.textContent = '打印 / 导出 PDF (⌘P)';
    btnPrint.addEventListener('click', () => window.print());
    bar.appendChild(btnPrint);

    // Allow templates to append custom mode switches
    const customMount = document.createElement('span');
    customMount.id = 'v5-custom-controls';
    customMount.style.display = 'inline-flex';
    customMount.style.gap = '6px';
    bar.appendChild(customMount);

    document.body.appendChild(bar);
    window.dispatchEvent(new CustomEvent('v5:toolbar-ready', { detail: { mount: customMount } }));
  }

  // Programmatic slot injection helper: window.V5_SET_SLOTS({ title: "..." })
  window.V5_SET_SLOTS = function (dict) {
    Object.entries(dict || {}).forEach(([slot, value]) => {
      document.querySelectorAll('[data-slot="' + slot + '"]').forEach((el) => {
        el.textContent = value;
      });
    });
  };
  window.V5_APPLY_BRAND = applyBrand;

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initToolbar);
  } else {
    initToolbar();
  }
})();
