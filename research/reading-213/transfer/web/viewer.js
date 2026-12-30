/* Kirill Shebetov · beforeword.xyz · two recorded orders of each question */
(() => {
  "use strict";
  const by = id => document.getElementById(id);
  const ru = document.documentElement.lang === "ru";
  const t = (en, russian) => ru ? russian : en;
  const number = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ru ? " " : ",");
  const exercise = [by("first"), by("second")];
  const wording = exercise.map(node => node.textContent);
  let order = 0;
  by("swap").hidden = false;
  by("swap").addEventListener("click", () => {
    order = 1 - order;
    exercise.forEach((node, i) => {
      node.textContent = wording[(order+i)%2];
      node.parentElement.classList.toggle("key", i === order);
    });
    by("letter").textContent = order === 0 ? "A" : "B";
    by("shift").textContent = t(" · Same words", " · Те же слова");
  });

  const main = document.querySelector("main");
  const network = ["https:", "http:"].includes(location.protocol);
  let data, items, index, filtered, pos = 0, loading = false;
  const model = by("model"), cohort = by("cohort"), language = by("language");
  const effect = by("effect"), family = by("family"), search = by("query");
  const controls = [model, cohort, language, effect, family];
  const method = by("method"), filename = main.dataset.file;
  const active = () => method ? Number(method.value) : 2;
  if (method) controls.push(method);

  function node(tag, text) {
    const el = document.createElement(tag);
    el.textContent = text;
    return el;
  }

  function panel(row, title) {
    const i = Number(model.value);
    const [plain, original, third, fourth, checked] = row.answers[i];
    const side = document.createElement("div");
    side.className = "side";
    side.append(node("h4", title + " · " + row.id));
    const prompt = node("pre", row.text);
    prompt.dir = "auto";
    prompt.lang = row.lang;
    side.append(prompt);
    const results = document.createElement("dl");
    function field(label, value, mark) {
      const block = document.createElement("div");
      const dd = document.createElement("dd");
      block.append(node("dt", label), dd);
      dd.append(node("code", value === null ? "—" : value));
      if (mark) {
        const match = value === row.expected;
        dd.classList.toggle("miss", !match);
        dd.append(" · " + (value === null ? t("Missing","Пропуск") :
          match ? t("Correct","Верно") : t("Incorrect","Ошибка")));
      }
      results.append(block);
    }
    field(t("Answer key","По ключу"), row.expected, false);
    field(t("Baseline","База"), plain, true);
    field(t("Original 2.13","Исходная 2.13"), original, true);
    if (method) field(t("Short instruction","Короткая инструкция"), third, true);
    field(t("Core · two orders","Core · два порядка"), method ? fourth : third, true);
    if (method) field(t("Checked","С перепроверкой"), checked, true);
    field(t("Baseline code","Код базового ответа"), row.scores[i], false);
    side.append(results);
    return side;
  }

  function show() {
    const row = filtered[pos];
    by("browse").hidden = !row;
    if (!row) {
      by("count").textContent = t("No matches. Try a different filter.", "Совпадений нет. Измени фильтр.");
      by("pair").replaceChildren();
      return;
    }
    const other = index.get(row.mirror);
    by("count").textContent = number(pos+1) + " / " + number(filtered.length) + " · " + row.id;
    by("limit").textContent = " / " + number(filtered.length);
    by("position").max = String(filtered.length);
    by("position").value = String(pos+1);
    by("prev").disabled = pos === 0;
    by("next").disabled = pos === filtered.length-1;
    by("record-id").textContent = [row.id, row.lang.toUpperCase(), row.family].join(" · ");
    const i = Number(model.value);
    const left = row.answers[i][0], right = other.answers[i][0];
    const difference = left === null || right === null
      ? t("One or both baseline replies are missing.", "Пропущен хотя бы один базовый ответ.")
      : left === right
      ? t("Same letter, different answers.", "Одна буква, разные ответы.")
      : t("Different letters, same answer.", "Разные буквы, один ответ.");
    by("record-meta").textContent = data.models[i] + " · " + difference;
    const result = row.answers[i][active()];
    const changed = left !== result;
    const status = left === null
      ? t("The missing first reply counts as an error.","Пропуск первого ответа засчитан как ошибка.")
      : changed
      ? result === row.expected
        ? t("Gain. The selected method corrected the baseline choice.", "Исправление. Выбранный способ исправил ошибку базы.")
        : t("Loss. The selected method changed a correct choice to an incorrect one.", "Потеря. Верный ответ базы сменился ошибочным.")
      : t("The choice stayed the same.", "Выбор остался прежним.");
    by("change").textContent = status;
    by("pair").replaceChildren(panel(row, t("Selected task","Выбранное задание")),
                              panel(other, t("Options swapped","Варианты переставлены")));
  }

  function apply(preserve) {
    const previous = preserve && filtered ? filtered[pos] : null;
    const fragment = search.value.trim().toLowerCase();
    const exact = fragment && items.some(row => row.id.toLowerCase() === fragment);
    const i = Number(model.value);
    const lang = language.value, selected = family.value, scope = effect.value;
    filtered = items.filter(row => {
      if (lang && row.lang !== lang) return false;
      if (selected && row.family !== selected) return false;
      if (exact && row.id.toLowerCase() !== fragment) return false;
      if (!exact && fragment && !row.id.toLowerCase().includes(fragment) &&
          !row.text.toLowerCase().includes(fragment)) return false;
      const [p] = row.answers[i], c = row.answers[i][active()];
      const base = p === row.expected, combined = c === row.expected;
      switch (scope) {
        case "gain": return combined && !base;
        case "loss": return !combined && base;
        case "both": return combined && base;
        case "neither": return !combined && !base;
        case "conflict": return p !== null && p === index.get(row.mirror).answers[i][0];
        case "missing": return row.answers[i].includes(null);
        default: return true;
      }
    });
    pos = previous ? Math.max(0, filtered.indexOf(previous)) : 0;
    show();
  }

  function chooseSet() {
    items = data[cohort.value];
    index = new Map(items.map(row => [row.id,row]));
    family.replaceChildren(new Option(t("All","Все"),""));
    for (const key of [...new Set(items.map(row => row.family))].sort())
      family.append(new Option(key,key));
    search.value = "";
    apply(false);
  }
  function reset() {
    for (const el of controls) el.selectedIndex = 0;
    chooseSet();
  }
  for (const el of controls)
    el.addEventListener("change", () => { if (el === cohort) chooseSet(); else apply(true); });
  search.addEventListener("input", () => apply(false));
  by("reset").addEventListener("click", reset);
  by("prev").addEventListener("click", () => { if (pos > 0) { pos--; show(); } });
  by("next").addEventListener("click", () => { if (pos+1 < filtered.length) { pos++; show(); } });
  by("jump").addEventListener("submit", event => {
    event.preventDefault();
    const requested = Number(by("position").value);
    if (Number.isInteger(requested) && requested >= 1 && requested <= filtered.length)
      pos = requested - 1;
    show();
  });

  function readLocal(file) {
    if (file.size !== Number(main.dataset.size)) throw Error("file size");
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = reader.onabort = reject;
      reader.readAsArrayBuffer(file);
    });
  }
  async function remote() {
    if (!network) throw Error("offline");
    const addr = new URL(filename,location.href);
    if (["beforeword.xyz","www.beforeword.xyz"].includes(location.hostname))
      addr.pathname = new URL(by("download").href).pathname;
    const reply = await fetch(addr.href, {
      mode:"same-origin", credentials:"omit", referrerPolicy:"no-referrer",
      redirect:"error", cache:"no-store"
    });
    if (!reply.ok) throw Error("network");
    return reply.arrayBuffer();
  }

  async function load(file) {
    if (loading) return;
    loading = true;
    by("pick").disabled = by("load").disabled = true;
    by("panel").hidden = true;
    by("pair").replaceChildren();
    const note = by("load-note");
    note.setAttribute("role","status");
    note.textContent = t("Checking the file…","Проверка файла…");
    try {
      if (!window.crypto?.subtle) throw Error("crypto");
      const bytes = await (file ? readLocal(file) : remote());
      if (bytes.byteLength !== Number(main.dataset.size)) throw Error("size");
      const hash = await window.crypto.subtle.digest("SHA-256", bytes);
      const hex = Array.from(new Uint8Array(hash), x => x.toString(16).padStart(2,"0")).join("");
      if (hex !== main.dataset.digest) throw Error("mismatch");
      const decoded = new TextDecoder("utf-8",{fatal:true}).decode(bytes);
      if (method) {
        data = Object.create(null);
        data.models = [...model.options].map(x => x.textContent);
        for (const entry of cohort.options) data[entry.value] = [];
        for (const line of decoded.trimEnd().split("\n")) {
          const row = JSON.parse(line);
          data[row.cohort].push(row);
        }
      } else data = JSON.parse(decoded);
      reset();
      by("panel").hidden = false;
      note.textContent = t("File verified against the report. All sets are available offline in this tab.",
                           "Файл совпал с данными отчёта. Все наборы доступны в этой вкладке без сети.");
    } catch (err) {
      data = items = index = filtered = undefined;
      note.setAttribute("role","alert");
      note.textContent = err?.message === "crypto"
        ? t("This browser cannot verify the file. Open the secure site or download the data below.",
            "Браузер не может сверить файл. Открой сайт по HTTPS или скачай данные ниже.")
        : file
        ? t("This file could not be verified. Select reading.json from this study.",
            "Не удалось проверить файл. Выбери reading.json из этого исследования.")
        : t("Could not load and verify the data. Try again or select the local reading.json file.",
            "Не удалось загрузить и проверить данные. Повтори попытку или выбери локальный файл reading.json.");
    } finally {
      if (filename) note.textContent = note.textContent.replace("reading.json",filename);
      by("load").disabled = by("pick").disabled = false;
      loading = false;
    }
  }
  by("pick").addEventListener("click", () => by("local").click());
  by("local").addEventListener("change", () => {
    const file = by("local").files[0];
    by("local").value = "";
    if (file) load(file);
  });
  by("load").addEventListener("click", () => load(null));
  by("load").hidden = !network;
  by("loaders").hidden = false;
})();
