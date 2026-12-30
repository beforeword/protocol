/* Beforeword 2.12 · Kirill Shebetov · beforeword.xyz
 * The archive viewer never reads the writing exercise or sends filter values.
 */
(() => {
  "use strict";
  const el = id => document.getElementById(id);
  const ru = document.documentElement.lang === "ru";
  const t = (en, russian) => ru ? russian : en;
  const number = value => String(value).replace(/\B(?=(\d{3})+(?!\d))/g, ru ? " " : ",");
  const selectors = ["v-model", "v-mode", "v-kind", "v-lang", "v-filter"].map(el);
  const [model, mode, kind, lang, filter] = selectors;
  const go = el("v-step"), query = el("v-search"), spaces = el("v-spaces");
  const online = ["http:", "https:"].includes(location.protocol);
  const sizes = new Map([["read",2000],["self",500],["ops",1000],["copy",3000],["gate",1500]]);
  let dataset, matches = [], position = 0, busy = false;
  const selected = field => field.options[field.selectedIndex].textContent;
  const answer = row => row.answers[Number(model.value)][Number(mode.value)];
  const simple = value => typeof value === "string" && value.length > 0;

  function valid(data) {
    if (!data || !Array.isArray(data.models) || data.models.length !== 4 ||
        !data.models.every(simple) || new Set(data.models).size !== 4 ||
        !Array.isArray(data.rows) || data.rows.length !== 8000) return false;
    const ids = new Set(), remaining = new Map(sizes);
    for (const row of data.rows) {
      if (!row || !simple(row.id) || ids.has(row.id) || !remaining.has(row.kind) ||
          !["en","ru"].includes(row.lang) || typeof row.text !== "string" ||
          typeof row.expected !== "string" || !Array.isArray(row.answers) ||
          row.answers.length !== 4 || !row.answers.every(perModel =>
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
    el("v-empty").hidden = Boolean(row);
    el("v-record").hidden = !row;
    el("v-travel").hidden = !row;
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
  }

  function apply(keep = true) {
    const previous = keep && matches[position];
    const fragment = query.value.trim().toLowerCase();
    matches = dataset.rows.filter(row => {
      if (lang.value !== "any" && row.lang !== lang.value) return false;
      if (kind.value !== "any" && row.kind !== kind.value) return false;
      if (fragment && !row.id.toLowerCase().includes(fragment)) return false;
      const v = answer(row);
      switch (filter.value) {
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
    model.replaceChildren();
    data.models.forEach((name,id) => model.add(new Option(name, String(id))));
    el("v-loaded").hidden = false;
    el("v-state").textContent = local
      ? t("Reading a local file. The report tables above always show the published study.",
          "Открыт локальный файл. В таблицах выше остаются результаты опубликованного исследования.")
      : t("All 8,000 tasks are in this tab. Filters now work offline.",
          "Все 8 000 заданий открыты в этой вкладке. Фильтры работают без сети.");
    reset();
  }
  async function open(localFile) {
    if (busy) return;
    busy = true;
    el("v-fetch").disabled = el("v-open").disabled = true;
    el("v-state").textContent = t("Reading the file…","Чтение файла…");
    el("v-loaded").hidden = true;
    try {
      if (localFile) {
        const text = await new Promise((resolve,reject)=>{
          const reader = new FileReader();
          reader.onload = () => resolve(reader.result);
          reader.onerror = reader.onabort = reject;
          reader.readAsText(localFile, "UTF-8");
        });
        ready(JSON.parse(text),true);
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
        ready(await response.json(),false);
      }
    } catch {
      el("v-state").textContent = localFile
        ? t("Unable to read this file. Choose subjects.json from the 2.12 study.",
            "Не удалось прочитать файл. Выбери subjects.json из исследования 2.12.")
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
  el("v-start").hidden = false;
})();
