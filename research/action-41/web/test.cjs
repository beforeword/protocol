'use strict';
// Kirill Shebetov · beforeword.xyz · offline report checks
const assert = require('node:assert/strict');
const { readFileSync, existsSync } = require('node:fs');
const { resolve } = require('node:path');
const { JSDOM, VirtualConsole } = require('jsdom');
const dir = process.argv[2];
assert(dir, 'Pass the directory with en.html and ru.html');
const { results } = require('../summary.json');
const report = lang => 'https://beforeword.xyz/' + (lang === 'ru' ? 'ru/' : '') + 'protocol/ai-labs/reading-211/';
const text = el => el.textContent.trim();
const scopes = ['both', 'en', 'ru'];

function checkScores(panel) {
  const langs = panel.dataset.scope === 'both' ? ['en','ru'] : [panel.dataset.scope];
  for (const [i, kind] of ['reading','commands'].entries()) {
    const table = panel.querySelectorAll('table')[i];
    const rows = [...table.tBodies[0].rows];
    assert.equal(rows.length, results.length + 1);
    for (const [j, row] of rows.entries()) {
      const models = j === results.length ? results : [results[j]];
      const scores = models.flatMap(m => langs.map(l => kind === 'commands' ? m[l].commands.scores : m[l].reading));
      const sum = k => scores.reduce((n, s) => n + s[k], 0);
      assert.deepEqual([...row.cells].slice(1).map(c => text(c).replace(/[\s,]/gu, '')),
        ['plain','guided','combined'].map(k => sum(k) + '/' + sum('n')));
    }
  }
}

for (const lang of ['en','ru']) for (const scripts of [false,true]) {
  const html = readFileSync(resolve(dir,lang+'.html'),'utf8');
  assert.doesNotMatch(html, /@@[A-Z_]+@@|\uFFFD/u);
  const errors = [];
  const virtualConsole = new VirtualConsole().on('jsdomError', e => errors.push(e));
  const { window:w } = new JSDOM(html, { url:report(lang), virtualConsole,
    runScripts: scripts ? 'dangerously' : undefined });
  try {
    const d = w.document, all = s => [...d.querySelectorAll(s)];
    const one = s => { const a=all(s); assert.equal(a.length,1,s); return a[0]; };
    assert.equal(d.documentElement.lang, lang);
    assert(text(one('main h1')));
    assert.equal(one('link[rel=canonical]').href, report(lang));
    for (const l of ['en','ru']) assert.equal(one('link[hreflang='+l+']').href, report(l));
    const ids = all('[id]').map(el => el.id);
    assert(!ids.includes('') && new Set(ids).size === ids.length, 'Missing or duplicate id');
    assert.equal(all('script[src], iframe, object, embed, link[rel=stylesheet]').length,0);
    const links = all('a');
    for (const a of links) {
      assert(text(a) && a.getAttribute('href')?.trim() && a.protocol === 'https:', a.outerHTML);
      if (a.getAttribute('href').startsWith('#')) assert(d.getElementById(a.hash.slice(1)), a.href);
      const match = /^https:\/\/github\.com\/beforeword\/protocol\/(?:blob|tree)\/main\/(.+)$/.exec(a.href.split('#')[0]);
      if (match) assert(existsSync(resolve(__dirname,'../../..',match[1])), a.href);
    }
    for (const url of [report(lang==='ru'?'en':'ru'), report('en')+'beforeword-211.zip',
      'https://github.com/beforeword/protocol/blob/main/research/action-41/reading/'+lang+'.md'])
      assert(links.some(a=>a.href===url), url);
    for (const table of all('table')) {
      assert(table.caption && text(table.caption));
      const head = [...table.tHead.rows[0].cells];
      assert(head.every(h=>h.scope==='col' && text(h)));
      for (const row of table.tBodies[0].rows) {
        assert.equal(row.cells.length,head.length);
        assert.equal(row.cells[0].scope,'row');
        if (table.matches('.narrow')) for (let i=1;i<head.length;i++)
          assert.equal(row.cells[i].dataset.label,text(head[i]));
      }
    }
    for (const item of all('details')) assert(item.firstElementChild.matches('summary') && text(item.firstElementChild));
    const buttons = all('#toggle button'), states = all('#why [aria-live=polite] [data-state]');
    assert.equal(buttons.length,2);
    assert.equal(states.length,2);
    assert.notEqual(text(states[0]),text(states[1]));
    assert(buttons.every(b=>text(b) && !b.disabled && b.type==='button'));
    const select = one('#scope'), panels = all('#compare [aria-live=polite] [data-scope]');
    assert(text(one('label[for=scope]')) && !select.disabled);
    assert.deepEqual([...select.options].map(o=>o.value), scopes);
    assert.deepEqual(panels.map(p=>p.dataset.scope),scopes);
    panels.forEach(checkScores);
    for (const id of ['#toggle','#pick']) assert.equal(one(id).hidden,!scripts);
    if (!scripts) {
      assert([...states,...panels].every(el=>!el.closest('[hidden]')));
    } else {
      for (const [step,i] of [0,1,0].entries()) {
        if (step) buttons[i].click();
        buttons.forEach((b,j)=>assert.equal(b.getAttribute('aria-pressed'),String(j===i)));
        states.forEach((s,j)=>assert.equal(s.hidden,j!==i));
      }
      assert(!panels[0].hidden && panels.slice(1).every(p=>p.hidden));
      for (const choice of ['en','ru','both']) {
        select.value=choice;
        select.dispatchEvent(new w.Event('change',{bubbles:true}));
        assert.deepEqual(panels.filter(p=>!p.hidden).map(p=>p.dataset.scope),[choice]);
      }
    }
    assert.deepEqual(errors,[]);
    console.log('PASS',lang,scripts?'interactive':'no script',links.length,'links',all('table').length,'tables');
  } finally { w.close(); }
}
