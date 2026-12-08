/* 278 — NE555 yumurta zamanlayıcı interaktif simülasyonu */
(function () {
  'use strict';

  var root = document.getElementById('egg-sim');
  if (!root) return;

  var R_FIXED_K = 220;      // R1
  var C_UF = 1000;          // C1
  var VCC = 9;              // V
  var THRESHOLD = (2 / 3) * VCC;

  var el = {
    pot: document.getElementById('sim-pot'),
    potOut: document.getElementById('sim-pot-out'),
    start: document.getElementById('sim-start'),
    reset: document.getElementById('sim-reset'),
    speed: document.getElementById('sim-speed'),
    mute: document.getElementById('sim-mute'),
    status: document.getElementById('sim-status'),
    time: document.getElementById('sim-time'),
    bar: document.getElementById('sim-bar'),
    phase: document.getElementById('sim-phase'),
    vc: document.getElementById('sim-vc'),
    out: document.getElementById('sim-out'),
    dis: document.getElementById('sim-dis'),
    knob: document.getElementById('sim-knob'),
    led1: document.getElementById('sim-led1'),
    led2: document.getElementById('sim-led2'),
    waves: document.getElementById('sim-waves'),
    presets: document.querySelectorAll('#egg-sim [data-pot]'),
    stage: root.querySelector('.egg-stage')
  };

  var state = {
    phase: 'off',        // off | timing | alarm
    total: 0,
    remaining: 0,
    speed: 30,
    muted: false,
    raf: 0,
    last: 0
  };

  var audio = { ctx: null, timer: 0 };

  function totalFor(potK) {
    // t = 1.1 * R * C ; R=(220k+pot), C=1000uF
    return Math.round(1.1 * (R_FIXED_K + potK));
  }

  function potK() { return parseInt(el.pot.value, 10) || 0; }

  function fmt(sec) {
    sec = Math.max(0, Math.ceil(sec));
    var m = Math.floor(sec / 60);
    var s = sec % 60;
    return (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
  }

  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }

  /* ---------- ses ---------- */
  function ensureAudio() {
    var AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    if (!audio.ctx) {
      try { audio.ctx = new AC(); } catch (e) { return null; }
    }
    if (audio.ctx.state === 'suspended') audio.ctx.resume();
    return audio.ctx;
  }

  function beep() {
    if (state.muted) return;
    var ctx = ensureAudio();
    if (!ctx) return;
    var t = ctx.currentTime;
    var osc = ctx.createOscillator();
    var gain = ctx.createGain();
    osc.type = 'square';
    osc.frequency.setValueAtTime(2800, t);
    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.exponentialRampToValueAtTime(0.07, t + 0.012);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + 0.17);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(t);
    osc.stop(t + 0.19);
  }

  function startAlarmSound() {
    stopAlarmSound();
    if (state.muted) return;
    beep();
    audio.timer = window.setInterval(function () {
      if (state.phase === 'alarm') beep();
    }, 380);
  }

  function stopAlarmSound() {
    if (audio.timer) {
      window.clearInterval(audio.timer);
      audio.timer = 0;
    }
  }

  /* ---------- görünüm ---------- */
  function setKnob(pot) {
    var angle = -46 + (pot / 100) * 92; // -46° .. +46°
    el.knob.setAttribute('transform', 'rotate(' + angle.toFixed(1) + ' 615 245)');
  }

  function paint() {
    var p = potK();
    var vc = 0;
    var outLow = true;
    var disLow = true;

    if (state.phase === 'timing') {
      var prog = state.total > 0 ? 1 - state.remaining / state.total : 0;
      vc = clamp(prog, 0, 1) * THRESHOLD;
      outLow = false;
      disLow = false;
    }

    // zaman / çubuk
    var shown = state.phase === 'off' ? totalFor(p) : state.remaining;
    el.time.textContent = fmt(shown);
    var barTotal = 690;
    var frac = state.phase === 'timing' && state.total > 0
      ? clamp(state.remaining / state.total, 0, 1) : 0;
    el.bar.setAttribute('width', (barTotal * frac).toFixed(1));

    // LED ve buzzer
    el.led1.classList.toggle('egg-on', state.phase === 'timing');
    el.led2.classList.toggle('egg-on', state.phase === 'alarm');
    el.waves.classList.toggle('egg-on', state.phase === 'alarm');

    // etiketler
    el.phase.textContent = state.phase === 'timing' ? 'Pişiyor'
      : state.phase === 'alarm' ? 'Süre bitti' : 'Hazır';
    el.phase.className = 'egg-stage-badge' +
      (state.phase === 'timing' ? ' busy' : state.phase === 'alarm' ? ' alarm' : '');

    el.vc.textContent = vc.toFixed(1).replace('.', ',') + ' V';
    el.out.textContent = outLow ? 'LOW (0 V)' : 'HIGH (~7,3 V)';
    el.dis.textContent = disLow ? 'LOW (C1 deşarj)' : 'YÜKSEK Z (açık)';

    el.potOut.textContent = p + ' kΩ · ' + fmt(totalFor(p));

    el.start.disabled = false;
    el.start.textContent = state.phase === 'alarm' ? 'Yeniden başlat' : 'Başlat (fişi tak)';
    el.reset.disabled = state.phase === 'off';

    if (state.phase === 'off') {
      el.status.textContent = 'Hazır. P1 ile süreyi seç, “Başlat”a bas. Devre prize takılınca C3 üzerinden bir kez tetiklenir; süre bitince alarm susmaz, “Sıfırla” ile fişi çekmiş olursun.';
    } else if (state.phase === 'timing') {
      el.status.textContent = 'C1 doluyor… çıkış HIGH, yeşil LED yanıyor, buzzer sessiz. C1 gerilimi ' +
        THRESHOLD.toFixed(1).replace('.', ',') + ' V’a ulaşınca süre bitecek.';
    } else {
      el.status.textContent = 'Süre bitti: çıkış LOW, kırmızı LED ve buzzer çalışıyor. Yeniden başlatmak için “Yeniden başlat”, durdurmak için “Sıfırla”.';
    }
  }

  /* ---------- akış ---------- */
  function loop(now) {
    if (state.phase !== 'timing') { state.raf = 0; return; }
    var dt = (now - state.last) / 1000;
    state.last = now;
    dt = clamp(dt, 0, 0.1);
    state.remaining -= dt * state.speed;
    if (state.remaining <= 0) {
      state.remaining = 0;
      finish();
      return;
    }
    paint();
    state.raf = window.requestAnimationFrame(loop);
  }

  function start() {
    stopAlarmSound();
    state.total = totalFor(potK());
    state.remaining = state.total;
    state.phase = 'timing';
    state.last = performance.now();
    paint();
    beep(); // kullanıcı etkileşimiyle ses iznini aç
    if (state.raf) window.cancelAnimationFrame(state.raf);
    state.raf = window.requestAnimationFrame(loop);
  }

  function finish() {
    state.phase = 'alarm';
    state.remaining = 0;
    paint();
    startAlarmSound();
  }

  function reset() {
    if (state.raf) { window.cancelAnimationFrame(state.raf); state.raf = 0; }
    stopAlarmSound();
    state.phase = 'off';
    state.remaining = 0;
    paint();
  }

  /* ---------- olaylar ---------- */
  el.start.addEventListener('click', start);
  el.reset.addEventListener('click', reset);

  el.pot.addEventListener('input', function () {
    setKnob(potK());
    if (state.phase === 'off') paint();
    else el.potOut.textContent = potK() + ' kΩ · ' + fmt(totalFor(potK()));
  });

  el.speed.addEventListener('change', function () {
    state.speed = parseFloat(el.speed.value) || 30;
  });

  el.mute.addEventListener('change', function () {
    state.muted = el.mute.checked;
    if (state.muted) stopAlarmSound();
    else if (state.phase === 'alarm') startAlarmSound();
  });

  Array.prototype.forEach.call(el.presets, function (btn) {
    btn.addEventListener('click', function () {
      el.pot.value = btn.getAttribute('data-pot');
      setKnob(potK());
      if (state.phase !== 'timing') paint();
      else el.potOut.textContent = potK() + ' kΩ · ' + fmt(totalFor(potK()));
    });
  });

  /* başlangıç */
  state.speed = parseFloat(el.speed.value) || 30;
  state.total = totalFor(potK());
  state.remaining = state.total;
  setKnob(potK());
  paint();

  /* test / hata ayıklama için */
  window.eggTimerSim = {
    start: start,
    reset: reset,
    finish: finish,
    setPot: function (k) { el.pot.value = k; setKnob(k); paint(); },
    setSpeed: function (s) { state.speed = s; el.speed.value = String(s); },
    state: state
  };
})();
