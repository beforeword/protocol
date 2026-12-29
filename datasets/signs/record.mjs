export const PROTOCOL = "beforeword/1.0";
export class RecordError extends Error {
    code;
    offset;
    constructor(code, offset = null) {
        super(offset === null ? code : code + "@" + offset);
        this.name = "RecordError";
        this.code = code;
        this.offset = offset;
    }
}
const freeze = Object.freeze;
const header = freeze({
    protocol: PROTOCOL, status: "RECORD_ONLY", authority: "NONE",
    finalMeaningAllowed: false, encoding: "UTF-8"
});
const typed = Object.getPrototypeOf(Uint8Array.prototype);
const tag = Object.getOwnPropertyDescriptor(typed, Symbol.toStringTag).get;
const bufferOf = Object.getOwnPropertyDescriptor(typed, "buffer").get;
const byteLengthOf = Object.getOwnPropertyDescriptor(ArrayBuffer.prototype, "byteLength").get;
function bytes(input) {
    if (tag.call(input) !== "Uint8Array")
        throw new RecordError("INVALID_BYTES");
    try {
        byteLengthOf.call(bufferOf.call(input));
    }
    catch {
        throw new RecordError("SHARED_BYTES");
    }
    try {
        return new Uint8Array(input);
    }
    catch {
        throw new RecordError("INVALID_BYTES");
    }
}
function width(scalar) {
    return scalar < 0x80 ? 1 : scalar < 0x800 ? 2 : scalar < 0x10000 ? 3 : 4;
}
function label(scalar) {
    return "U+" + scalar.toString(16).toUpperCase().padStart(4, "0");
}
function scalarAt(text, i) {
    const v = text.codePointAt(i);
    if (v >= 0xd800 && v <= 0xdfff)
        throw new RecordError("INVALID_UTF16", i);
    return v;
}
function readUTF8(b, i) {
    const x = b[i];
    if (x < 0x80)
        return x;
    if (x < 0xc2 || x > 0xf4)
        throw new RecordError("INVALID_UTF8", i);
    const n = x < 0xe0 ? 2 : x < 0xf0 ? 3 : 4;
    if (b.length - i < n)
        throw new RecordError("INVALID_UTF8", i);
    let v = x & (0x7f >> n);
    for (let j = 1; j < n; j++) {
        const t = b[i + j];
        if ((t & 0xc0) !== 0x80)
            throw new RecordError("INVALID_UTF8", i);
        v = (v << 6) | (t & 63);
    }
    if (width(v) !== n || v > 0x10ffff || (v >= 0xd800 && v <= 0xdfff))
        throw new RecordError("INVALID_UTF8", i);
    return v;
}
function build(input, literal) {
    const cells = [], slots = [];
    const pieces = literal && typeof input !== "string" ? [] : null;
    let byte = 0, unit = 0;
    const length = input.length;
    while ((typeof input === "string" ? unit : byte) < length) {
        const v = typeof input === "string" ? scalarAt(input, unit) : readUTF8(input, byte);
        const byteEnd = byte + width(v), utf16End = unit + (v > 0xffff ? 2 : 1);
        const id = cells.length;
        if (literal) {
            const value = String.fromCodePoint(v);
            if (pieces)
                pieces.push(value);
            cells.push(freeze({
                id, value, codePoint: label(v), byteStart: byte, byteEnd,
                utf16Start: unit, utf16End
            }));
        }
        else {
            cells.push(freeze({ id, byteStart: byte, byteEnd, utf16Start: unit, utf16End }));
        }
        slots.push(freeze({ from: id, to: id + 1 }));
        byte = byteEnd;
        unit = utf16End;
    }
    freeze(cells);
    freeze(slots);
    if (!literal)
        return freeze({ ...header, cells, slots });
    const source = typeof input === "string" ? input : pieces.join("");
    return freeze({ ...header, source, cells: cells, slots });
}
export function beforeword(input) {
    return build(bytes(input), true);
}
export function fromString(input) {
    if (typeof input !== "string")
        throw new RecordError("INVALID_STRING");
    return build(input, true);
}
export function structureOnly(input) {
    return build(bytes(input), false);
}
export function compactStructure(input) {
    const b = bytes(input);
    const chunk = new Uint8Array(Math.min(4096, b.length));
    let at = 0, widths = "";
    for (let i = 0; i < b.length;) {
        const n = width(readUTF8(b, i));
        chunk[at++] = 48 + n;
        i += n;
        if (at === chunk.length) {
            widths += String.fromCharCode(...chunk);
            at = 0;
        }
    }
    if (at)
        widths += String.fromCharCode(...chunk.subarray(0, at));
    return freeze({ ...header, widths });
}
const validIndex = (v, max) => Number.isSafeInteger(v) && v >= 0 && v <= max && !Object.is(v, -0);
export function rangeOf(map, from, to) {
    const cells = map.cells, n = cells.length;
    if (!validIndex(from, n) || !validIndex(to, n) || to < from)
        throw new RecordError("INVALID_RANGE");
    return freeze({
        from, to,
        byteStart: from ? cells[from - 1].byteEnd : 0,
        byteEnd: to ? cells[to - 1].byteEnd : 0,
        utf16Start: from ? cells[from - 1].utf16End : 0,
        utf16End: to ? cells[to - 1].utf16End : 0
    });
}
export function boundaryAt(map, axis, offset) {
    const cells = map.cells;
    let lo = 0, hi = cells.length;
    if (axis !== "byte" && axis !== "utf16")
        throw new RecordError("INVALID_RANGE");
    const end = axis === "byte" ? "byteEnd" : "utf16End";
    if (!validIndex(offset, hi ? cells[hi - 1][end] : 0))
        throw new RecordError("INVALID_RANGE");
    if (offset === 0)
        return 0;
    while (lo < hi) {
        const m = lo + Math.floor((hi - lo) / 2);
        if (cells[m][end] < offset)
            lo = m + 1;
        else
            hi = m;
    }
    if (cells[lo][end] !== offset)
        throw new RecordError("NOT_BOUNDARY", offset);
    return lo + 1;
}
function shape(v, size) {
    if (typeof v !== "object" || v === null || Array.isArray(v))
        return false;
    const keys = Reflect.ownKeys(v);
    return keys.length === size && keys.every(k => {
        const d = Object.getOwnPropertyDescriptor(v, k);
        return typeof k === "string" && d?.enumerable === true && "value" in d;
    });
}
function own(o, ...keys) {
    return keys.every(k => Object.hasOwn(o, k));
}
function list(v) {
    return Array.isArray(v) && Reflect.ownKeys(v).length === v.length + 1;
}
function headerMatches(data) {
    return own(data, ...Object.keys(header)) &&
        Object.keys(header).every(k => data[k] === header[k]);
}
export function isCompactMap(data) {
    if (!shape(data, 6) || !headerMatches(data) || !own(data, "widths") ||
        typeof data.widths !== "string")
        return false;
    for (let i = 0; i < data.widths.length; i++) {
        const d = data.widths.charCodeAt(i);
        if (d < 49 || d > 52)
            return false;
    }
    return true;
}
export function expandStructure(map) {
    if (!isCompactMap(map))
        throw new RecordError("INVALID_MAP");
    const cells = [], slots = [];
    let byte = 0, unit = 0;
    for (let id = 0; id < map.widths.length; id++) {
        const n = map.widths.charCodeAt(id) - 48;
        const byteEnd = byte + n, utf16End = unit + (n === 4 ? 2 : 1);
        cells.push(freeze({ id, byteStart: byte, byteEnd, utf16Start: unit, utf16End }));
        slots.push(freeze({ from: id, to: id + 1 }));
        byte = byteEnd;
        unit = utf16End;
    }
    return freeze({ ...header, cells: freeze(cells), slots: freeze(slots) });
}
function checked(data, literal) {
    if (!shape(data, literal ? 8 : 7) || !headerMatches(data) || !own(data, "cells", "slots"))
        return false;
    const { cells, slots } = data;
    const source = literal && Object.hasOwn(data, "source") ? data.source : undefined;
    if (!list(cells) || !list(slots) || slots.length !== cells.length)
        return false;
    if (literal && typeof source !== "string")
        return false;
    let b = 0, u = 0;
    for (let i = 0; i < cells.length; i++) {
        const cd = Object.getOwnPropertyDescriptor(cells, i);
        const sd = Object.getOwnPropertyDescriptor(slots, i);
        if (!cd?.enumerable || !sd?.enumerable || !("value" in cd) || !("value" in sd))
            return false;
        const c = cd.value, s = sd.value;
        if (!shape(c, literal ? 7 : 5) || !own(c, "id", "byteStart", "byteEnd", "utf16Start", "utf16End") ||
            !shape(s, 2) || !own(s, "from", "to") || !Object.is(s.from, i) || s.to !== i + 1 ||
            !Object.is(c.id, i) || !Object.is(c.byteStart, b) || !Object.is(c.utf16Start, u))
            return false;
        if (literal) {
            if (typeof source !== "string" || u >= source.length || !own(c, "value", "codePoint"))
                return false;
            const v = source.codePointAt(u);
            if (v >= 0xd800 && v <= 0xdfff)
                return false;
            if (c.value !== String.fromCodePoint(v) || c.codePoint !== label(v))
                return false;
            b += width(v);
            u += v > 0xffff ? 2 : 1;
        }
        else {
            if (typeof c.byteEnd !== "number" || !Number.isSafeInteger(c.byteEnd))
                return false;
            const length = c.byteEnd - b;
            if (length < 1 || length > 4)
                return false;
            b = c.byteEnd;
            u += length === 4 ? 2 : 1;
        }
        if (c.byteEnd !== b || c.utf16End !== u)
            return false;
    }
    return !literal || (typeof source === "string" && source.length === u);
}
export function isRecordMap(data) {
    return checked(data, true);
}
export function isStructureMap(data) {
    return checked(data, false);
}
export function restore(map) {
    if (!isRecordMap(map))
        throw new RecordError("INVALID_MAP");
    const n = map.cells.length;
    const result = new Uint8Array(n ? map.cells[n - 1].byteEnd : 0);
    let at = 0;
    for (let i = 0; i < n; i++) {
        const v = map.cells[i].value.codePointAt(0);
        if (v < 0x80)
            result[at++] = v;
        else {
            if (v < 0x800)
                result[at++] = 0xc0 | (v >> 6);
            else {
                if (v < 0x10000)
                    result[at++] = 0xe0 | (v >> 12);
                else {
                    result[at++] = 0xf0 | (v >> 18);
                    result[at++] = 0x80 | ((v >> 12) & 63);
                }
                result[at++] = 0x80 | ((v >> 6) & 63);
            }
            result[at++] = 0x80 | (v & 63);
        }
    }
    return result;
}
