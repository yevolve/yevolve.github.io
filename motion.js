/* Yevolve site motion. No network, no tracking. Pages stay complete without this file. */
(() => {
  window.__mo = 1;
  const d = document, h = d.documentElement;
  const M = h.classList.contains('m');
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const $$ = (s, r = d) => [...r.querySelectorAll(s)];

  // Orizu privacy band: wrap words so they can rise one after another.
  for (const el of $$('.promise h2')) {
    el.innerHTML = el.textContent.trim().split(/\s+/)
      .map((w, i) => `<span class="w" style="--i:${i}">${w}</span>`).join(' ');
  }
  $$('.chips li').forEach((li, i) => li.style.setProperty('--i', i));

  // Reveal on scroll.
  const rv = $$('[data-reveal]');
  if (M && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => {
      for (const e of es) if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }, { rootMargin: '0px 0px -6% 0px' });
    rv.forEach(e => io.observe(e));
  } else rv.forEach(e => e.classList.add('in'));
  // Once revealed, hover transitions should not wait for the stagger delay.
  rv.forEach(e => e.addEventListener('transitionend', () => { e.style.transitionDelay = '0s'; }, { once: true }));

  // Remember the language the visitor picks, so the home page opens in it next time.
  for (const a of $$('.langsw a[hreflang]')) a.addEventListener('click', () => {
    try { localStorage.setItem('yv-lang', a.hreflang.toLowerCase().replace('zh-hans', 'zh')); } catch (e) { /* storage off */ }
  });

  // Studio hero: background mark drifts with scroll and pointer.
  const ghost = d.querySelector('.ghost');
  if (M && ghost) {
    let px = 0, py = 0, raf = 0;
    const draw = () => {
      raf = 0;
      const y = Math.min(scrollY, 900);
      ghost.style.transform = `translate3d(${px * -16}px,${y * 0.22 + py * -12}px,0)`;
    };
    const ask = () => { raf ||= requestAnimationFrame(draw); };
    addEventListener('scroll', ask, { passive: true });
    if (fine) addEventListener('pointermove', e => { px = e.clientX / innerWidth - 0.5; py = e.clientY / innerHeight - 0.5; ask(); }, { passive: true });
  }

  // App cards: icon tilts toward the pointer, light follows.
  if (M && fine) for (const card of $$('.app')) {
    const art = card.querySelector('.art'), tile = card.querySelector('.tile'), glare = card.querySelector('.glare');
    let raf = 0, x = 0, y = 0;
    const draw = () => {
      raf = 0;
      tile.style.transform = `perspective(600px) rotateX(${-y * 14}deg) rotateY(${x * 18}deg) translateZ(10px)`;
      glare.style.transform = `translate3d(${x * 60}%,${y * 60}%,0)`;
    };
    art.addEventListener('pointermove', e => {
      const r = art.getBoundingClientRect();
      x = (e.clientX - r.left) / r.width - 0.5; y = (e.clientY - r.top) / r.height - 0.5;
      raf ||= requestAnimationFrame(draw);
    });
    art.addEventListener('pointerleave', () => { tile.style.transform = ''; glare.style.transform = ''; });
  }

  // Tossle: Moe's wheel picks a randomizer. Works by mouse, touch and keyboard.
  // Texts come from data-* on .moe so every language version can set its own.
  const spin = d.querySelector('.spin');
  if (spin) {
    const C = ['#FF9A1F', '#FF4D2E', '#FFC93C', '#2D7FF9', '#7B5CFF', '#00A08A', '#FF5FA2', '#19B5D8'];
    const N = ['Order', 'Wheel', 'Coin', 'Numbers', 'Dice', 'Yes / No', 'Finger', 'Teams'];
    const rims = $$('.rim').sort((p, q) => p.dataset.p - q.dataset.p), chips = $$('.chips li');
    const dark = c => '#' + [1, 3, 5].map(i => Math.round(parseInt(c.slice(i, i + 2), 16) * 0.7).toString(16).padStart(2, '0')).join('');
    const moe = d.querySelector('.moe'), say = moe.dataset;
    const btn = d.createElement('button');
    btn.className = 'spinbtn'; btn.type = 'button'; btn.setAttribute('aria-label', say.label || "Spin Moe's wheel");
    moe.append(btn);
    const out = d.createElement('p');
    out.className = 'pick'; out.setAttribute('aria-live', 'polite');
    out.textContent = say.tap || "Tap Moe's wheel to let Tossle pick.";
    moe.after(out);
    // The band is the front half (0..180 degrees) of the disc's edge, split where the top's
    // wedge edges meet it, so it turns with the top at every angle, not in 45-degree steps.
    const pt = (f, dy) => `${(240 + 82.6 * Math.cos(f * Math.PI / 180)).toFixed(2)} ${(105.6 + dy + 45.43 * Math.sin(f * Math.PI / 180)).toFixed(2)}`;
    const mod = (v, m) => ((v % m) + m) % m;
    let a = 0, busy = false;
    const set = x => {
      spin.setAttribute('transform', `rotate(${x})`);
      const o = mod(x + 22.5, 45);
      rims.forEach((r, j) => {
        const f1 = j ? o + 45 * (j - 1) : 0, f2 = j < 4 ? o + 45 * j : 180;
        r.setAttribute('d', `M${pt(f1, 0)} A82.6 45.43 0 0 1 ${pt(f2, 0)} L${pt(f2, 10.74)} A82.6 45.43 0 0 0 ${pt(f1, 10.74)} Z`);
        r.setAttribute('fill', dark(C[mod(Math.round(((f1 + f2) / 2 - x) / 45), 8)]));
      });
    };
    const done = () => {
      busy = false;
      const k = Math.round(a / 45), key = N[(((2 - k) % 8) + 8) % 8];
      const chip = chips.find(c => c.dataset.k === key);
      const name = chip && chip.querySelector('b') ? chip.querySelector('b').textContent : key;
      out.textContent = (say.picked || 'Tossle picked {name}.').replace('{name}', name);
      chips.forEach(c => c.classList.toggle('hit', c === chip));
    };
    const go = () => {
      if (busy) return;
      const r = new Uint32Array(1); crypto.getRandomValues(r);
      const to = a + 360 * 3 + 45 * (1 + (r[0] % 8));
      chips.forEach(c => c.classList.remove('hit'));
      if (!h.classList.contains('m')) { a = to % 360; set(a); done(); return; }
      busy = true; out.textContent = say.spinning || 'Spinning…';
      const from = a, t0 = performance.now(), dur = 2600;
      const step = t => {
        const p = Math.min(1, (t - t0) / dur), e = 1 - (1 - p) ** 4;
        set(from + (to - from) * e);
        if (p < 1) requestAnimationFrame(step); else { a = to % 360; set(a); done(); }
      };
      requestAnimationFrame(step);
    };
    btn.addEventListener('click', go);
    if (M) setTimeout(go, 1500);
  }
})();
