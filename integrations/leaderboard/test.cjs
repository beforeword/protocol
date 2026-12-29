// Exercise actual DOM controls against the published counts, independent of board.js.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {JSDOM, VirtualConsole} = require('jsdom');
const source = require('../../research/reading-29/summary.json');
const root = process.argv[2];
if (!root) throw Error('Supply the generated public directory');
let changes = 0;
for (const prefix of ['', '/ru']) {
  const route = prefix + '/protocol/leaderboard/';
  const html = fs.readFileSync(path.join(root,route,'index.html'),'utf8');
  const errors = [];
  const sink = new VirtualConsole().on('jsdomError', e => errors.push(e));
  const dom = new JSDOM(html, {
    url:'https://beforeword.xyz'+route, runScripts:'dangerously', virtualConsole:sink,
    beforeParse(window){window.matchMedia = () => ({matches:false});}
  });
  const d = dom.window.document;
  const select = name => d.getElementById(name);
  const options = name => Array.from(select(name).options, o => o.value);
  assert.equal(d.documentElement.lang, prefix ? 'ru' : 'en');
  assert.equal(d.querySelector('nav a').pathname, prefix + '/');
  assert.equal(select('mode').value,'2.9');
  assert.equal(select('metric').value,'paths');
  assert.equal(select('pass').value,'1');
  assert.equal(options('metric').length,16);
  assert.equal(options('mode').length,6);
  assert.equal(options('pass').length,4);
  for (const metric of options('metric')) {
    const score = r => metric.startsWith('pair') ? r.summary.pairs[Number(metric.slice(-1))-1]
      : r.summary[metric] ?? r.summary.sections[metric];
    for (const mode of options('mode')) {
      for (const pass of options('pass')) {
        select('mode').value = mode;
        select('metric').value = metric;
        select('pass').value = pass;
        select('pass').dispatchEvent(new dom.window.Event('change'));
        const cases = [...d.querySelectorAll('#board article')];
        assert.equal(cases.length,mode === 'all' ? 20 : 4);
        const seen = new Set();
        let last = Infinity;
        let place = 0;
        const labels = new Map(Array.from(select('mode').options, o => [o.text,o.value]));
        for (const [index, row] of cases.entries()) {
          const href = row.querySelector('a');
          assert.equal(href.pathname, prefix + '/protocol/benchmark/results/');
          assert.equal(href.hash,'#journal29');
          const q = new URL(href.href).searchParams;
          const id = Number(q.get('model29'));
          const run = Number(q.get('pass29'));
          const condition = labels.get(row.querySelector('small').textContent.split(' · ')[0]);
          const key = id + '/' + condition;
          assert(!seen.has(key));
          seen.add(key);
          assert.equal(row.querySelector('strong').textContent,source.models[id]);
          if (mode !== 'all') assert.equal(condition, mode);
          const runs = source.runs.filter(r => r.model === id && r.mode === condition);
          const expected = pass === 'min' ? runs.sort((a,b) => score(a)-score(b)||a.pass-b.pass)[0]
            : runs.find(r => r.pass === Number(pass));
          assert.equal(run,expected.pass);
          const count = Number(row.querySelector('b').textContent.replace(/\D/g,''));
          assert.equal(count,score(expected));
          const denominator = Number(row.querySelector('.den').textContent.replace(/\D/g,''));
          assert.equal(denominator,metric === 'paths' ? 1500 : metric === 'tasks' ? 1000
            : metric === 'groups' || metric.startsWith('pair') ? 250 : 100);
          assert(count <= last);
          if (count !== last) place = index + 1;
          assert.equal(Number(row.querySelector('.rank').textContent),place);
          last = count;
        }
        assert.equal(select('language').search,dom.window.location.search);
        changes++;
      }
    }
  }
  assert.deepEqual(errors,[]);
  dom.window.close();
}
console.log(changes,'language, mode, metric and run combinations passed');
