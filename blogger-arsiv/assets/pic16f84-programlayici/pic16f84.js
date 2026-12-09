/* 205 — PIC16F84A programlayıcı: dönen kart + programlama zamanlaması simülasyonu */
(() => {
  'use strict';

  /* ------------------------------------------------------------------ */
  /* Dönen kart (turntable)                                              */
  /* ------------------------------------------------------------------ */
  const turn = document.getElementById('p84-turn');
  if (turn) {
    const img = turn.querySelector('[data-turn-img]');
    const slider = turn.querySelector('[data-turn-slider]');
    const out = turn.querySelector('[data-turn-out]');
    const toggle = turn.querySelector('[data-turn-toggle]');
    const badge = turn.querySelector('.p84-turn-badge');
    const base = turn.dataset.frames || '';
    const count = Number(turn.dataset.count || 24);
    const frames = Array.from({ length: count }, (_, i) =>
      base + 'frame' + String(i).padStart(2, '0') + '.webp');

    let index = 0;
    let playing = false;
    let timer = 0;
    let visible = true;
    let dragging = false;
    let dragStartX = 0;
    let dragStartIndex = 0;
    let moved = false;
    let last = 0;
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');

    frames.forEach(src => { const im = new Image(); im.src = src; });

    function show(i) {
      index = ((i % count) + count) % count;
      img.src = frames[index];
      if (slider) slider.value = String(index);
      if (out) out.textContent = (index * Math.round(360 / count)) + '°';
    }

    function setPlaying(on) {
      playing = on;
      if (toggle) {
        toggle.textContent = on ? 'Duraklat' : 'Oynat';
        toggle.setAttribute('aria-pressed', String(on));
      }
      if (badge) {
        badge.textContent = on ? 'Dönüyor' : 'Duraklatıldı';
        badge.classList.toggle('paused', !on);
      }
      last = 0;
      if (on && !timer) {
        timer = requestAnimationFrame(step);
      }
    }

    function step(now) {
      timer = 0;
      if (!playing) return;
      if (!last) last = now;
      if (visible && !dragging && now - last >= 110) {
        last = now;
        show(index + 1);
      }
      timer = requestAnimationFrame(step);
    }

    function stopTimer() {
      if (timer) cancelAnimationFrame(timer);
      timer = 0;
    }

    if (slider) {
      slider.addEventListener('input', () => {
        setPlaying(false);
        stopTimer();
        show(Number(slider.value));
      });
    }

    if (toggle) {
      toggle.addEventListener('click', () => {
        if (playing) { setPlaying(false); stopTimer(); }
        else setPlaying(true);
      });
    }

    img.addEventListener('pointerdown', e => {
      dragging = true;
      moved = false;
      dragStartX = e.clientX;
      dragStartIndex = index;
      img.setPointerCapture && img.setPointerCapture(e.pointerId);
      img.classList.add('p84-drag');
    });
    img.addEventListener('pointermove', e => {
      if (!dragging) return;
      const dx = e.clientX - dragStartX;
      if (Math.abs(dx) > 3) moved = true;
      const delta = Math.round(dx / 16);
      show(dragStartIndex - delta);
    });
    img.addEventListener('click', e => {
      if (!moved) return;
      e.preventDefault();
      e.stopImmediatePropagation();
      moved = false;
    }, true);
    function endDrag(e) {
      if (!dragging) return;
      dragging = false;
      img.classList.remove('p84-drag');
      if (e && e.pointerId != null && img.releasePointerCapture) {
        try { img.releasePointerCapture(e.pointerId); } catch (_) {}
      }
    }
    img.addEventListener('pointerup', endDrag);
    img.addEventListener('pointercancel', endDrag);

    img.addEventListener('keydown', e => {
      if (e.key === 'ArrowLeft') { setPlaying(false); show(index - 1); e.preventDefault(); }
      if (e.key === 'ArrowRight') { setPlaying(false); show(index + 1); e.preventDefault(); }
      if (e.key === ' ') { toggle && toggle.click(); e.preventDefault(); }
    });

    if ('IntersectionObserver' in window) {
      new IntersectionObserver(entries => {
        visible = entries.some(en => en.isIntersecting);
      }, { threshold: 0.05 }).observe(turn);
    }

    show(0);
    if (!reduce.matches) setPlaying(true);
    else setPlaying(false);
    reduce.addEventListener && reduce.addEventListener('change', () => {
      if (reduce.matches) { setPlaying(false); stopTimer(); }
    });
  }

  /* ------------------------------------------------------------------ */
  /* Programlama zamanlaması simülasyonu                                 */
  /* ------------------------------------------------------------------ */
  const sim = document.getElementById('p84-sim');
  if (!sim) return;

  const svg = sim.querySelector('svg');
  const traceVpp = sim.querySelector('#p84-tr-vpp');
  const tracePgc = sim.querySelector('#p84-tr-pgc');
  const tracePgd = sim.querySelector('#p84-tr-pgd');
  const head = sim.querySelector('#p84-playhead');
  const badge = sim.querySelector('#p84-sim-badge');
  const status = sim.querySelector('#p84-sim-status');
  const btnProgram = sim.querySelector('#p84-run-program');
  const btnRead = sim.querySelector('#p84-run-read');
  const btnStop = sim.querySelector('#p84-stop');
  const speed = sim.querySelector('#p84-speed');
  const outVpp = sim.querySelector('#p84-out-vpp');
  const outPgc = sim.querySelector('#p84-out-pgc');
  const outPgd = sim.querySelector('#p84-out-pgd');
  const outPhase = sim.querySelector('#p84-out-phase');

  const X0 = 92;
  const X1 = 738;
  const LANES = {
    vpp: { base: 146, height: 68, max: 14 },
    pgc: { base: 238, height: 44, max: 5 },
    pgd: { base: 318, height: 44, max: 5 }
  };
  const BITS_PROGRAM = [0, 1, 0, 1, 1, 0, 0, 1];
  const BITS_READ = [1, 0, 1, 0, 0, 1, 1, 0];
  const rtf = v => v.toFixed(1).replace('.', ',') + ' V';

  let mode = 'program';
  let progress = 0;
  let anim = 0;
  let running = false;
  let startAt = 0;

  function yFor(name, value) {
    const lane = LANES[name];
    const v = Math.max(0, Math.min(lane.max, value));
    return lane.base - (v / lane.max) * lane.height;
  }

  function sample(t) {
    const clockStart = 0.26;
    const clockEnd = 0.78;
    let vpp = 5;
    let pgc = 0;
    let pgd = 5;

    if (mode === 'program') {
      if (t < 0.10) vpp = 5;
      else if (t < 0.18) vpp = 5 + (13.2 - 5) * (t - 0.10) / 0.08;
      else if (t < 0.24) vpp = 13.2;
      else if (t < 0.80) vpp = 13.2 + 0.16 * Math.sin((t - 0.24) * Math.PI * 2 * 28);
      else if (t < 0.88) vpp = 13.2 - (13.2 - 5) * (t - 0.80) / 0.08;
      else vpp = 5;
    } else {
      vpp = 5 + (t > 0.1 && t < 0.9 ? 0.12 * Math.sin(t * 90) : 0);
    }

    if (t >= clockStart && t <= clockEnd) {
      const cycles = 8;
      const phase = ((t - clockStart) / (clockEnd - clockStart)) * cycles;
      pgc = (phase % 1) < 0.5 ? 5 : 0;
      const bits = mode === 'program' ? BITS_PROGRAM : BITS_READ;
      const bit = bits[Math.floor(phase) % bits.length];
      pgd = bit ? 5 : 0;
    }
    return { vpp, pgc, pgd };
  }

  function buildPoints(name, p) {
    const pts = [];
    const steps = 900;
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      if (t > p) break;
      const v = sample(t)[name];
      pts.push((X0 + t * (X1 - X0)).toFixed(1) + ',' + yFor(name, v).toFixed(1));
    }
    const v = sample(p)[name];
    pts.push((X0 + p * (X1 - X0)).toFixed(1) + ',' + yFor(name, v).toFixed(1));
    return pts.join(' ');
  }

  function phaseInfo(t) {
    if (mode === 'read') {
      if (t < 0.10) return ['Hazırlık', 'VDD = 5 V. Okuma modu için VPP = VDD. CMS derleyicisi COM portunu açar.'];
      if (t < 0.26) return ['Okuma modu', 'VPP 5 V seviyesinde tutulur; PGC ve PGD hatları hazırlanır.'];
      if (t < 0.80) return ['Veri okunuyor', 'PGC saat darbeleri gelirken PIC, PGD hattına veri bitlerini bırakır.'];
      return ['Bitti', 'Okunan veri yazılımda görüntülenir. VPP ve PGD boşa alınır.'];
    }
    if (t < 0.10) return ['Hazırlık', 'VDD = 5 V. Programlama için önce VPP ve veri hatları hazırlanır.'];
    if (t < 0.18) return ['VPP yükseliyor', 'DTR salınımı C1/D2/D3 pompasıyla VPP değerini 5 V’tan 13,2 V’a çıkarır.'];
    if (t < 0.24) return ['Programlama modu', 'VPP = 13,2 V (VDD + 8,2 V zener). PIC ICSP programlama moduna girer.'];
    if (t < 0.80) return ['Veri gönderiliyor', 'PGC saat darbeleriyle 8 bitlik komut/veri PGD hattından PIC’e aktarılır.'];
    if (t < 0.88) return ['VPP düşüyor', 'VPP yeniden 5 V’a indirilir; PIC normal çalışma moduna döner.'];
    return ['Bitti', 'Yazma tamamlandı. Doğrulama okuması yapılabilir.'];
  }

  function render() {
    traceVpp.setAttribute('points', buildPoints('vpp', progress));
    tracePgc.setAttribute('points', buildPoints('pgc', progress));
    tracePgd.setAttribute('points', buildPoints('pgd', progress));
    const x = X0 + progress * (X1 - X0);
    head.setAttribute('x1', x.toFixed(1));
    head.setAttribute('x2', x.toFixed(1));

    const v = sample(progress);
    if (outVpp) outVpp.textContent = rtf(v.vpp);
    if (outPgc) outPgc.textContent = v.pgc >= 2.5 ? 'HIGH (5 V)' : 'LOW (0 V)';
    if (outPgd) outPgd.textContent = v.pgd >= 2.5 ? '1 (5 V)' : '0 (0 V)';
    const info = phaseInfo(progress);
    if (outPhase) outPhase.textContent = info[0];
    if (status) status.textContent = info[1];
    if (badge) {
      badge.textContent = running ? info[0] : (progress >= 1 ? 'Bitti' : 'Hazır');
      badge.className = 'p84-stage-badge' + (running ? ' busy' : (progress >= 1 ? ' done' : ''));
    }
  }

  function setRunning(on) {
    running = on;
    if (btnProgram) btnProgram.disabled = on;
    if (btnRead) btnRead.disabled = on;
    if (btnStop) btnStop.disabled = !on;
    if (speed) speed.disabled = on;
  }

  function frame(now) {
    if (!running) return;
    const mult = Number(speed && speed.value ? speed.value : 1);
    const duration = 5200 / mult;
    progress = Math.min(1, (now - startAt) / duration);
    render();
    if (progress >= 1) {
      running = false;
      cancelAnimationFrame(anim);
      anim = 0;
      setRunning(false);
      if (badge) { badge.textContent = 'Bitti'; badge.className = 'p84-stage-badge done'; }
      if (status) status.textContent = phaseInfo(1)[1] + ' İstersen yeniden çalıştırabilirsin.';
      return;
    }
    anim = requestAnimationFrame(frame);
  }

  function start(which) {
    if (running) return;
    mode = which;
    progress = 0;
    render();
    setRunning(true);
    startAt = performance.now();
    anim = requestAnimationFrame(frame);
  }

  function stop() {
    if (anim) cancelAnimationFrame(anim);
    anim = 0;
    running = false;
    progress = 0;
    setRunning(false);
    mode = 'program';
    render();
    if (badge) { badge.textContent = 'Hazır'; badge.className = 'p84-stage-badge'; }
    if (status) status.textContent = 'Hazır. “Programla” veya “Oku” ile zamanlamayı başlat.';
  }

  if (btnProgram) btnProgram.addEventListener('click', () => start('program'));
  if (btnRead) btnRead.addEventListener('click', () => start('read'));
  if (btnStop) btnStop.addEventListener('click', stop);

  render();
  if (status) status.textContent = 'Hazır. “Programla” veya “Oku” ile zamanlamayı başlat.';
})();
