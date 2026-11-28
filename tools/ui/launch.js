/* Launch test for the 2026-11-28 course expansion: the new programs, modules (with worked examples) and cases load
   without errors in the local App Server. Run: python -I tools/ui_test.py --only launch.js. Resolves to {ok, log}. */
(async function () {
  const log = [], bad = [];
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 30000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(150); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $$ = (s) => Array.from(document.querySelectorAll(s));
  async function check(hash, ready, what) {
    if (location.hash !== hash) window.UI_READY = false;
    location.hash = hash;
    try { await until(() => window.UI_READY && location.hash === hash && ready(), hash + ' ' + what); log.push('ok   ' + hash + ' ' + what); }
    catch (e) { bad.push(String(e)); log.push('FAIL ' + hash + ' ' + what); }
  }
  try {
    await check('#landing', () => $$('.cs-pcard').length === 11, '11 program cards');
    await check('#tracks/finance', () => /Finance for Non-Finance/.test(document.body.textContent), 'finance program');
    await check('#tracks/execution', () => /Strategy Execution/.test(document.body.textContent), 'execution program');
    for (const m of ['fin-statements', 'fin-cash', 'fin-unit', 'fin-invest', 'exe-okrs', 'exe-boardpaper', 'exe-negotiate',
                     'exe-change', 'exe-crisiscomms', 'core-decide', 'hir-project'])
      await check('#module/' + m, () => $$('.md-exstep').length >= 4 && /Worked example/.test(document.body.textContent), 'worked example');
    for (const c of ['carillion', 'wework', 'moviepass', 'quibi', 'bluebell', 'united3411', 'twittermusk'])
      await check('#cases/' + c, () => document.body.textContent.length > 2000 && !/the Casebook\./.test(document.body.textContent), 'case');
    await check('#cases', () => $$('.cs-case').length >= 47, '47 cases');
    log.push(bad.length ? 'PROBLEMS: ' + bad.join(' | ') : 'PASSED');
  } catch (e) { bad.push(String(e)); log.push('ERROR ' + e); }
  return { ok: bad.length === 0, log };
})();
