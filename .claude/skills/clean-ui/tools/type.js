// Type audit of what is on screen now. Prints only problems. Run with AUDIT=tools/type.js many.mjs
(() => {
  const P = {}, add = (k, e, x) => { (P[k] ??= new Map()); const c = e.closest('[id]')?.id || ''; const key = `${e.tagName.toLowerCase()}.${String(e.className.baseVal ?? e.className).split(' ').slice(0, 3).join('.')} #${c} ${x}`; if (!P[k].has(key)) P[k].set(key, (e.value || e.innerText || '').trim().slice(0, 40).replace(/\n/g, '/')); };
  const rgb = s => { const m = s.match(/[\d.]+/g).map(Number); if (s.startsWith('color(')) return [m[0] * 255, m[1] * 255, m[2] * 255, m[3] ?? 1]; return [m[0], m[1], m[2], m[3] ?? 1]; };
  const lum = c => { const f = v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const base = getComputedStyle(document.body).fontFamily.split(',')[0];
  const el = document.elementsFromPoint ? [...document.body.querySelectorAll('*')] : [];
  for (const e of el) {
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim()) || (/^(INPUT|TEXTAREA|SELECT)$/.test(e.tagName) && !/checkbox|radio|file|color|range|hidden/.test(e.type));
    if (!own || /^(SCRIPT|STYLE|OPTION|NOSCRIPT|TITLE)$/.test(e.tagName) || e.closest('.paper')) continue;
    const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2 || !e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    const x = Math.min(Math.max(r.x + r.width / 2, 1), innerWidth - 1), y = Math.min(Math.max(r.y + r.height / 2, 1), innerHeight - 1);
    const inView = r.y < innerHeight && r.bottom > 0 && r.x < innerWidth && r.right > 0;
    const top = document.elementFromPoint(x, y); if (inView && r.y + r.height / 2 < innerHeight && r.y + r.height / 2 > 0 && top && !e.contains(top) && !top.contains(e)) continue;
    const s = getComputedStyle(e), fs = parseFloat(s.fontSize), lh = parseFloat(s.lineHeight) / fs, t = (e.value || e.innerText || '');
    if (fs < 13) add('small', e, fs);
    if (fs % .5 && fs % 1 > .01) add('odd-size', e, fs.toFixed(2));
    if (+s.fontWeight > 600) add('heavy', e, s.fontWeight);
    if (parseFloat(s.letterSpacing)) add('spacing', e, s.letterSpacing);
    if (s.fontFamily.split(',')[0] !== base && !s.fontFamily.includes('Prompt Num')) add('family', e, s.fontFamily.slice(0, 40));
    if (/[ก-๙]/.test(t) && lh < 1.29 && !/^(INPUT|SELECT)$/.test(e.tagName)) add('tight', e, lh.toFixed(2));
    if (s.textTransform === 'uppercase') add('upper', e, '');
    if (s.fontStyle === 'italic') add('italic', e, '');
    if (e.tagName !== 'TEXTAREA' && e.tagName !== 'SELECT' && /hidden|clip/.test(s.overflowX) && e.scrollWidth > e.clientWidth + 1 && !e.title && !e.closest('[title]')) add('cut', e, '');
    if (/hidden|clip/.test(s.overflowY) && e.scrollHeight > e.clientHeight + 2 && e.clientHeight > 4 && !/^(INPUT|TEXTAREA)$/.test(e.tagName)) add('cut-y', e, e.scrollHeight - e.clientHeight);
    let b = e, bg = [0, 0, 0, 0], img = 0; const layers = [];
    for (; b; b = b.parentElement) { const c = getComputedStyle(b); if (c.backgroundImage !== 'none') { img = 1; break; } const v = rgb(c.backgroundColor); if (v[3]) layers.push(v); if (v[3] === 1) break; }
    if (!img) { bg = [255, 255, 255]; for (const l of layers.reverse()) bg = bg.map((v, i) => v * (1 - l[3]) + l[i] * l[3]);
      const f = rgb(s.color), fc = f.slice(0, 3).map((v, i) => v * f[3] + bg[i] * (1 - f[3])); const a = lum(fc), z = lum(bg), k = (Math.max(a, z) + .05) / (Math.min(a, z) + .05);
      if (k < 4.5 && !e.disabled && !e.closest(':disabled')) add('contrast', e, k.toFixed(1)); }
    if (/\b(undefined|NaN|null|Invalid Date|\[object)/.test(t) && e.tagName !== 'TEXTAREA') add('bad-text', e, '');
  }
  return Object.entries(P).map(([k, m]) => `  ${k}: ` + [...m].slice(0, 7).map(([a, b]) => `${a} «${b}»`).join('\n      ') + (m.size > 7 ? ` +${m.size - 7}` : '')).join('\n');
})()
