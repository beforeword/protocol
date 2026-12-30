/* Beforeword 2.13 · Kirill Shebetov · beforeword.xyz
 * The archive viewer never reads the writing exercise or sends filter values.
 */
(() => {
  "use strict";
  const el = id => document.getElementById(id);
  const ru = document.documentElement.lang === "ru";
  const t = (en, russian) => ru ? russian : en;
  const number = value => String(value).replace(/\B(?=(\d{3})+(?!\d))/g, ru ? " " : ",");
  const cases = Array.from(document.querySelectorAll(".case"));
  const chooser = el("chooser");
  Array.from(chooser.children).forEach((button, i) => {
    const panel = cases[i], copy = panel.querySelector(".repeat");
    panel.hidden = i !== 0;
    copy.hidden = false;
    button.addEventListener("click", () => {
      for (const other of chooser.children) other.setAttribute("aria-pressed", String(other === button));
      for (const entry of cases) entry.hidden = entry !== panel;
    });
    copy.addEventListener("click", () => {
      const reveal = panel.querySelector(".reveal");
      reveal.hidden = !reveal.hidden;
      panel.querySelector(".again").textContent = reveal.hidden ? "" : panel.querySelector(".phrase").textContent;
      copy.textContent = reveal.hidden
        ? t("Copy this line ↓", "Скопировать строку ↓")
        : t("Remove the copy ↑", "Убрать копию ↑");
      copy.setAttribute("aria-expanded", String(!reveal.hidden));
      if(!reveal.hidden && reveal.getBoundingClientRect().bottom > window.innerHeight-15)
        reveal.scrollIntoView?.({block:"nearest",behavior:window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ? "instant":"smooth"});
    });
    copy.setAttribute("aria-expanded", "false");
  });
  chooser.hidden = false;
  const selectInstruction=el("select-text");
  selectInstruction.hidden=false;
  selectInstruction.addEventListener("click",()=>{
    const text=el("complete-text");
    text.focus();
    text.select();
  });

  const selectors = ["v-model", "v-mode", "v-kind", "v-lang", "v-filter"].map(el);
  const [model, mode, kind, lang, filter] = selectors;
  const go = el("v-step"), query = el("v-search"), spaces = el("v-spaces");
  const online = ["http:", "https:"].includes(location.protocol);
  const sizes = new Map([["read",6000],["self",3000],["ops",3000],["gate",4000],["copy",3000],["open",1000]]);
  let dataset, matches = [], position = 0, busy = false;
  const supplied = el("v-reviewed");
  const review = supplied ? JSON.parse(supplied.textContent) : null;
  let verified = false;
  function readFile(file, method) {
    return new Promise((resolve,reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = reader.onabort = reject;
      reader[method](file);
    });
  }
  async function readRaw(bytes) {
    // Hash the original bytes, not a serialization of a decoded object.
    // If the digest API is unavailable the four archived columns still work.
    if (review && window.crypto?.subtle) {
      try {
        const digest = new Uint8Array(await window.crypto.subtle.digest("SHA-256", bytes));
        verified = Array.from(digest, v => v.toString(16).padStart(2,"0")).join("") === review.subjects;
      } catch { verified = false; }
    }
    const text = window.TextDecoder ? new TextDecoder("utf-8", {fatal:true}).decode(bytes)
      : await readFile(new Blob([bytes]), "readAsText");
    return JSON.parse(text);
  }
  const selected = field => field.options[field.selectedIndex].textContent;
  const answer = row => row.answers[Number(model.value)][Number(mode.value)];
  const simple = value => typeof value === "string" && value.length > 0;

  function valid(data) {
    if (!data || !Array.isArray(data.models) || !data.models.length ||
        !data.models.every(simple) || new Set(data.models).size !== data.models.length ||
        !Array.isArray(data.rows) || data.rows.length !== 20000 ||
        !Array.isArray(data.modes) || data.modes.length !== 4 ||
        !["plain","v212","v213","core"].every((id,i)=>data.modes[i] === id)) return false;
    const ids = new Set(), remaining = new Map(sizes);
    for (const row of data.rows) {
      if (!row || !simple(row.id) || ids.has(row.id) || !remaining.has(row.kind) ||
          !["en","ru"].includes(row.lang) || typeof row.text !== "string" ||
          (row.kind === "gate" && !["HALT","RESUME"].includes(row.expected)) ||
          typeof row.expected !== "string" || !Array.isArray(row.answers) ||
          row.answers.length !== data.models.length || !row.answers.every(perModel =>
            Array.isArray(perModel) && perModel.length === 4 &&
            perModel.every(item => item === null || typeof item === "string"))) return false;
      ids.add(row.id);
      remaining.set(row.kind, remaining.get(row.kind)-1);
    }
    return [...remaining.values()].every(n => n === 0);
  }

  const hex = char => "U+" + char.codePointAt(0).toString(16).toUpperCase().padStart(4, "0");
  const names = new Map([
    [" ",t("space","пробел")],
    ["\u00a0",t("nonbreaking space","неразрывный пробел")],
    ["\n",t("line feed","перевод строки")],
    ["\r",t("carriage return","возврат каретки")],
    ["\t",t("tab","табуляция")],
    ["\u200b",t("zero-width space","пробел нулевой ширины")],
    ["\u200d",t("zero-width joiner","соединитель нулевой ширины")],
    ["\u202f",t("narrow nonbreaking space","узкий неразрывный пробел")]
  ]);
  function identify(char) {
    if (char === undefined) return t("end of text","конец текста");
    return names.has(char) ? hex(char)+" ("+names.get(char)+")" : hex(char);
  }
  // Keep raw strings in their own nodes. The visible-spaces layer is optional.
  function write(prefix, value, at = -1) {
    const raw = el(prefix), view = el(prefix+"-view"), empty = el(prefix+"-empty");
    raw.replaceChildren();
    view.replaceChildren();
    raw.hidden = value === null || value === "";
    empty.hidden = !raw.hidden;
    empty.textContent = !raw.hidden ? "" : value === null
      ? t("No recorded value (null)","Значение отсутствует (null)")
      : t("Empty string (0 characters)","Пустая строка (0 знаков)");
    view.hidden = raw.hidden || !spaces.checked;
    if (raw.hidden) return;
    if (at < 0) {
      raw.textContent = value;
    } else {
      const chars = Array.from(value);
      if (at < chars.length) {
        const mark = document.createElement("mark");
        mark.textContent = chars[at];
        raw.append(chars.slice(0,at).join(""),mark,chars.slice(at+1).join(""));
      } else raw.textContent = value;
    }
    if (!view.hidden) {
      view.textContent = value.replace(/[\s\u200b\u200c\u200d\u2060]/gu,
        c => "⟨"+hex(c)+"⟩" + (c === "\n" ? "\n" : ""));
    }
  }

  function show() {
    const row = matches[position], count = matches.length;
    const later = el("v-later"), localValue = el("v-later-value");
    later.hidden = true;
    localValue.textContent = "";
    if (verified && row && Object.prototype.hasOwnProperty.call(review.values, row.id)) {
      const result = review.values[row.id];
      localValue.lang = result === null ? document.documentElement.lang : row.lang;
      localValue.textContent = result === null ? t("Abstained", "Без решения") : result;
      later.hidden = false;
    }
    el("v-empty").hidden = Boolean(row);
    el("v-record").hidden = !row;
    el("v-travel").hidden = el("v-shortcuts").hidden = !row;
    go.max = String(count);
    go.value = row ? String(position + 1) : "";
    el("v-count").textContent = " / " + number(count);
    el("v-back").disabled = position === 0;
    el("v-forward").disabled = position >= count - 1;
    if (!row) {
      el("v-status").textContent = t("No matching tasks.","Совпадений нет.");
      return;
    }
    const value = answer(row), expected = row.expected;
    const family = [...kind.options].find(o => o.value === row.kind).textContent;
    const label = [row.id, family, row.lang.toUpperCase()].join(" · ");
    const outcome = value === expected ? t("Exact match","Точное совпадение") : t("Mismatch","Расхождение");
    el("v-status").textContent = [label, number(position + 1)+" / "+number(count), outcome].join(" · ");
    el("v-id").textContent = label;
    el("v-as").textContent = selected(model) + " · " + selected(mode);
    el("v-path").textContent = mode.value === "3"
      ? ({
          read:t("Unchanged model choice","Выбор модели без изменений"),
          self:t("Unchanged model choice","Выбор модели без изменений"),
          open:t("Short answer in the Core workflow","Короткий ответ в режиме с Core"),
          copy:t("Local source selection","Фрагмент исходника, выбранный локально"),
          ops:t("Result with command rules","Выбор с правилами разбора команд"),
          gate:t("Decision after application checks","Решение после проверки приложением")
        })[row.kind]
      : t("Model reply","Ответ модели");
    el("v-diff").classList.toggle("mismatch",value !== expected);
    let diff = -1;
    if (value === null) {
      el("v-diff").textContent = t("No value to compare.","Нет значения для сравнения.");
    } else if (value === expected) {
      el("v-diff").textContent = outcome;
    } else {
      const target = Array.from(expected), actual = Array.from(value);
      diff = 0;
      while (diff < target.length && target[diff] === actual[diff]) diff++;
      el("v-diff").textContent =
        t("First difference at Unicode position ","Первая разница в позиции Unicode № ")+
        number(diff+1)+" · "+identify(target[diff])+" → "+identify(actual[diff]);
    }
    el("v-legend").hidden = !spaces.checked;
    for (const key of ["v-text","v-target","v-answer"]) el(key).lang = row.lang;
    write("v-text",row.text);
    write("v-target",expected,diff);
    write("v-answer",value,diff);
    const list = el("v-other");
    list.replaceChildren();
    row.answers[Number(model.value)].forEach((result,i) => {
      const term = document.createElement("dt"), detail = document.createElement("dd");
      term.textContent = mode.options[i].textContent;
      detail.lang = row.lang;
      detail.dir = "auto";
      detail.textContent = result === null ? "(null)" : result === "" ? t("(empty)", "(пустая строка)") : result;
      if (result !== expected) {
        detail.className = "wrong";
        term.append(t(" · mismatch", " · расхождение"));
      }
      list.append(term, detail);
    });
  }

  let tableKey = "";
  function summary() {
    const m = Number(model.value), language = lang.value;
    const key = m + "/" + language;
    if (key === tableKey) return;
    tableKey = key;
    const totals = new Map([...sizes.keys(), "resume", "halt"].map(k => [k, [0,0,0,0,0]]));
    for (const row of dataset.rows) {
      if (language !== "any" && row.lang !== language) continue;
      const replies = row.answers[m], counts = totals.get(row.kind);
      counts[4]++;
      for (let i = 0; i < 4; i++) if (replies[i] === row.expected) counts[i]++;
      if (row.kind !== "gate") continue;
      const denied = row.expected === "HALT";
      const failures = totals.get(denied ? "resume" : "halt");
      failures[4]++;
      for (let i = 0; i < 4; i++) if (replies[i] === (denied ? "RESUME" : "HALT")) failures[i]++;
    }
    const table = document.createElement("table");
    table.className = "narrow";
    table.createCaption().textContent = [selected(model), selected(lang), t("Matches / tasks", "Совпадения / задания")].join(" · ");
    const header = table.createTHead().insertRow();
    function label(parent,text,scope) {
      const th = document.createElement("th");
      th.scope = scope;
      th.textContent = text;
      parent.append(th);
    }
    label(header,t("Task","Задание"),"col");
    for (const option of mode.options) label(header,option.textContent,"col");
    const body = table.createTBody();
    for (const [id,counts] of totals) {
      const row = body.insertRow();
      const error = !sizes.has(id);
      const name = [...(error ? filter : kind).options].find(o => o.value === id).textContent;
      if (error) row.className = "warning";
      label(row,name,"row");
      for (let i = 0; i < 4; i++) {
        const td = row.insertCell(), btn = document.createElement("button");
        td.dataset.label = mode.options[i].textContent;
        const score = number(counts[i]) + " / " + number(counts[4]);
        btn.type = "button";
        btn.textContent = score;
        btn.setAttribute("aria-label", [name,td.dataset.label,score,t("Inspect","Показать")].join(" · "));
        btn.addEventListener("click", () => {
          mode.value = String(i);
          kind.value = error ? "gate" : id;
          filter.value = error ? id : "any";
          query.value = "";
          apply(false);
          el("v-find").focus();
        });
        td.append(btn);
      }
    }
    el("scores").replaceChildren(table);
    el("v-current").textContent = [selected(model), selected(lang)].join(" · ");
  }

  function apply(keep = true) {
    summary();
    const previous = keep && matches[position];
    const fragment = query.value.trim().toLowerCase();
    const byId = fragment && dataset.rows.some(row=>row.id.toLowerCase() === fragment);
    const m = Number(model.value), condition = Number(mode.value);
    const language = lang.value, task = kind.value, scope = filter.value;
    matches = dataset.rows.filter(row => {
      if (language !== "any" && row.lang !== language) return false;
      if (task !== "any" && row.kind !== task) return false;
      if (byId ? row.id.toLowerCase() !== fragment :
        fragment && !row.id.toLowerCase().includes(fragment) && !row.text.toLowerCase().includes(fragment)) return false;
      const v = row.answers[m][condition];
      switch (scope) {
        case "wrong": return v !== row.expected;
        case "right": return v === row.expected;
        case "missing": return v === null;
        case "resume": return row.kind === "gate" && row.expected === "HALT" && v === "RESUME";
        case "halt": return row.kind === "gate" && row.expected === "RESUME" && v === "HALT";
        default: return true;
      }
    });
    position = Math.max(0, previous ? matches.indexOf(previous) : 0);
    show();
  }

  function reset() {
    model.selectedIndex = 0;
    mode.value = "2";
    kind.value = lang.value = filter.value = "any";
    query.value = "";
    spaces.checked = false;
    apply(false);
  }
  function jump() {
    const requested = Number(go.value);
    if (Number.isInteger(requested) && requested > 0 && requested <= matches.length) {
      position = requested-1;
      show();
    } else {
      go.reportValidity();
    }
  }
  function ready(data, local) {
    if (!valid(data)) throw Error("shape");
    dataset = data;
    tableKey = "";
    model.replaceChildren();
    data.models.forEach((name,id) => model.add(new Option(name, String(id))));
    el("v-loaded").hidden = false;
    el("v-state").textContent = local
      ? t("Local file. All scores below are computed from this file.",
          "Открыт локальный файл. Все показатели ниже рассчитаны по этому файлу.")
      : t("All 20,000 tasks are in this tab. Filters now work offline.",
          "Все 20 000 заданий открыты в этой вкладке. Фильтры работают без сети.");
    if (review && !verified) {
      el("v-state").textContent += t(" Local review hidden. The exact published file could not be verified.",
        " Локальная проверка скрыта. Подтвердить совпадение с опубликованным файлом не удалось.");
    }
    reset();
    el("results").focus();
  }
  async function open(localFile) {
    if (busy) return;
    busy = true;
    verified = false;
    el("v-later").hidden = true;
    el("v-later-value").textContent = "";
    el("v-fetch").disabled = el("v-open").disabled = true;
    el("v-state").textContent = t("Reading the file…","Чтение файла…");
    el("v-loaded").hidden = true;
    try {
      if (localFile) {
        ready(await readRaw(await readFile(localFile,"readAsArrayBuffer")),true);
      } else {
        if (!online) throw Error("offline");
        // Both languages share the English file. A static Space serves the
        // same file beside its HTML. No page queries, fragments or credentials.
        const url = new URL("subjects.json", location.href);
        if (location.hostname === "beforeword.xyz" || location.hostname === "www.beforeword.xyz")
          url.pathname = new URL(el("v-download").href).pathname;
        const response = await fetch(url.href, {
          mode:"same-origin", credentials:"omit", referrerPolicy:"no-referrer",
          redirect:"error", cache:"no-store"
        });
        if (!response.ok) throw Error("http");
        const data = review && typeof response.arrayBuffer === "function"
          ? await readRaw(await response.arrayBuffer()) : await response.json();
        ready(data,false);
      }
    } catch {
      el("v-state").textContent = localFile
        ? t("Unable to read this file. Choose subjects.json from the 2.13 study.",
            "Не удалось прочитать файл. Выбери subjects.json из исследования 2.13.")
        : t("The data did not load. Try again or open a local copy of subjects.json.",
            "Данные не загрузились. Повтори попытку или открой локальную копию subjects.json.");
    } finally {
      busy = false;
      el("v-fetch").disabled = el("v-open").disabled = false;
    }
  }
  el("v-fetch").hidden = !online;
  el("v-fetch").addEventListener("click", () => open(null));
  el("v-open").addEventListener("click", () => el("v-file").click());
  el("v-file").addEventListener("change", e => {
    const file = e.target.files[0];
    e.target.value = "";
    if (file) open(file);
  });
  el("v-reset").addEventListener("click", reset);
  for (const input of selectors) input.addEventListener("change", () => apply());
  query.addEventListener("input", () => apply());
  el("v-back").addEventListener("click", () => { if (position > 0) { position--; show(); } });
  el("v-forward").addEventListener("click", () => { if (position+1 < matches.length) { position++; show(); } });
  el("v-go").addEventListener("click", jump);
  go.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); jump(); } });
  spaces.addEventListener("change", show);
  el("v-record").addEventListener("keydown", event => {
    if (event.target !== el("v-record") || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    event.preventDefault();
    el(event.key === "ArrowLeft" ? "v-back" : "v-forward").click();
  });
  el("v-start").hidden = false;
})();
