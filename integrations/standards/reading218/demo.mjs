import {matches} from './browser.mjs';

const get = id => document.getElementById(id);
const local = get('local'), incoming = get('incoming'), compare = get('compare');
const language = get('language'), result = get('result');

function selectLocale(code) {
  document.documentElement.lang = code;
  language.textContent = code==='ru' ? 'English' : 'Русский';
}
selectLocale(navigator.language.startsWith('ru') ? 'ru' : 'en');
language.disabled = false;
language.onclick = () => selectLocale(document.documentElement.lang==='ru' ? 'en' : 'ru');

async function read(file) {
  if (!file || file.size > 512 * 1024) throw new TypeError('Invalid file');
  // Keep any leading BOM as an actual code point, including in incoming data.
  return new TextDecoder('utf-8', {fatal:true,ignoreBOM:true}).decode(await file.arrayBuffer());
}
if (globalThis.crypto?.subtle && typeof structuredClone==='function' && String.prototype.isWellFormed) {
  get('support').hidden=true;
  local.disabled=incoming.disabled=false;
  local.onchange=incoming.onchange=()=>{
    result.textContent='—';
    compare.disabled=!local.files.length;
  };
  compare.onclick=async()=>{
    const record=local.files[0],wire=incoming.files[0];
    local.disabled=incoming.disabled=compare.disabled=true;
    let same=false;
    try {
      const data=JSON.parse(await read(record));
      if (wire) same=await matches(data, await read(wire));
      else if (data && Object.keys(data).length===2) same=await matches(data.local,data.wire);
    } catch { same=false; }
    finally {
      local.value=incoming.value='';
      result.textContent=String(same);
      local.disabled=incoming.disabled=false;
    }
  };
}

