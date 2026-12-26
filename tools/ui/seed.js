/* For screenshots of member pages: sign up a fresh account and add one item. Resolves to window.SEED.
   Extend it so every member page has something to show (the app's own main objects). */
(async function () {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 30000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(150); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  function type(input, value) {
    input.focus(); input.value = value;
    input.dispatchEvent(new Event('input', { bubbles: true })); input.dispatchEvent(new Event('change', { bubbles: true }));
  }
  try {
    if (location.hash !== '#auth/signup') window.UI_READY = false;
    location.hash = '#auth/signup';
    await until(() => window.UI_READY && $$('.au-card input').length >= 3, 'sign-up');
    const inputs = $$('.au-card input[type=text], .au-card input[type=email], .au-card input[type=password]');
    type(inputs[0], 'Sam Rivera'); type(inputs[1], 'shots' + Date.now() + '@example.com'); type(inputs[2], 'Hb-' + Math.random().toString(36).slice(2) + '-Kq7');
    const tick = $('.au-card input[type=checkbox]'); if (tick && !tick.checked) tick.click();
    $$('.anvil-role-btn-block button').find((b) => /Create account/.test(b.textContent)).click();
    await until(() => location.hash === '#home' && window.UI_READY, 'home', 60000);
    // something real on every member page: a scenario played to its vote, two rounds of another, a Monday move
    const answer = 'I tell the chair today, before anyone else, and write down the conditions on which I would stop. Then I ask the two doubters what they would need to see, and I name who decides and by when.';
    async function go(hash, ready, what) { window.UI_READY = false; location.hash = hash; await until(() => window.UI_READY && ready(), what, 60000); }
    async function round(ticks) {
      const box = await until(() => { const b = $('.br-write textarea'); return b && b.offsetParent && b; }, 'answer box'); type(box, answer);
      $$('.br-write button').pop().click();
      const boxes = await until(() => { const b = $$('.br-point input'); return b.length === 6 && b[0].offsetParent && b; }, 'six points');
      ticks.forEach((i) => boxes[i].click()); await sleep(150);
      $$('button').find((b) => b.textContent.includes('See how the table reacts')).click();
      return until(() => $$('button').find((b) => b.offsetParent && (b.textContent.includes('Next round') || b.textContent.includes('Hear the vote'))), 'result');
    }
    await go('#boardroom/crisis', () => $('.br-write textarea'), 'crisis');
    const paid = !$('.br-write textarea').offsetParent;   // with a test payment key the other scenarios are locked
    for (let i = 0; i < 5 && !paid; i++) { (await round([0, 1, 2, 4])).click(); await sleep(500); }
    await go('#boardroom/vote', () => $('.br-write textarea'), 'vote');
    for (let i = 0; i < 2; i++) { (await round([0, 1, 3])).click(); await sleep(500); }
    await go('#home', () => $('.hm-add input'), 'home again');
    type($('.hm-add input'), 'Ask two directors what they would need to see to say yes'); $('.hm-add button').click();
    await until(() => $('.mv'), 'the Monday move');
    window.SEED = { home: '#home', vote: '#boardroom/vote', end: '#boardroom/crisis', list: '#boardroom', module: '#module/core-decide', case: '#cases/tylenol',
      credentials: '#credentials', profile: '#profile', exam: '#exam/core', challenge: '#challenge/ch-core-decide' };
    return window.SEED;
  } catch (e) {
    return { error: String(e && e.message || e) };
  }
})();
