/* Hush Hare page effects: snow, carrot counter, screenshot tilt, current season.
   No network, no libraries. The page stays complete without this file. */
(() => {
  const d = document, h = d.documentElement;
  const motion = () => h.classList.contains('m');
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;

  // Season tile for today (northern hemisphere, December gets the holiday look).
  const month = new Date().getMonth();
  const season = month === 11 ? 4 : [2, 2, 3, 3, 3, 0, 0, 0, 1, 1, 1][month];
  const tile = d.querySelector(`.sea li[data-s="${season}"]`);
  if (tile) tile.classList.add('now');

  if (!motion()) return;

  // Falling snow in the hero. Paused when the hero is off screen or the tab is hidden.
  const canvas = d.getElementById('snow');
  if (canvas && canvas.getContext) {
    const ctx = canvas.getContext('2d');
    const box = canvas.parentElement;
    let flakes = [], w = 0, ht = 0, raf = 0, seen = true, last = 0;
    const size = () => {
      const r = Math.min(devicePixelRatio || 1, 2);
      w = box.clientWidth; ht = box.clientHeight;
      canvas.width = w * r; canvas.height = ht * r;
      ctx.setTransform(r, 0, 0, r, 0, 0);
      const n = Math.min(140, Math.round(w * ht / 9000));
      flakes = Array.from({ length: n }, () => ({
        x: Math.random() * w, y: Math.random() * ht,
        r: 0.8 + Math.random() * 2.4, s: 18 + Math.random() * 42,
        p: Math.random() * 6.28, a: 0.35 + Math.random() * 0.55
      }));
    };
    const draw = t => {
      raf = 0;
      const dt = Math.min(0.05, (t - last) / 1000 || 0); last = t;
      ctx.clearRect(0, 0, w, ht);
      for (const f of flakes) {
        f.y += f.s * dt; f.p += dt; f.x += Math.sin(f.p) * 12 * dt;
        if (f.y > ht + 4) { f.y = -4; f.x = Math.random() * w; }
        ctx.globalAlpha = f.a;
        ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.283); ctx.fillStyle = '#fff'; ctx.fill();
      }
      tick();
    };
    const tick = () => { if (seen && !d.hidden && !raf) raf = requestAnimationFrame(draw); };
    size();
    new ResizeObserver(size).observe(box);
    new IntersectionObserver(e => { seen = e[0].isIntersecting; last = performance.now(); tick(); }).observe(box);
    d.addEventListener('visibilitychange', () => { last = performance.now(); tick(); });
  }

  // Carrot and station counters tick up the first time they are seen.
  const nums = [...d.querySelectorAll('.hud .n')];
  nums.forEach(n => { n.textContent = '0'; });
  const hud = d.querySelector('.hud');
  if (hud) {
    const io = new IntersectionObserver(e => {
      if (!e[0].isIntersecting) return;
      io.disconnect();
      for (const n of nums) {
        const to = +n.dataset.to, t0 = performance.now(), dur = 2200;
        let shown = 0;
        const step = t => {
          const p = Math.min(1, (t - t0) / dur), v = Math.round(to * (1 - (1 - p) ** 3));
          if (v !== shown) { shown = v; n.textContent = v; n.classList.remove('bump'); void n.offsetWidth; n.classList.add('bump'); }
          if (p < 1) requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
      }
    }, { threshold: 0.6 });
    io.observe(hud);
  }

  // Screenshots tilt toward the pointer.
  if (fine) for (const img of d.querySelectorAll('.shots img')) {
    let raf = 0, x = 0, y = 0;
    const draw = () => { raf = 0; img.style.transform = `perspective(700px) rotateX(${-y * 10}deg) rotateY(${x * 12}deg) scale(1.04)`; };
    img.addEventListener('pointermove', e => {
      const r = img.getBoundingClientRect();
      x = (e.clientX - r.left) / r.width - 0.5; y = (e.clientY - r.top) / r.height - 0.5;
      raf ||= requestAnimationFrame(draw);
    });
    img.addEventListener('pointerleave', () => { img.style.transform = ''; });
  }
})();
