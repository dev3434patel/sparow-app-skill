// Lists what a rendered page really shows: position, text, touch areas, glass, overflow. Returns plain data.
() => {
  const pinned = e => { while (e && e !== document.body && e !== document.documentElement) { if (/fixed|sticky/.test(getComputedStyle(e).position)) return true; e = e.parentElement; } return false; };
  const moves = e => { e = e.parentElement; while (e) { if ((e === document.body || e === document.documentElement) ? document.documentElement.scrollHeight > innerHeight + 2 : e.scrollHeight > e.clientHeight + 2 && /auto|scroll/.test(getComputedStyle(e).overflowY)) return e; e = e.parentElement; } return null; };
  // something that can scroll and lies under a bar is no fault, the finger moves it out
  const under = (el, x, y) => { if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) return false; const e = document.elementFromPoint(x, y); if (!e || e === el || el.contains(e) || e.contains(el)) return false; const m = moves(el); return !!m && !pinned(el) && (pinned(e) || !m.contains(e)); };
  const stuck = (el, x, y) => { if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) return false; const e = document.elementFromPoint(x, y); return !!e && e !== el && !el.contains(e) && !e.contains(el) && pinned(e) && !pinned(el) && !moves(el); };
  const W = innerWidth, H = innerHeight, out = [], ids = new Map();
  const tapSel = 'a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],[role=tab],[role=switch],[role=checkbox],[role=radio],[role=menuitem],[onclick],[tabindex]:not([tabindex="-1"])';
  const alpha = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return c === 'transparent' ? 0 : 1; const p = m[1].split(/[,/ ]+/).filter(Boolean); return p.length > 3 ? parseFloat(p[3]) : 1; };
  const name = el => { const l = el.getAttribute('aria-labelledby'); const viaId = l && l.split(/\s+/).map(i => document.getElementById(i)?.textContent || '').join(' ');
    const lab = el.labels && el.labels[0] && el.labels[0].textContent; const img = [...el.querySelectorAll('img[alt],svg[aria-label],svg title')].map(i => i.getAttribute('alt') || i.getAttribute('aria-label') || i.textContent).join(' ');
    return (viaId || el.getAttribute('aria-label') || lab || el.innerText || img || el.getAttribute('title') || el.value || '').trim().replace(/\s+/g, ' '); };
  const path = el => { let s = el.tagName.toLowerCase(); if (el.id) return s + '#' + el.id; const c = typeof el.className === 'string' ? el.className.trim().split(/\s+/)[0] : ''; if (c) s += '.' + c; const p = el.parentElement; if (p) { const same = [...p.children].filter(x => x.tagName === el.tagName); if (same.length > 1) s += ':' + (same.indexOf(el) + 1); } return s; };
  for (const el of document.querySelectorAll('body *')) {
    const s = getComputedStyle(el); if (s.visibility === 'hidden' || s.display === 'none' || +s.opacity === 0) continue;
    const r = el.getBoundingClientRect(); if (r.width < 3 || r.height < 3 || /inset\(50%|inset\(100%|circle\(0/.test(s.clipPath) || (s.clip && /rect\((0px|1px),? (0px|1px)/.test(s.clip))) continue;
    const own = [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim());
    const field = /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName) && !/^(checkbox|radio|range|color|file)$/.test(el.type);
    const ghost = e => { const z = getComputedStyle(e), b = e.getBoundingClientRect(); return +z.opacity === 0 || b.width < 3 || b.height < 3 || z.visibility === 'hidden' || z.display === 'none' || /inset\(50%|inset\(100%/.test(z.clipPath); };
    const tap = (el.matches(tapSel) || (el.tagName === 'LABEL' && el.control && /^(checkbox|radio|file)$/.test(el.control.type) && !el.control.disabled && ghost(el.control))) && !el.disabled && s.pointerEvents !== 'none' && el.getAttribute('aria-hidden') !== 'true';
    const blur = (s.backdropFilter || s.webkitBackdropFilter || 'none') !== 'none';
    const media = /^(IMG|VIDEO|CANVAS|PICTURE)$/.test(el.tagName) || /url\(/.test(s.backgroundImage) || (el.tagName.toLowerCase() === 'svg' && r.width * r.height > W * H * 0.25);
    const shadow = s.boxShadow !== 'none' ? s.boxShadow : '';
    const sizes = ['paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft', 'rowGap', 'columnGap', 'marginTop', 'marginBottom'].map(k => parseFloat(s[k])).filter(v => v > 0);
    if (!own.length && !field && !tap && !blur && !media && !shadow && !sizes.length && alpha(s.backgroundColor) < 0.05) continue;
    const n = { at: path(el), x: r.left, y: r.top, w: r.width, h: r.height };
    if (own.length || field) {
      const g = document.createRange(); let box = r; if (field) { const q = ['Left', 'Top', 'Right', 'Bottom'].map(k => parseFloat(s['border' + k + 'Width']) + parseFloat(s['padding' + k])); box = { left: r.left + q[0], top: r.top + q[1], width: Math.max(4, r.width - q[0] - q[2]), height: Math.max(4, r.height - q[1] - q[3]) }; box.bottom = box.top + box.height; }
      if (own.length) { g.setStart(own[0], 0); g.setEnd(own[own.length - 1], own[own.length - 1].length); const b = g.getBoundingClientRect(); if (b.width) box = b; }
      n.text = (own.map(t => t.textContent).join(' ') || el.value || el.placeholder || '').trim().replace(/\s+/g, ' ').slice(0, 80);
      if (n.text) { const clipX = s.overflowX !== 'visible' && el.scrollWidth > el.clientWidth + 1, clipY = s.overflowY === 'hidden' && el.scrollHeight > el.clientHeight + 2;
        Object.assign(n, { tx: box.left, ty: box.top, tw: box.width, th: box.height, font: parseFloat(s.fontSize), weight: +s.fontWeight || 400, color: el.namespaceURI?.endsWith('svg') ? s.fill : s.color, cut: !field && (clipX || clipY), under: under(el, box.left + box.width / 2, box.top + box.height / 2) || under(el, box.left + 2, box.bottom - 1), stuck: stuck(el, box.left + box.width / 2, box.top + box.height / 2) || stuck(el, box.left + 2, box.bottom - 2), dots: s.textOverflow === 'ellipsis' || (s.webkitLineClamp && s.webkitLineClamp !== 'none'), off: !!el.closest('[disabled],[aria-disabled=true]'), icon: /^[\p{Co}]+$/u.test(n.text) || /icon|material-symbols/i.test(s.fontFamily) }); }
    }
    if (tap) {
      n.tap = true; n.name = name(el).slice(0, 60); n.kind = el.tagName.toLowerCase() + (el.type ? ':' + el.type : '');
      n.inline = el.tagName === 'A' && s.display === 'inline' && !!el.parentElement && el.parentElement.innerText.trim().length > el.innerText.trim().length + 12;
      const lab = el.labels && el.labels[0]; const cx = r.left + r.width / 2, cy = r.top + r.height / 2; let x0 = r.left, x1 = r.right, y0 = r.top, y1 = r.bottom;
      const hits = (x, y) => { if (x < 0 || y < 0 || x >= W || y >= H) return false; const e = document.elementFromPoint(x, y); return !!e && (e === el || el.contains(e) || (lab && lab.contains(e))); };
      if (cx > 0 && cy > 0 && cx < W && cy < H) { while (cx - x0 < 40 && hits(x0 - 2, cy)) x0 -= 2; while (x1 - cx < 40 && hits(x1 + 2, cy)) x1 += 2; while (cy - y0 < 40 && hits(cx, y0 - 2)) y0 -= 2; while (y1 - cy < 40 && hits(cx, y1 + 2)) y1 += 2;
        n.covered = !hits(cx, cy) && !hits(r.left + 4, cy) && !hits(cx, r.top + 4); }
      n.under = under(el, cx, cy) || under(el, cx, r.bottom - 2) || under(el, cx, r.top + 2);
      if (!el.innerText?.trim() && ![...el.querySelectorAll('svg,img,path')].some(e => { const c = getComputedStyle(e); return e.tagName !== 'path' && c.visibility !== 'hidden' && c.display !== 'none' && +c.opacity > 0.05 && !(e.tagName === 'svg' && [...e.querySelectorAll('*')].length && [...e.querySelectorAll('*')].every(q => { const z = getComputedStyle(q); return /none|rgba\(0, 0, 0, 0\)/.test(z.stroke) && /none|rgba\(0, 0, 0, 0\)/.test(z.fill) || +z.opacity === 0; })) && !/rgba\(0, 0, 0, 0\)|transparent/.test(c.color); }) || field) { for (const e of [el, ...el.querySelectorAll('*')]) for (const q of [null, '::before', '::after']) { const c = getComputedStyle(e, q); if (q && (c.content === 'none' || c.content === 'normal')) continue; if (!n.edge && parseFloat(c.borderBottomWidth) > 0 && c.borderBottomStyle !== 'none' && alpha(c.borderBottomColor) > 0.05) { const b = e.getBoundingClientRect(); n.edge = c.borderBottomColor; n.edgeAt = [b.left, b.top, b.width, b.height]; n.edgeFill = c.backgroundColor; } } }
      if (lab && /^(checkbox|radio)$/.test(el.type)) { const b = lab.getBoundingClientRect(); x0 = Math.min(x0, b.left); x1 = Math.max(x1, b.right); y0 = Math.min(y0, b.top); y1 = Math.max(y1, b.bottom); }
      n.hit = [x0, y0, x1 - x0, y1 - y0]; let f = el; while (f && f !== document.body) { if (/fixed|sticky/.test(getComputedStyle(f).position)) { n.pinned = true; break; } f = f.parentElement; }
      for (const o of ['aria-pressed', 'aria-selected', 'aria-current', 'aria-checked']) if (el.getAttribute(o) && el.getAttribute(o) !== 'false') n.active = true;
    }
    if (blur) { n.blur = parseFloat((s.backdropFilter || s.webkitBackdropFilter).match(/blur\(([\d.]+)/)?.[1] || 0); n.nested = !!(el.parentElement && el.parentElement.closest && [...function* (e) { while (e && e !== document.body) { yield e; e = e.parentElement; } }(el.parentElement)].some(e => (getComputedStyle(e).backdropFilter || 'none') !== 'none')); n.group = el.parentElement ? [...el.parentElement.children].filter(c => c !== el && (getComputedStyle(c).backdropFilter || 'none') !== 'none' && c.className === el.className).length + 1 : 1; }
    if (media) n.media = true;
    if (shadow) n.shadow = shadow;
    n.fill = alpha(s.backgroundColor) > 0.05 ? s.backgroundColor : '';
    if (sizes.length) n.gaps = sizes;
    if (r.right > W + 1 && s.position !== 'fixed') { let p = el.parentElement, ok = false; while (p) { if (/auto|scroll|hidden|clip/.test(getComputedStyle(p).overflowX) && p !== document.body && p !== document.documentElement) { ok = true; break; } p = p.parentElement; } n.over = !ok; }
    out.push(n);
  }
  const css = [...document.styleSheets].flatMap(s => { try { return [...s.cssRules].map(r => r.cssText); } catch { return []; } }).join('\n');
  return { size: [W, H], page: [document.documentElement.scrollWidth, document.documentElement.scrollHeight], lang: document.documentElement.lang, zoomOff: /user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0)?\b/.test(document.querySelector('meta[name=viewport]')?.content || ''), calm: { motion: /prefers-reduced-motion/.test(css), glass: /prefers-reduced-transparency/.test(css), moves: /@keyframes|transition:/.test(css) }, nodes: out };
}
