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
    // round 2: something of their own on every working page, typed the way a member types it
    const shown = (e) => e && e.getClientRects().length > 0;
    const button = (words) => $$('button').find((b) => shown(b) && b.textContent.trim().startsWith(words));
    async function press(words) { (await until(() => button(words), 'button ' + words)).click(); }
    async function field(label, value) {
      const box = await until(() => {
        const l = $$('.ui-shell label.ui-field').find((x) => shown(x) && x.textContent.trim().startsWith(label));
        return l && l.querySelector('input, textarea, select');
      }, 'field ' + label);
      if (box.tagName === 'SELECT') { box.selectedIndex = value; box.dispatchEvent(new Event('change', { bubbles: true })); } else type(box, value);
    }
    async function check(words) {
      const l = await until(() => $$('.anvil-role-cs-check').find((x) => shown(x) && x.textContent.includes(words)), 'tick ' + words);
      l.querySelector('input').click();
    }
    const at = (page) => location.hash.startsWith('#' + page + '/') && location.hash !== '#' + page + '/new';
    await go('#hostile/plant', () => $('.ho .br-write textarea'), 'hostile');
    if (shown($('.ho .br-write textarea'))) {
      const lines = ['We should close the older of the two plants by the end of March and move its orders to the other one. It is obviously the cheaper way, and the team is fully on board.',
        'I hear you. It is a hard call and we looked at it from every side.',
        'The saving is 4 million a year, and I stop if more than two large customers have left by June.',
        'I own it. On the first day I tell the plant myself, before the press hears it.'];
      for (const line of lines) {
        const n = $$('.ho-turn').length;
        type(await until(() => { const b = $('.ho .br-write textarea'); return shown(b) && b.value === '' && b; }, 'the reply box'), line);
        await sleep(100); await press(n || shown($('.ho-now .q')) ? 'Reply' : 'Put it to the board');
        await until(() => $$('.ho-turn').length > n || (n === 0 && shown($('.ho-now .q'))) || button('Defend it again'), 'the next question');
        await sleep(700);
      }
    }
    await go('#mine/new', () => shown($('.wk .ui-field input')), 'own case');
    await field('A short title', 'The supplier who wants out');
    await field('What is going on?', 'Karen Whitfield runs Brightwell Metals, which makes a third of our parts. On 3 March she told me she wants to stop in June. Karen says the price is too low.');
    await field('What do you have to decide?', 'Whether we pay Brightwell more, or move the work to a second supplier before the summer.');
    await field('What you would do now', 'I pay the higher price for six months and use the time to test a second supplier.');
    await press('Find the names');
    await until(() => $$('.mk-row').length >= 2, 'the names');
    await check('I read it'); await sleep(200); await press('Save this version');
    await until(() => at('mine') && shown($('.mn-body')), 'the saved case', 40000);
    const mine = location.hash;
    await go('#memo/new', () => shown($('.mm-form input')), 'memo');
    await field('Title', 'Closing the Lakeside shop'); await field('To', 'The board'); await field('From', 'Sam Rivera');
    await field('The decision', 'Close the Lakeside shop on 30 June and move its two best people to the Mill Street shop.');
    await field('Why now', 'It lost 210,000 last year and the lease ends in July. Signing again binds us for five years.');
    const opts = $$('.mm-opt');
    [['Close in June', 'Ends the loss, no new lease', '90,000 to close, eight jobs'], ['Sign for one more year', 'Time to try a smaller shop', 'Another 200,000 at risk']]
      .forEach((row, i) => Array.from(opts[i].querySelectorAll('input, textarea')).forEach((b, k) => type(b, row[k] || '')));
    await field('The biggest risk', 'Regular customers go to a competitor instead of Mill Street. We write to them in May.');
    await field('We stop if', 'Mill Street sales have not grown by 5% before 30 September');
    await field('What you ask', 'Approve the closing and 90,000 for it by 12 May.');
    await press('Save');
    await until(() => at('memo'), 'the saved memo', 40000);
    const memo = location.hash;
    await go('#coach', () => shown($('.wk h1')), 'coach');
    await field('The name your clients', 'Sam Rivera'); await field('Your practice', 'Rivera Coaching'); await press('Open my desk');
    await until(() => button('Make a link'), 'the desk');
    await field('Your name for them', 'J. from the clinic'); await press('Make a link');
    await until(() => button('Copy link'), 'the invitation', 30000); await sleep(1200);
    if ($('.cs-linkbox')) await press('Close');   // a browser that refuses the clipboard shows the link instead
    await go('#invoices', () => shown($('.wk h1')), 'invoices');
    await field('Your name or business', 'Rivera Coaching'); await field('Address', '12 Example Street\nSampletown');
    await field('How to pay you', 'By bank transfer within 30 days.'); await press('Save my details'); await sleep(1500);
    await go('#invoices/new', () => shown($('.iv-line input')), 'new invoice');
    await field('Name and address as', 'Example Clinic\n4 Sample Road'); await field('Currency', 'CAD');
    const cells = $$('.iv-line input');
    type(cells[0], 'Coaching session, 60 minutes'); type(cells[1], '3'); type(cells[2], '180');
    const tax = $$('.iv-tax input');
    type(tax[0], 'Sales tax'); type(tax[1], '5');
    await press('Make the invoice');
    await until(() => at('invoices') && shown($('.is')), 'the invoice', 40000);
    const invoice = location.hash;
    await go('#circle', () => shown($('.gc input')), 'peer group');
    await field('Name of the group', 'First Tuesday'); await field('Your name in the group', 'Sam'); await field('Your industry', 1);
    await check('I will keep these rules'); await press('Start the group');
    await until(() => at('circle') && button('Copy the invitation link'), 'the group', 40000);
    const circle = location.hash;
    window.SEED = { hostile: '#hostile/plant', mine, memo, invoice, circle, home: '#home', vote: '#boardroom/vote', end: '#boardroom/crisis', list: '#boardroom', module: '#module/core-decide', case: '#cases/tylenol',
      credentials: '#credentials', profile: '#profile', exam: '#exam/core', challenge: '#challenge/ch-core-decide' };
    return window.SEED;
  } catch (e) {
    return { error: String(e && e.message || e) };
  }
})();
