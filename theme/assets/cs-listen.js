/* Read a briefing or a case aloud with the device's own voice (2026-12-26): free, nothing is sent anywhere by the app.
     CSListen.ok()                                can this browser speak?
     CSListen.start(nodes, rate, onState)         reads the elements in order, marks the one being read (.cs-reading)
     CSListen.toggle()  CSListen.stop()           pause / go on, and stop
   onState("playing" | "paused" | "done", index, count). Long texts are spoken sentence by sentence: browsers cut long ones. */
(function () {
  if (window.CSListen) return;
  var S = window.speechSynthesis, job = null, n = 0;
  function say(state) { if (job && job.on) job.on(state, job.i, job.list.length); }
  function mark(el) { document.querySelectorAll('.cs-reading').forEach(function (e) { e.classList.remove('cs-reading'); }); if (el) el.classList.add('cs-reading'); }
  function voice() { var v = S.getVoices().filter(function (x) { return /^en/i.test(x.lang); }); return v.find(function (x) { return x.default; }) || v.find(function (x) { return /natural|google|samantha|daniel/i.test(x.name); }) || v[0] || null; }
  function next(my) {
    if (!job || my !== n) return;
    if (!job.parts.length) {
      job.i++;
      if (job.i >= job.list.length) { say('done'); job = null; mark(null); return; }
      var el = job.list[job.i]; mark(el);
      job.parts = (el.textContent || '').replace(/\s+/g, ' ').trim().match(/[^.!?]+[.!?]+["\u201d\u2019']?\s*|[^.!?]+$/g) || []; say('playing');
      if (!job.parts.length) return next(my);
    }
    var u = new SpeechSynthesisUtterance(job.parts.shift()), v = voice();
    if (v) { u.voice = v; u.lang = v.lang; } else u.lang = 'en-US';
    u.rate = job.rate; u.onend = function () { next(my); };
    u.onerror = function (e) { if (e.error !== 'interrupted' && e.error !== 'canceled') next(my); };
    job.u = u;   // keep it: some browsers drop an utterance nobody holds, and its end event with it
    S.speak(u);
  }
  function stop() { n++; if (S) S.cancel(); if (job) { var on = job.on, i = job.i, c = job.list.length; job = null; mark(null); if (on) on('done', i, c); } }
  window.CSListen = {
    ok: function () { return !!(S && window.SpeechSynthesisUtterance); },
    start: function (nodes, rate, on) { stop(); job = { list: Array.prototype.slice.call(nodes), i: -1, parts: [], rate: rate || 1, on: on }; n++; if (S.paused) S.resume(); next(n); },
    toggle: function () { if (!job) return; if (job.held) { job.held = false; S.resume(); say('playing'); } else { job.held = true; S.pause(); say('paused'); } },
    rate: function (r) { if (job) job.rate = r; },
    stop: stop
  };
  window.addEventListener('hashchange', stop); window.addEventListener('pagehide', stop);
})();
