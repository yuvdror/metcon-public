/* The free browser timer.
 *
 * The clock is derived from performance.now() rather than incremented on a
 * tick, which is the same reason the app's timer does not drift: a dropped
 * frame cannot make a 12-minute AMRAP longer. Phase boundaries are absolute,
 * so a backgrounded tab catches up to the right phase instead of restarting
 * the one it slept through.
 */
(() => {
  "use strict";

  const app = document.getElementById("timerApp");
  if (!app) return;

  const $ = (id) => document.getElementById(id);
  const els = {
    tabs: Array.from(app.querySelectorAll(".t-tab")),
    fields: Array.from(app.querySelectorAll("[data-formats]")),
    phase: $("tPhase"),
    clock: $("tClock"),
    sub: $("tSub"),
    round: $("tRound"),
    bar: $("tBar"),
    start: $("tStart"),
    pause: $("tPause"),
    reset: $("tReset"),
    split: $("tSplit"),
    sound: $("tSound"),
    voice: $("tVoice"),
    share: $("tShare"),
    hint: $("tHint"),
    result: $("tResult"),
    resultText: $("tResultText"),
    splitList: $("tSplitList"),
    again: $("tAgain"),
    capMin: $("capMin"),
    amrapMin: $("amrapMin"),
    emomInterval: $("emomInterval"),
    emomRounds: $("emomRounds"),
    customWork: $("customWork"),
    customRest: $("customRest"),
    customRounds: $("customRounds"),
    customPrepare: $("customPrepare"),
  };

  const FORMATS = ["fortime", "amrap", "emom", "tabata", "custom"];
  const KEY = "thruster.timer.v1";
  const DEFAULTS = {
    format: "fortime",
    fortime: { capMin: 0 },
    amrap: { min: 12 },
    emom: { interval: 60, rounds: 10 },
    tabata: { work: 20, rest: 10, rounds: 8, prepare: 10 },
    custom: { work: 40, rest: 20, rounds: 10, prepare: 10 },
    sound: true,
    voice: false,
  };

  const clamp = (value, min, max, fallback) => {
    const n = Number(value);
    if (!Number.isFinite(n)) return fallback;
    return Math.min(max, Math.max(min, Math.round(n)));
  };

  const clone = (o) => JSON.parse(JSON.stringify(o));

  function loadConfig() {
    const cfg = clone(DEFAULTS);
    try {
      const saved = JSON.parse(localStorage.getItem(KEY) || "{}");
      if (FORMATS.includes(saved.format)) cfg.format = saved.format;
      for (const f of ["fortime", "amrap", "emom", "tabata", "custom"]) {
        if (saved[f] && typeof saved[f] === "object") Object.assign(cfg[f], saved[f]);
      }
      if (saved.sound === false) cfg.sound = false;
      if (saved.voice === true) cfg.voice = true;
    } catch (_) { /* private mode, corrupt value — defaults are fine */ }

    const p = new URLSearchParams(location.search);
    const f = p.get("format");
    if (FORMATS.includes(f)) cfg.format = f;
    if (p.has("sound")) cfg.sound = p.get("sound") !== "0";
    if (p.has("voice")) cfg.voice = p.get("voice") === "1";

    if (cfg.format === "fortime" && p.has("t")) {
      cfg.fortime.capMin = clamp(p.get("t"), 0, 180, 0);
    }
    if (cfg.format === "amrap" && p.has("t")) {
      cfg.amrap.min = clamp(p.get("t"), 1, 60, 12);
    }
    if (cfg.format === "emom") {
      if (p.has("interval")) cfg.emom.interval = clamp(p.get("interval"), 10, 600, 60);
      if (p.has("rounds")) cfg.emom.rounds = clamp(p.get("rounds"), 1, 60, 10);
    }
    if (cfg.format === "tabata") {
      if (p.has("rounds")) cfg.tabata.rounds = clamp(p.get("rounds"), 1, 30, 8);
    }
    if (cfg.format === "custom") {
      if (p.has("work")) cfg.custom.work = clamp(p.get("work"), 5, 600, 40);
      if (p.has("rest")) cfg.custom.rest = clamp(p.get("rest"), 0, 600, 20);
      if (p.has("rounds")) cfg.custom.rounds = clamp(p.get("rounds"), 1, 60, 10);
      if (p.has("prepare")) cfg.custom.prepare = clamp(p.get("prepare"), 0, 60, 10);
    }
    return cfg;
  }

  let cfg = loadConfig();
  let soundOn = cfg.sound;
  let voiceOn = cfg.voice;

  const S = {
    phase: "idle",
    running: false,
    paused: false,
    round: 0,
    phaseStart: 0,
    phaseEnd: 0,
    phaseDuration: 0,
    countStart: 0,
    pausedElapsed: 0,
    remainingOnPause: 0,
    lastCue: -1,
    splits: [],
    resultMs: 0,
  };

  let timerId = 0;
  let audio = null;
  let wakeLock = null;

  // ---------- audio ----------

  function ensureAudio() {
    if (!audio) {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (Ctx) audio = new Ctx();
    }
    if (audio && audio.state === "suspended") audio.resume().catch(() => {});
  }

  function beep(freq = 880, duration = 0.14, gain = 0.24) {
    if (!soundOn || !audio) return;
    try {
      const osc = audio.createOscillator();
      const amp = audio.createGain();
      const now = audio.currentTime;
      osc.type = "sine";
      osc.frequency.value = freq;
      amp.gain.setValueAtTime(0.0001, now);
      amp.gain.exponentialRampToValueAtTime(gain, now + 0.012);
      amp.gain.exponentialRampToValueAtTime(0.0001, now + duration);
      osc.connect(amp).connect(audio.destination);
      osc.start(now);
      osc.stop(now + duration + 0.03);
    } catch (_) { /* audio is a nicety; never break the clock */ }
  }

  function finishBeeps() {
    beep(660, 0.18);
    setTimeout(() => beep(880, 0.18), 170);
    setTimeout(() => beep(1320, 0.3), 340);
  }

  function announce(text) {
    if (!voiceOn || !("speechSynthesis" in window)) return;
    try {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 1.05;
      utterance.volume = 0.9;
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(utterance);
    } catch (_) { /* ignore */ }
  }

  // ---------- wake lock ----------

  async function requestWake() {
    if (!("wakeLock" in navigator)) return;
    try {
      wakeLock = await navigator.wakeLock.request("screen");
      wakeLock.addEventListener("release", () => { wakeLock = null; });
    } catch (_) { /* the tab still keeps time; the screen may dim */ }
  }

  function releaseWake() {
    if (wakeLock) {
      wakeLock.release().catch(() => {});
      wakeLock = null;
    }
  }

  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible" && S.running && !S.paused) requestWake();
  });

  // ---------- clock helpers ----------

  function fmtClock(ms, countdown) {
    const total = Math.max(0, countdown ? Math.ceil(ms / 1000) : Math.floor(ms / 1000));
    const h = Math.floor(total / 3600);
    const m = Math.floor((total % 3600) / 60);
    const s = total % 60;
    const pad = (n) => String(n).padStart(2, "0");
    return h > 0 ? `${h}:${pad(m)}:${pad(s)}` : `${m}:${pad(s)}`;
  }

  function fmtSplit(ms) {
    return fmtClock(ms, false);
  }

  function previewSeconds() {
    const f = cfg.format;
    if (f === "amrap") return cfg.amrap.min * 60;
    if (f === "emom") return cfg.emom.interval;
    if (f === "tabata") return cfg.tabata.work;
    if (f === "custom") return cfg.custom.work;
    return 0;
  }

  function totalRounds() {
    if (cfg.format === "emom") return cfg.emom.rounds;
    if (cfg.format === "tabata") return cfg.tabata.rounds;
    if (cfg.format === "custom") return cfg.custom.rounds;
    return 1;
  }

  function previewSub() {
    const f = cfg.format;
    if (f === "fortime") {
      return cfg.fortime.capMin > 0 ? `For time · ${cfg.fortime.capMin} min cap` : "For time · no cap";
    }
    if (f === "amrap") return `${cfg.amrap.min} min AMRAP`;
    if (f === "emom") return `${cfg.emom.rounds} × ${cfg.emom.interval}s EMOM`;
    if (f === "tabata") return `${cfg.tabata.rounds} rounds · ${cfg.tabata.work}s / ${cfg.tabata.rest}s`;
    return `${cfg.custom.rounds} rounds · ${cfg.custom.work}s / ${cfg.custom.rest}s`;
  }

  function resultText() {
    const f = cfg.format;
    if (f === "fortime") {
      const cap = cfg.fortime.capMin > 0 ? ` · ${cfg.fortime.capMin} min cap` : "";
      return `Time ${fmtSplit(S.resultMs)}${cap}`;
    }
    if (f === "amrap") return `${S.round} rounds in ${cfg.amrap.min}:00`;
    if (f === "emom") return `${cfg.emom.rounds} rounds × ${cfg.emom.interval}s`;
    const total = (cfg[f].prepare + cfg[f].rounds * cfg[f].work + Math.max(0, cfg[f].rounds - 1) * cfg[f].rest) * 1000;
    return `${cfg[f].rounds} rounds · ${fmtSplit(total)}`;
  }

  // ---------- painting ----------

  function paintClock(ms, countdown) {
    els.clock.textContent = fmtClock(ms, countdown);
  }

  function paintProgress(fraction) {
    const pct = Math.max(0, Math.min(1, fraction || 0)) * 100;
    els.bar.style.width = `${pct}%`;
  }

  function phaseLabel() {
    return { idle: "Ready", prepare: "Get ready", work: "Work", rest: "Rest", done: "Done" }[S.phase] || "Ready";
  }

  function paintPhase() {
    els.phase.textContent = phaseLabel();
    els.phase.className = `t-phase ${S.phase}`;
    els.clock.className = `t-clock ${S.phase}`;
  }

  function paintSub() {
    if (S.phase === "idle") {
      els.sub.textContent = previewSub();
      els.round.textContent = "";
      return;
    }
    if (S.phase === "done") {
      els.sub.textContent = resultText();
      els.round.textContent = "";
      return;
    }
    if (cfg.format === "amrap") {
      els.sub.textContent = `${cfg.amrap.min} min AMRAP`;
      els.round.textContent = `Rounds: ${S.round}`;
    } else if (cfg.format === "fortime") {
      els.sub.textContent = cfg.fortime.capMin > 0 ? `${cfg.fortime.capMin} min cap` : "For time";
      els.round.textContent = S.splits.length ? `Splits: ${S.splits.length}` : "";
    } else {
      els.sub.textContent = `${totalRounds()} rounds`;
      els.round.textContent = `Round ${Math.min(S.round, totalRounds())} / ${totalRounds()}`;
    }
  }

  function paintButtons() {
    const canSplit = cfg.format === "amrap" || cfg.format === "fortime";
    els.start.hidden = S.running && !S.paused;
    els.start.textContent = S.paused ? "Resume" : (S.phase === "done" ? "Start again" : "Start");
    els.pause.hidden = !S.running || S.paused;
    els.split.hidden = !(canSplit && S.running && !S.paused);
    els.split.textContent = cfg.format === "amrap" ? "Round +1" : "Split";
    els.sound.textContent = soundOn ? "Sound on" : "Sound off";
    els.sound.setAttribute("aria-pressed", String(soundOn));
    els.voice.textContent = voiceOn ? "Voice on" : "Voice off";
    els.voice.setAttribute("aria-pressed", String(voiceOn));
    for (const el of [els.capMin, els.amrapMin, els.emomInterval, els.emomRounds, els.customWork, els.customRest, els.customRounds, els.customPrepare]) {
      if (el) el.disabled = S.running;
    }
  }

  function render() {
    paintPhase();
    if (S.phase === "idle") {
      paintClock(previewSeconds() * 1000, true);
      paintProgress(0);
    } else if (S.phase === "done") {
      paintClock(cfg.format === "fortime" ? S.resultMs : 0, false);
      paintProgress(1);
    } else if (S.paused) {
      if (cfg.format === "fortime" && S.phase === "work") {
        paintClock(S.pausedElapsed, false);
        paintProgress(cfg.fortime.capMin > 0 ? S.pausedElapsed / (cfg.fortime.capMin * 60000) : 0);
      } else {
        paintClock(S.remainingOnPause, true);
        paintProgress(S.phaseDuration > 0 ? 1 - S.remainingOnPause / S.phaseDuration : 0);
      }
    }
    paintSub();
    paintButtons();
  }

  // ---------- state machine ----------

  function enterPhase(phase, seconds, startAt, quiet) {
    S.phase = phase;
    S.phaseStart = startAt;
    S.phaseDuration = Math.max(0, seconds * 1000);
    S.phaseEnd = startAt + S.phaseDuration;
    S.lastCue = -1;
    paintPhase();
    if (!quiet) {
      if (phase === "prepare") { beep(660, 0.12); announce("Get ready"); }
      else if (phase === "work") { beep(980, 0.2); announce("Work"); }
      else if (phase === "rest") { beep(520, 0.2); announce("Rest"); }
    }
  }

  function begin() {
    ensureAudio();
    S.splits = [];
    S.resultMs = 0;
    S.running = true;
    S.paused = false;
    S.round = cfg.format === "amrap" ? 0 : 1;
    hideResult();

    const now = performance.now();
    if (cfg.format === "fortime") {
      S.phase = "work";
      S.phaseStart = now;
      S.phaseDuration = 0;
      S.phaseEnd = 0;
      S.countStart = now;
      paintPhase();
      beep(980, 0.2);
      announce("Work");
    } else if (cfg.format === "amrap") {
      enterPhase("work", cfg.amrap.min * 60, now);
    } else {
      const prep = cfg[cfg.format].prepare || 0;
      if (prep > 0) enterPhase("prepare", prep, now);
      else enterPhase("work", cfg[cfg.format].work, now);
    }

    requestWake();
    render();
    loop();
  }

  function finish(now) {
    if (S.phase === "done") return;
    const f = cfg.format;
    let ms;
    if (f === "fortime") {
      ms = Math.max(0, now - S.countStart);
      const cap = cfg.fortime.capMin * 60000;
      if (cap > 0) ms = Math.min(ms, cap);
    } else if (f === "amrap") {
      ms = cfg.amrap.min * 60000;
    } else if (f === "emom") {
      ms = cfg.emom.rounds * cfg.emom.interval * 1000;
    } else {
      ms = (cfg[f].prepare + cfg[f].rounds * cfg[f].work + Math.max(0, cfg[f].rounds - 1) * cfg[f].rest) * 1000;
    }

    S.resultMs = Math.round(ms);
    S.phase = "done";
    S.running = false;
    S.paused = false;
    clearInterval(timerId);
    releaseWake();
    paintPhase();
    render();
    finishBeeps();
    announce("Time");
    showResult();
  }

  function advance(now) {
    let guard = 0;
    while (guard++ < 200) {
      const f = cfg.format;
      if (f === "fortime" || f === "amrap") { finish(now); return; }

      let next = null;
      let bump = false;

      if (f === "emom") {
        if (S.round >= cfg.emom.rounds) { finish(now); return; }
        S.round += 1;
        next = { phase: "work", seconds: cfg.emom.interval };
      } else {
        if (S.phase === "prepare") {
          next = { phase: "work", seconds: cfg[f].work };
        } else if (S.phase === "work") {
          if (S.round >= cfg[f].rounds) { finish(now); return; }
          if (cfg[f].rest > 0) {
            next = { phase: "rest", seconds: cfg[f].rest };
          } else {
            bump = true;
            next = { phase: "work", seconds: cfg[f].work };
          }
        } else if (S.phase === "rest") {
          S.round += 1;
          next = { phase: "work", seconds: cfg[f].work };
        }
      }

      if (!next) { finish(now); return; }
      if (bump) S.round += 1;

      const startAt = S.phaseEnd;
      enterPhase(next.phase, next.seconds, startAt, startAt < now);
      render();
      if (S.phaseEnd > now) return;
    }
    finish(now);
  }

  function tick() {
    if (!S.running || S.paused) return;
    // Read the clock here rather than assuming the interval fired on time:
    // setInterval is throttled in background tabs, and a countdown must never
    // read longer than the interval it is counting.
    const now = performance.now();

    if (S.phase === "work" && cfg.format === "fortime") {
      const elapsed = now - S.countStart;
      const cap = cfg.fortime.capMin * 60000;
      if (cap > 0 && elapsed >= cap) {
        S.countStart = now - cap;
        finish(now);
        return;
      }
      paintClock(elapsed, false);
      paintProgress(cap > 0 ? elapsed / cap : 0);
      paintSub();
    } else {
      if (now >= S.phaseEnd) {
        advance(now);
        return;
      }
      const remaining = S.phaseEnd - now;
      paintClock(remaining, true);
      paintProgress(S.phaseDuration > 0 ? 1 - remaining / S.phaseDuration : 0);
      cue(remaining);
    }
  }

  function loop() {
    clearInterval(timerId);
    timerId = setInterval(tick, 100);
  }

  function cue(remaining) {
    if (S.phaseDuration < 4000) return;
    const second = Math.ceil(remaining / 1000);
    if (second >= 1 && second <= 3 && second !== S.lastCue) {
      S.lastCue = second;
      beep(second === 1 ? 1180 : 860, 0.1, 0.2);
    }
  }

  function pause() {
    if (!S.running || S.paused) return;
    const now = performance.now();
    if (cfg.format === "fortime" && S.phase === "work") {
      S.pausedElapsed = now - S.countStart;
    } else {
      S.remainingOnPause = Math.max(0, S.phaseEnd - now);
    }
    S.paused = true;
    clearInterval(timerId);
    render();
  }

  function resume() {
    if (!S.paused) return;
    const now = performance.now();
    if (cfg.format === "fortime" && S.phase === "work") {
      S.countStart = now - S.pausedElapsed;
    } else {
      S.phaseEnd = now + S.remainingOnPause;
    }
    S.paused = false;
    loop();
    render();
  }

  function start() {
    if (S.paused) return resume();
    if (S.running) return;
    begin();
  }

  function reset() {
    S.phase = "idle";
    S.running = false;
    S.paused = false;
    S.round = 0;
    S.splits = [];
    S.resultMs = 0;
    clearInterval(timerId);
    releaseWake();
    hideResult();
    render();
  }

  function split() {
    if (!S.running || S.paused) return;
    if (cfg.format === "amrap") {
      S.round += 1;
      const elapsed = cfg.amrap.min * 60000 - Math.max(0, S.phaseEnd - performance.now());
      S.splits.push(elapsed);
    } else if (cfg.format === "fortime") {
      S.splits.push(performance.now() - S.countStart);
    }
    beep(1200, 0.07, 0.18);
    paintSub();
  }

  function showResult() {
    els.result.hidden = false;
    els.resultText.textContent = resultText();
    els.splitList.innerHTML = "";
    if (S.splits.length) {
      S.splits.forEach((ms, index) => {
        const li = document.createElement("li");
        li.textContent = `${cfg.format === "amrap" ? "Round" : "Split"} ${index + 1} — ${fmtSplit(ms)}`;
        els.splitList.appendChild(li);
      });
      els.splitList.hidden = false;
    } else {
      els.splitList.hidden = true;
    }
    els.result.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function hideResult() {
    els.result.hidden = true;
    els.splitList.innerHTML = "";
  }

  function share() {
    const p = new URLSearchParams();
    p.set("format", cfg.format);
    const f = cfg.format;
    if (f === "fortime" && cfg.fortime.capMin > 0) p.set("t", cfg.fortime.capMin);
    if (f === "amrap") p.set("t", cfg.amrap.min);
    if (f === "emom") {
      p.set("interval", cfg.emom.interval);
      p.set("rounds", cfg.emom.rounds);
    }
    if (f === "tabata") p.set("rounds", cfg.tabata.rounds);
    if (f === "custom") {
      p.set("work", cfg.custom.work);
      p.set("rest", cfg.custom.rest);
      p.set("rounds", cfg.custom.rounds);
      p.set("prepare", cfg.custom.prepare);
    }
    if (!soundOn) p.set("sound", "0");
    if (voiceOn) p.set("voice", "1");

    const url = `${location.origin}${location.pathname}?${p.toString()}`;
    history.replaceState(null, "", url);
    const done = () => { els.hint.textContent = "Link copied — it opens with these exact settings."; };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(done).catch(() => window.prompt("Copy this link", url));
    } else {
      window.prompt("Copy this link", url);
    }
  }

  function saveConfig() {
    try { localStorage.setItem(KEY, JSON.stringify(cfg)); } catch (_) { /* ignore */ }
  }

  function setFormat(format) {
    if (!FORMATS.includes(format)) return;
    if (S.running) reset();
    cfg.format = format;
    saveConfig();
    syncControls();
    render();
  }

  function syncControls() {
    for (const tab of els.tabs) {
      tab.setAttribute("aria-selected", String(tab.dataset.format === cfg.format));
    }
    for (const field of els.fields) {
      field.hidden = !field.dataset.formats.split(" ").includes(cfg.format);
    }
    els.capMin.value = cfg.fortime.capMin;
    els.amrapMin.value = cfg.amrap.min;
    els.emomInterval.value = cfg.emom.interval;
    els.emomRounds.value = cfg.emom.rounds;
    els.customWork.value = cfg.custom.work;
    els.customRest.value = cfg.custom.rest;
    els.customRounds.value = cfg.custom.rounds;
    els.customPrepare.value = cfg.custom.prepare;
  }

  function bindNumber(el, read, write, min, max, fallback) {
    if (!el) return;
    el.addEventListener("input", () => {
      if (S.running) return;
      if (el.value === "") return;
      write(clamp(el.value, min, max, fallback));
      saveConfig();
      render();
    });
    el.addEventListener("change", () => {
      const value = clamp(el.value, min, max, fallback);
      write(value);
      el.value = value;
      saveConfig();
      render();
    });
  }

  // ---------- wiring ----------

  for (const tab of els.tabs) {
    tab.addEventListener("click", () => setFormat(tab.dataset.format));
  }

  bindNumber(els.capMin, () => cfg.fortime.capMin, (v) => { cfg.fortime.capMin = v; }, 0, 180, 0);
  bindNumber(els.amrapMin, () => cfg.amrap.min, (v) => { cfg.amrap.min = v; }, 1, 60, 12);
  bindNumber(els.emomInterval, () => cfg.emom.interval, (v) => { cfg.emom.interval = v; }, 10, 600, 60);
  bindNumber(els.emomRounds, () => cfg.emom.rounds, (v) => { cfg.emom.rounds = v; }, 1, 60, 10);
  bindNumber(els.customWork, () => cfg.custom.work, (v) => { cfg.custom.work = v; }, 5, 600, 40);
  bindNumber(els.customRest, () => cfg.custom.rest, (v) => { cfg.custom.rest = v; }, 0, 600, 20);
  bindNumber(els.customRounds, () => cfg.custom.rounds, (v) => { cfg.custom.rounds = v; }, 1, 60, 10);
  bindNumber(els.customPrepare, () => cfg.custom.prepare, (v) => { cfg.custom.prepare = v; }, 0, 60, 10);

  els.start.addEventListener("click", start);
  els.pause.addEventListener("click", pause);
  els.reset.addEventListener("click", reset);
  els.split.addEventListener("click", split);
  els.again.addEventListener("click", () => { reset(); begin(); });
  els.sound.addEventListener("click", () => {
    soundOn = !soundOn;
    cfg.sound = soundOn;
    saveConfig();
    if (soundOn) { ensureAudio(); beep(980, 0.1); }
    render();
  });
  els.voice.addEventListener("click", () => {
    voiceOn = !voiceOn;
    cfg.voice = voiceOn;
    saveConfig();
    if (voiceOn) announce("Voice on");
    render();
  });
  els.share.addEventListener("click", share);

  document.addEventListener("keydown", (event) => {
    if (event.target && event.target.matches("input, textarea, select")) return;
    if (event.code === "Space") {
      event.preventDefault();
      if (S.running && !S.paused) pause(); else start();
    } else if (event.key === "r" || event.key === "R") {
      reset();
    } else if ((event.key === "s" || event.key === "S") && (cfg.format === "amrap" || cfg.format === "fortime")) {
      split();
    }
  });

  window.addEventListener("beforeunload", (event) => {
    if (!S.running) return;
    event.preventDefault();
    event.returnValue = "";
  });

  syncControls();
  render();
})();
