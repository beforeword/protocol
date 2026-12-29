function ranking(rows, mode, metric, pass) {
  const chosen = rows.filter(r => mode === 'all' || r.mode === mode).map(r => {
    const values = r.runs.map(x => x[metric]);
    const i = pass === 'min' ? values.indexOf(Math.min(...values)) : Number(pass) - 1;
    return {id:r.id, mode:r.mode, pass:i + 1, value:values[i]};
  });
  chosen.sort((a,b) => b.value - a.value);
  let rank = 0;
  chosen.forEach((r,i) => {
    if (!i || chosen[i-1].value !== r.value) rank = i + 1;
    r.rank = rank;
  });
  return chosen;
}

(() => {
  const el = id => document.getElementById(id);
  const data = JSON.parse(el('data').textContent);
  const ru = document.documentElement.lang === 'ru';
  const number = n => new Intl.NumberFormat(ru ? 'ru-RU' : 'en-US').format(n);
  const controls = ['mode','metric','pass'].map(el);
  const params = new URLSearchParams(location.search);
  controls.forEach(field => {
    if ([...field.options].some(o => o.value === params.get(field.id))) field.value = params.get(field.id);
    field.addEventListener('change', render);
  });
  function node(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }
  function render() {
    const [mode, metric, pass] = controls.map(c => c.value);
    const rows = ranking(data.rows, mode, metric, pass);
    const info = data.metrics[metric];
    const fragment = document.createDocumentFragment();
    for (const row of rows) {
      const box = node('article');
      const label = node('div');
      label.append(node('strong','',data.models[row.id]),
        node('small','',data.modes[row.mode] + ' · ' + data.run + ' ' + row.pass));
      const track = node('div','track');
      track.setAttribute('aria-hidden','true');
      const fill = node('div','fill');
      fill.style.width = (100 * row.value / info.n) + '%';
      track.append(fill);
      const value = node('div','number');
      value.append(node('b','',number(row.value)), node('span','den',' / ' + number(info.n)));
      const journal = node('a','',data.journal);
      journal.href = data.base + 'benchmark/results/?' + info.example +
        '&model29=' + row.id + '&pass29=' + row.pass + '#journal29';
      journal.setAttribute('aria-label', [data.journal,data.models[row.id],data.modes[row.mode],
        data.run + ' ' + row.pass].join(' · '));
      box.append(node('span','rank',row.rank), label, track, value, journal);
      fragment.append(box);
    }
    el('board').replaceChildren(fragment);
    el('status').textContent = info.title + ' · ' + data.modes[mode] + ' · ' + controls[2].selectedOptions[0].text;
    el('description').textContent = [info.hint, pass === 'min' ? data.min : '',
      ['core','all'].includes(mode) ? data.gate : ''].filter(Boolean).join(' ');
    const query = new URLSearchParams(controls.map(f => [f.id,f.value])).toString();
    el('language').search = query;
    if (location.protocol === 'http:' || location.protocol === 'https:') {
      history.replaceState(null, '', '?' + query + location.hash);
    }
  }
  render();
})();
