// Kirill Shebetov · beforeword.xyz · literal UTF-8 comparison and reversible hex.
const utf8=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true});
const freeze=Object.freeze;

function bytes(text) {
  if(typeof text!=="string" || !text.isWellFormed()) throw TypeError("Expected a Unicode scalar string");
  return Buffer.from(text,"utf8");
}

export function toHex(text) {
  return bytes(text).toString("hex");
}

export function fromHex(hex) {
  if(typeof hex!=="string" || hex.length%2 || /[^0-9a-fA-F]/u.test(hex))
    throw TypeError("Expected complete hexadecimal byte pairs");
  return utf8.decode(Buffer.from(hex,"hex"));
}

function scalar(code) {
  return code===undefined?null:"U+"+code.toString(16).toUpperCase().padStart(4,"0");
}

/** Zero-based offsets. A null side means end of that string. */
export function compareForms(left,right) {
  const a=bytes(left),b=bytes(right);
  let i=0;
  while(i<a.length && i<b.length && a[i]===b[i]) i++;
  const lengths={leftBytes:a.length,rightBytes:b.length};
  if(i===a.length && i===b.length)
    return freeze({equal:true,...lengths,byte:null,scalar:null});

  // Two different scalars may share one or more leading UTF-8 bytes.
  let index=0,offset=0;
  while(offset<left.length && offset<right.length) {
    const code=left.codePointAt(offset);
    if(code!==right.codePointAt(offset)) break;
    offset+=code>0xffff?2:1;
    index++;
  }
  return freeze({
    equal:false,...lengths,
    byte:freeze({index:i,left:a[i]??null,right:b[i]??null}),
    scalar:freeze({index,left:scalar(left.codePointAt(offset)),right:scalar(right.codePointAt(offset))})
  });
}
