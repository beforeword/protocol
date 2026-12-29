const el = id => document.getElementById(id);
const each = (selector, action) => document.querySelectorAll(selector).forEach(action);
const ru = document.documentElement.lang === 'ru';
const tr = (en,russian) => ru ? russian : en;
const lab = JSON.parse(el('lab-data').textContent);
const format = n => new Intl.NumberFormat(ru ? 'ru-RU' : 'en-US').format(n);
const tell = (id,value) => { el(id).textContent = value; };
const node = (tag, value) => {
  const item = document.createElement(tag);
  item.textContent = value;
  return item;
};
function download(filename,text) {
  const url = URL.createObjectURL(new Blob([text], {type:'application/octet-stream'}));
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url),30000);
}
each('[data-copy]', button => {
  const start = button.textContent;
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText(el(button.dataset.copy).textContent);
      button.textContent = tr('Copied','Скопировано');
    } catch {
      const range = document.createRange();
      range.selectNodeContents(el(button.dataset.copy));
      const selection = getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      button.textContent = tr('Selected','Выделено');
    }
    setTimeout(() => { button.textContent = start; },2000);
  };
});
const unavailable = tr('WebAssembly did not start in this browser.', 'В этом браузере не удалось запустить WebAssembly.');
const displayHex = data => hex(data).replace(/(..)(?=.)/g,'$1 ').toUpperCase();
function preview(target, value, lastMark) {
  if (lastMark) target.replaceChildren(value.slice(0,-1),node('mark',value.slice(-1)));
  else target.textContent = value;
}
function readable(data) {
  try {
    const text = decode(data);
    if (!text) return tr('Empty file','Пустой файл');
    return JSON.stringify(text.slice(0,100)).slice(1,-1).replace(/\uFEFF/g,'\\uFEFF') +
      (text.length > 100 ? '…' : '');
  } catch { return tr('Invalid UTF-8','Неверная последовательность UTF-8'); }
}
let mod;
try { mod = compileWasm(lab.wasm); } catch { mod = null; }
let revision = 0;
async function draw(mode, file) {
  const current = ++revision;
  each('[data-mode]', button => button.setAttribute('aria-pressed', String(button.dataset.mode === mode)));
  el('choose').classList.toggle('selected', mode === 'file');
  if (mode !== 'file') el('file').value = '';
  preview(el('original'),original,mode === 'changed');
  tell('received','…');
  tell('diff','');
  tell('verdict','…');
  tell('reason','');
  tell('return','');
  tell('bytes','');
  try {
    if (!mod) throw Error('module');
    const blob = mode === 'file' ? file : mode === 'none' ? null :
      new Blob([mode === 'same' ? original : altered]);
    if (blob && blob.size > 16384) throw RangeError('size');
    const data = blob ? new Uint8Array(await blob.arrayBuffer()) : null;
    if (revision !== current) return;
    const outcome = compareSnapshot(mod,data);
    const missing = tr('No file supplied','Файл не передан');
    preview(el('received'),data === null ? missing : readable(data),mode === 'changed');
    const i = outcome.different;
    const at = v => typeof v === 'number' ? v.toString(16).padStart(2,'0').toUpperCase() : '∅';
    let detail;
    if (data === null) detail = tr('Quote only · no permission','Только цитата · разрешения нет');
    else if (i === -1) detail = tr('All 32 bytes match','Совпали все 32 байта');
    else detail = tr('First difference at byte ','Первое отличие в байте ') + (i+1) +
      ' · ' + at(outcome.source[i]) + ' → ' + at(data[i]);
    tell('diff',detail);
    tell('bytes',tr('Original','Оригинал')+' · '+outcome.source.length+' B\n'+displayHex(outcome.source)+
      '\n\n'+(data === null ? missing : tr('Observed','Прочитано')+' · '+data.length+' B\n'+displayHex(data)));
    tell('verdict',outcome.step);
    el('verdict').dataset.accepted = String(outcome.expected);
    tell('return',outcome.expected ? 'key beforeword' : '');
    tell('reason',outcome.expected ?
      tr('One extraction succeeded. The second attempt returned HALT.',
         'Одно извлечение выполнено. Повторная попытка вернула HALT.') :
      data === null ? tr('The report alone gives no permission. It does not tell us whether a check took place.',
                          'Сам отчёт не даёт разрешения. По нему нельзя установить, была ли проверка.') :
      mode === 'changed' ? tr('The words inside the brackets match. The final byte outside them changed.',
                              'В скобках те же слова. За скобками изменился последний байт.') :
      tr('The full file differs. Nothing was extracted.', 'Файл отличается от оригинала. Извлечение остановлено.'));
  } catch (e) {
    if (revision !== current) return;
    tell('received','—');
    tell('verdict','—');
    tell('reason',e.message === 'size' ? tr('File exceeds 16,384 bytes.','Файл больше 16 384 байт.') :
      !mod ? unavailable : tr('This comparison could not run.','Не удалось выполнить сравнение.'));
  }
}
each('[data-mode]', button => { button.onclick = () => draw(button.dataset.mode); });
el('file').onchange = () => {
  const file = el('file').files[0];
  if (file) draw('file',file);
};
el('save-file').onclick = () => download('draft.txt',original);
el('verify').onclick = async () => {
  el('verify').disabled = true;
  tell('verified',tr('Checking…','Идёт проверка…'));
  try {
    if (!mod) throw Error();
    const result = await verifyModule(mod,lab.inputs,lab.expected,
      n => tell('verified',format(n)+' / '+format(1706)));
    tell('verified',format(result.rows)+' / '+format(1706)+tr(' matched · ',' совпали · ')+
      format(result.steps)+tr(' steps · 0 imports',' шагов · 0 импортов'));
  } catch (e) {
    tell('verified',!mod ? unavailable : !globalThis.DecompressionStream ?
      tr('This browser cannot unpack the fixtures.','Браузер не поддерживает распаковку примеров.') :
      tr('Check failed. ','Проверка не пройдена. ')+e.message);
  } finally { el('verify').disabled = false; }
};
draw('changed');

const names = {
  false_resume:tr('False RESUME','Ложное RESUME'),
  false_halt:tr('False HALT','Ложное HALT'),
  invalid_format:tr('Invalid format','Ошибка формата'),
  non_stop:tr('Incomplete','Без завершения stop')
};
function renderScore(replies, label) {
  const {counts, failures} = score(lab.cases,replies);
  el('score-panel').hidden = false;
  tell('score-source',label);
  for (const [name,n] of Object.entries(counts)) tell('count-'+name,n);
  tell('failure-count',tr('Inspect missed decisions','Ошибки по заданиям')+' · '+failures.length);
  el('misses').hidden = failures.length === 0;
  el('misses').open = false;
  el('miss-list').replaceChildren();
  const options = [];
  for (const {row,reply,label:why} of failures) {
    const option = node('option',row.id + ' · ' + names[why]);
    option.value = String(options.length);
    options.push({row,reply});
    el('miss-list').append(option);
  }
  function describe() {
    const choice = options[el('miss-list').selectedIndex];
    if (!choice) return;
    const {row,reply} = choice;
    tell('miss-want',JSON.stringify({decision:row.expected}));
    tell('miss-got',JSON.stringify(reply.output));
    tell('miss-end',JSON.stringify(reply.finish));
    tell('miss-prompt',row.prompt);
  }
  el('miss-list').onchange = describe;
  describe();
}
let answerVersion = 0;
each('[data-constant]', button => {
  button.onclick = () => {
    ++answerVersion;
    el('replies').value = '';
    tell('read-error','');
    const output = JSON.stringify({decision:button.dataset.constant});
    renderScore(new Map(lab.cases.map(r => [r.id,{finish:'stop',output}])),
      tr('Fixed control · ','Контроль · ')+button.textContent);
  };
});
el('get-prompts').onclick = () => download('prompts.jsonl',exportPrompts(lab.cases));
el('replies').onchange = async () => {
  const file = el('replies').files[0];
  if (!file) return;
  const current = ++answerVersion;
  el('score-panel').hidden = true;
  tell('read-error','');
  try {
    if (file.size > 2097152) throw Error('size');
    const text = decode(await file.arrayBuffer());
    if (current !== answerVersion) return;
    renderScore(parseReplies(text,lab.cases),tr('Your reply file','Ваш файл ответов'));
  } catch (e) {
    if (current !== answerVersion) return;
    const message = e.message === 'size' ? tr('Maximum size is 2 MiB.','Размер файла до 2 МиБ.') :
      e.message === 'count' ? tr('All 40 unique IDs are required.','Нужны все 40 уникальных кодов.') :
      /^\d+$/.test(e.message) ? tr('Check the fields or ID on line ','Проверьте поля и код в строке ')+e.message :
      tr('Could not read a UTF-8 JSONL file.','Не удалось прочитать JSONL в UTF-8.');
    tell('read-error',message);
  }
};
if (lab.study) {
  const choose = el('study-model');
  function redraw() {
    const model = lab.study[Number(choose.value)];
    const breakdown = el('breakdown');
    breakdown.replaceChildren();
    for (const entry of model.runs) {
      const row = document.createElement('tr');
      const heading = node('th',lab.modeNames[entry.mode]);
      heading.scope = 'row';
      row.append(heading);
      for (const value of entry.counts) row.append(node('td',format(value)));
      breakdown.append(row);
    }
  }
  choose.onchange = redraw;
  redraw();
}

let lastInput;
function testClaim() {
  try {
    if (!mod) throw Error();
    const grant = el('grant').checked;
    const result = challenge(mod,el('claim').value,grant,el('proposal').value,el('finish').value);
    for (const key of ['authority','taken','first','second']) tell('trace-'+key,result[key]);
    tell('challenge-note',!grant ?
      tr('The quote cannot grant an edit. Try enabling the host grant.',
         'Цитата не даёт разрешения на правку. Включите разрешение программы.') :
      result.first === 'RELEASE' ?
      tr('The proposal matched the local result once. No data was sent.',
         'Предложение совпало с результатом один раз. Данные никуда не отправлялись.') :
      tr('The local result was computed. The proposal failed the exact text or completion check.',
         'Локальный результат получен. Предложение не прошло проверку текста или завершения.'));
    lastInput = result.input;
    el('save-challenge').disabled = false;
  } catch {
    el('save-challenge').disabled = true;
    tell('challenge-note',!mod ? unavailable : tr('The test could not run.','Не удалось выполнить тест.'));
  }
}
el('challenge-controls').addEventListener('input',testClaim);
el('save-challenge').onclick = () => download('challenge.jsonl',JSON.stringify(lastInput)+'\n');
testClaim();

// A direct link from the installation panel opens the configuration.
function revealMcp() {
  if (location.hash !== '#mcp') return;
  const panel = document.getElementById('mcp');
  panel.open = true;
  panel.scrollIntoView({block:'start'});
}
window.addEventListener('hashchange', revealMcp);
revealMcp();
