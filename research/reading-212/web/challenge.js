/* Kirill Shebetov · beforeword.xyz */
(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const source = byId("source"), words = byId("words");
  const detail = byId("detail"), picked = byId("picked");
  const mark = /[\p{L}\p{M}\p{N}\p{Pc}]/u;
  const gap = /^\s+$/u;
  const graphemes = typeof Intl !== "undefined" && typeof Intl.Segmenter === "function"
    ? new Intl.Segmenter(undefined, {granularity: "grapheme"}) : null;
  function* split(text) {
    // Join adjacent letter, number and combining-mark clusters, retaining all
    // intervening whitespace and signs. No language or dictionary lookup.
    const input = graphemes ? graphemes.segment(text) : text;
    let pending = "", previous = "";
    for (const item of input) {
      const part = graphemes ? item.segment : item;
      const kind = gap.test(part) ? "blank" : mark.test(part) ? "word" : "sign";
      if (pending && (kind !== previous || previous === "sign")) {
        yield [previous, pending];
        pending = "";
      }
      pending += part;
      previous = kind;
    }
    if (pending) yield [previous, pending];
  }
  let current = null, generation = 0;
  function pick(target, focus) {
    if (!target || target.parentElement !== words || target.tagName !== "BUTTON") return;
    const previous = current || words.firstElementChild;
    previous.tabIndex = -1;
    previous.setAttribute("aria-pressed", "false");
    current = target;
    current.tabIndex = 0;
    current.setAttribute("aria-pressed", "true");
    picked.textContent = current.textContent;
    detail.hidden = false;
    if (focus) current.focus();
  }
  function render() {
    const run = ++generation;
    current = null;
    words.replaceChildren();
    picked.textContent = "";
    detail.hidden = true;
    const text = source.value;
    const iterator = split(text);
    words.setAttribute("aria-busy", "true");
    function append() {
      if (run !== generation) return;
      const chunk = document.createDocumentFragment();
      let first = !words.firstElementChild, end = false;
      for (let i = 0; i < 450; i++) {
        const next = iterator.next();
        if (next.done) { end = true; break; }
        const [kind, value] = next.value;
        if (kind === "blank") {
          chunk.append(document.createTextNode(value));
          continue;
        }
        const token = document.createElement("button");
        token.type = "button";
        token.textContent = value;
        token.setAttribute("aria-pressed", "false");
        token.tabIndex = first ? 0 : -1;
        first = false;
        chunk.append(token);
      }
      words.append(chunk);
      byId("empty").hidden = Boolean(words.firstElementChild) || !end;
      if (!end) setTimeout(append, 0);
      else words.setAttribute("aria-busy", "false");
    }
    append();
  }
  words.addEventListener("click", event => pick(event.target, true));
  words.addEventListener("keydown", event => {
    if (event.altKey || event.metaKey || event.ctrlKey || event.shiftKey) return;
    const here = event.target;
    if (here.tagName !== "BUTTON") return;
    let next;
    switch (event.key) {
      case "ArrowRight": next = here.nextElementSibling; break;
      case "ArrowLeft": next = here.previousElementSibling; break;
      case "Home": next = words.firstElementChild; break;
      case "End": next = words.lastElementChild; break;
      default: return;
    }
    event.preventDefault();
    pick(next || here, true);
  });
  source.addEventListener("input", render);
  function load(text) {
    source.value = text;
    render();
    source.focus();
  }
  byId("clear").addEventListener("click", () => load(""));
  byId("reset").addEventListener("click", () => load(source.defaultValue));
  render();
  byId("pad").hidden = false;
  byId("interactive").hidden = false;
})();
