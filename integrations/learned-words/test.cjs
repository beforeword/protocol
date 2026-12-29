/**
 * Kirill Shebetov · beforeword.xyz
 * Node 22+ and jsdom 26. Run node test.cjs /path/to/site.
 * Only the trusted inline panel code is run. No external resources are loaded.
 */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {JSDOM, VirtualConsole} = require("jsdom");

const samples = {
  en: ["sound", "bytes", "accuracy", "understanding", "convention", "agreement", "beforeword"],
  ru: ["звук", "байты", "точность", "понимание", "условность", "согласие", "beforeword"]
};

// Parse the surrounding site with scripts and resource loading disabled. Use the
// original section bytes as HTML so an outside script cannot populate the widget.
function isolate(html) {
  const site = new JSDOM(html, {includeNodeLocations:true, virtualConsole:new VirtualConsole()});
  try {
    const matches = site.window.document.querySelectorAll("section#learned-words");
    assert.equal(matches.length, 1, "Expected one learned-words section");
    const jumps=site.window.document.querySelector(".lw-jump");
    if(jumps){
      assert.deepEqual([...jumps.children].map(a=>a.hash),["#learned-words","#bytes-and-accuracy"]);
      assert.equal(site.window.getComputedStyle(jumps).display,"flex");
      for(const a of jumps.children) assert.equal(site.window.getComputedStyle(a).minHeight,"44px");
    }
    const section = matches[0];
    assert.ok(section.querySelector("style"), "Missing inline panel styling");
    assert.ok(section.querySelector("script"), "Missing inline panel script");
    assert.equal(section.querySelectorAll("script[src], iframe, object, embed, link").length, 0);
    const loc = site.nodeLocation(section);
    assert.ok(loc && loc.endTag, "Missing section end tag");
    const second = site.window.document.querySelectorAll("section#bytes-and-accuracy");
    assert.equal(second.length, 1);
    assert.equal(section.nextElementSibling, second[0]);
    assert.equal(second[0].querySelectorAll("script, iframe, object, embed, link").length, 0);
    const end = site.nodeLocation(second[0]);
    assert.ok(end && end.endTag);
    return html.slice(loc.startOffset, end.endOffset);
  } finally {
    site.window.close();
  }
}

async function exercise(panel, lang, fallback) {
  assert.ok(Object.hasOwn(samples, lang));
  const errors = [];
  const virtualConsole = new VirtualConsole();
  virtualConsole.on("jsdomError", e => errors.push(e.message));
  const forbid = name => () => {
    errors.push("Unexpected call to " + name);
    throw Error("Offline test");
  };
  const dom = new JSDOM('<!doctype html><html lang="'+lang+'"><body>'+panel+'</body></html>', {
    runScripts:"dangerously", virtualConsole,
    url:"https://offline.invalid/"+(lang==="ru"?"ru/":"")+"protocol/",
    beforeParse(w) {
      for (const name of ["fetch","XMLHttpRequest","WebSocket","EventSource","open"]) {
        w[name] = function () { return forbid(name)(); };
      }
      w.navigator.sendBeacon = forbid("sendBeacon");
      if (fallback) Object.defineProperty(w.Intl, "Segmenter", {value:undefined});
    }
  });
  try {
    const w = dom.window, d = w.document;
    if (d.readyState === "loading") {
      await new Promise(resolve => d.addEventListener("DOMContentLoaded", resolve, {once:true}));
    }
    assert.deepEqual(errors, []);
    const get = id => {
      const nodes = d.querySelectorAll("#lw-"+id);
      assert.equal(nodes.length, 1, "Missing or duplicate #lw-"+id);
      return nodes[0];
    };
    const input = get("text"), copy = get("copy"), glyphs = get("glyphs");
    const repeat = get("repeat"), echo = get("echo"), clear = get("clear"), limit = get("limit");
    assert.equal(input.tagName, "TEXTAREA");
    assert.equal(input.dir, "auto");
    assert.equal(copy.dir, "auto");
    assert.equal(d.querySelector("section#learned-words").lang, lang);
    assert.ok(!get("board").hidden);
    assert.ok(input.labels.length > 0);
    const segmenter = new Intl.Segmenter(lang, {granularity:"grapheme"});
    for (const output of [copy,echo,glyphs]) {
      assert.ok(["pre-wrap","break-spaces","pre"].includes(w.getComputedStyle(output).whiteSpace),
                "Panel styling must preserve spaces");
    }
    const scripts = d.scripts.length;
    function noEcho() {
      assert.ok(echo.closest("[hidden]"), "Echo must be hidden until repeat");
      assert.equal(repeat.getAttribute("aria-expanded"), "false");
      assert.equal(echo.textContent, "", "Stale echo after edit");
      assert.equal(echo.childElementCount, 0);
    }
    function noOutput() {
      assert.ok(get("view").hidden);
      assert.equal(input.value, "");
      assert.equal(copy.textContent, "");
      assert.equal(glyphs.textContent, "");
      assert.equal(glyphs.childElementCount, 0);
      assert.ok(limit.hidden);
      assert.ok(repeat.disabled && clear.disabled);
      noEcho();
    }
    function safe() {
      assert.equal(w.lwInjected, undefined);
      assert.equal(d.scripts.length, scripts);
      assert.equal(d.querySelectorAll("[data-test-lw-injected], [onerror], [onload]").length, 0);
      assert.deepEqual(errors, []);
    }
    function checkText(text) {
      assert.ok(!copy.closest("[hidden]"));
      assert.ok(!glyphs.closest("[hidden]"));
      assert.equal(input.value, text);
      assert.equal(copy.textContent, text);
      const expected = [];
      for (const {segment} of segmenter.segment(text)) {
        expected.push(segment);
        if (expected.length > 96) break;
      }
      assert.equal(limit.hidden, expected.length <= 96, "Grapheme limit indication");
      const spans = Array.from(glyphs.querySelectorAll(":scope > span"), e => e.textContent);
      assert.deepEqual(spans, expected.slice(0,96), "Grapheme sequence or cut point changed");
      assert.ok(!repeat.disabled && !clear.disabled);
      noEcho();
      safe();
    }
    function edit(value) {
      input.value = value;
      input.dispatchEvent(new w.Event("input", {bubbles:true}));
    }
    function repeatExactly(text) {
      repeat.click();
      assert.ok(!echo.closest("[hidden]"));
      assert.equal(repeat.getAttribute("aria-expanded"), "true");
      assert.equal(d.activeElement, get("question"));
      const outputs = Array.from(echo.querySelectorAll(":scope > div"), e => e.textContent);
      assert.deepEqual(outputs, [text,text,text], "A repetition differs from the textarea value");
      assert.equal(input.value, text);
      assert.equal(copy.textContent, text);
      safe();
    }
    function reset() {
      clear.click();
      noOutput();
      assert.equal(d.activeElement, input);
    }
    noOutput();
    repeat.click();
    noOutput();
    if (fallback) {
      const text = " beforeword 👩🏾‍💻 e\u0301 עברית\n";
      edit(text);
      assert.equal(copy.textContent, text);
      assert.ok(!copy.closest("[hidden]"));
      assert.ok(glyphs.hidden && !get("unavailable").hidden && limit.hidden);
      assert.equal(glyphs.childElementCount, 0);
      repeatExactly(text);
      reset();
      assert.ok(get("unavailable").hidden);
      return;
    }
    assert.equal(d.querySelectorAll('#bytes-and-accuracy').length, 1);
    const data = [...d.querySelectorAll('#bytes-and-accuracy tbody tr')].map(row =>
      [...row.children].map(cell => cell.textContent));
    const words = lang === 'ru' ? ['байты','точность','beforeword'] : ['bytes','accuracy','beforeword'];
    assert.deepEqual(data, words.map(word => [word,String(Buffer.byteLength(word)),String([...word].length*4)]));
    const twins = [...d.querySelectorAll('.ba-twin strong')];
    assert.equal(twins.length, 2);
    assert.equal(twins[0].textContent, lang === 'ru' ? 'я согласен' : 'I agree');
    assert.equal(twins[0].textContent, twins[1].textContent);
    const buttons = [...d.querySelectorAll("button[data-lw-sample]")];
    const examples = buttons.map(b => b.dataset.lwSample);
    for (const sample of samples[lang]) assert.ok(examples.includes(sample), "Missing sample "+sample);
    assert.equal(new Set(examples).size, examples.length);
    for (const button of buttons) {
      const sample = button.dataset.lwSample;
      assert.ok(sample.length > 0);
      assert.equal(button.textContent, sample);
      button.click();
      checkText(sample);
      repeatExactly(sample);
    }
    reset();

    const edge = "a".repeat(95)+"👩🏽‍💻";
    const cases = [
      "beforeword", "Beforeword", "HALT", "RESUME", " \t  \n ",
      " \tНачало\n\nконец  ", "\ufeffé e\u0301 й и\u0306 \u00a0\u200b",
      "👨‍👩‍👧‍👦 🏳️‍🌈 1️⃣ 🇹🇭 🧑🏾‍🚀",
      "עברית \u2066beforeword\u2069 ١٢٣ · Русский \u2067العربية\u2069",
      "English \u202eabc\u202c سلام\n\tภาษาไทย",
      '<img data-test-lw-injected src=x onerror="window.lwInjected=1">&amp;',
      '</textarea><svg data-test-lw-injected onload="window.lwInjected=1"></svg>',
      '</script><script>window.lwInjected=1</script><b data-test-lw-injected>звук</b>',
      edge, edge+"e\u0301", "👩🏽‍💻".repeat(96), "e\u0301".repeat(97),
      " \t"+"[beforeword] e\u0301 👩‍💻 שלום\n".repeat(512)+"  "
    ];
    for (const text of cases) {
      edit(text);
      checkText(text);
      repeatExactly(text);
    }
    // Textarea.value canonicalizes CR and CRLF to LF in the DOM.
    edit("a\r\nb\rc");
    checkText("a\nb\nc");
    repeatExactly("a\nb\nc");
    edit("");
    noOutput();
    edit("beforeword");
    checkText("beforeword");
    repeatExactly("beforeword");
    reset();
    await new Promise(resolve => w.setTimeout(resolve, 0));
    safe();
    return {lang, samples:buttons.length, typed:cases.length+2};
  } finally {
    dom.window.close();
  }
}

async function checkPage(html, lang) {
  const panel = isolate(html);
  const normal = await exercise(panel, lang, false);
  await exercise(panel, lang, true);
  return {...normal, withoutSegmenter:true};
}

module.exports = {checkPage};
if (require.main === module) {
  (async () => {
    if (process.argv.length !== 3) throw Error("Usage: node test.cjs /path/to/site");
    for (const [lang, file] of [["en","protocol/index.html"],["ru","ru/protocol/index.html"]]) {
      const content = fs.readFileSync(path.resolve(process.argv[2],file));
      const html = new TextDecoder("utf-8", {fatal:true}).decode(content);
      console.log(await checkPage(html, lang));
    }
  })().catch(e => { console.error(e); process.exitCode = 1; });
}
