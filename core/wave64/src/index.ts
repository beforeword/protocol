// beforeword · Kirill Shebetov · beforeword.xyz · MIT
// Protocol 1.0. All positions are zero based. All intervals are half-open.

export const PROTOCOL = "beforeword/1.0" as const;

export interface Header {
  readonly protocol: typeof PROTOCOL;
  readonly status: "RECORD_ONLY";
  readonly authority: "NONE";
  readonly finalMeaningAllowed: false;
  readonly encoding: "UTF-8";
}

export interface Coordinates {
  readonly id: number;
  readonly byteStart: number;
  readonly byteEnd: number;
  readonly utf16Start: number;
  readonly utf16End: number;
}

export interface Cell extends Coordinates {
  readonly value: string;
  readonly codePoint: string;
}

export interface Slot {
  readonly from: number;
  readonly to: number;
}

export interface Geometry extends Header {
  readonly cells: readonly Coordinates[];
  readonly slots: readonly Slot[];
}

export interface StructureMap extends Geometry {
  readonly source?: never;
}

/** Each ASCII digit is one UTF-8 width. No input characters are retained. */
export interface CompactMap extends Header {
  readonly widths: string;
}

export interface RecordMap extends Geometry {
  readonly source: string;
  readonly cells: readonly Cell[];
}

export interface Span extends Slot {
  readonly byteStart: number;
  readonly byteEnd: number;
  readonly utf16Start: number;
  readonly utf16End: number;
}

export type ErrorCode =
  "INVALID_UTF8" | "INVALID_UTF16" | "INVALID_BYTES" | "SHARED_BYTES" |
  "INVALID_STRING" | "INVALID_MAP" | "INVALID_RANGE" | "NOT_BOUNDARY";

export class RecordError extends Error {
  readonly code: ErrorCode;
  readonly offset: number | null;
  constructor(code: ErrorCode, offset: number | null = null) {
    super(offset === null ? code : code + "@" + offset);
    this.name = "RecordError";
    this.code = code;
    this.offset = offset;
  }
}

const freeze = Object.freeze;
const header: Header = freeze({
  protocol: PROTOCOL, status: "RECORD_ONLY", authority: "NONE",
  finalMeaningAllowed: false, encoding: "UTF-8"
});

// Intrinsic accessors avoid spoofed tags, custom iterators and view boundaries.
// Reject shared storage because a second thread could mutate it during a read.
const typed = Object.getPrototypeOf(Uint8Array.prototype);
const tag = Object.getOwnPropertyDescriptor(typed, Symbol.toStringTag)!.get!;
const bufferOf = Object.getOwnPropertyDescriptor(typed, "buffer")!.get!;
const byteLengthOf = Object.getOwnPropertyDescriptor(ArrayBuffer.prototype, "byteLength")!.get!;

function bytes(input: Uint8Array): Uint8Array {
  if (tag.call(input) !== "Uint8Array") throw new RecordError("INVALID_BYTES");
  try { byteLengthOf.call(bufferOf.call(input)); }
  catch { throw new RecordError("SHARED_BYTES"); }
  try {
    // The typed-array constructor copies the view, ignoring prefix/suffix bytes.
    return new Uint8Array(input);
  } catch { throw new RecordError("INVALID_BYTES"); }
}

function width(scalar: number): number {
  return scalar < 0x80 ? 1 : scalar < 0x800 ? 2 : scalar < 0x10000 ? 3 : 4;
}

function label(scalar: number): string {
  return "U+" + scalar.toString(16).toUpperCase().padStart(4, "0");
}

function scalarAt(text: string, i: number): number {
  const v = text.codePointAt(i)!;
  if (v >= 0xd800 && v <= 0xdfff) throw new RecordError("INVALID_UTF16", i);
  return v;
}

// UTF-8, RFC 3629 §4. Error positions always refer to the start of the unit.
// Neither a leading U+FEFF nor an actual U+FFFD is treated specially.
function readUTF8(b: Uint8Array, i: number): number {
  const x = b[i];
  if (x < 0x80) return x;
  if (x < 0xc2 || x > 0xf4) throw new RecordError("INVALID_UTF8", i);
  const n = x < 0xe0 ? 2 : x < 0xf0 ? 3 : 4;
  if (b.length - i < n) throw new RecordError("INVALID_UTF8", i);
  let v = x & (0x7f >> n);
  for (let j = 1; j < n; j++) {
    const t = b[i+j];
    if ((t & 0xc0) !== 0x80) throw new RecordError("INVALID_UTF8", i);
    v = (v << 6) | (t & 63);
  }
  if (width(v) !== n || v > 0x10ffff || (v >= 0xd800 && v <= 0xdfff))
    throw new RecordError("INVALID_UTF8", i);
  return v;
}

function build(input: string | Uint8Array, literal: true): RecordMap;
function build(input: string | Uint8Array, literal: false): StructureMap;
function build(input: string | Uint8Array, literal: boolean): StructureMap | RecordMap {
  const cells: Coordinates[] = [], slots: Slot[] = [];
  // Structure-only processing never constructs a string or a code point label.
  const pieces = literal && typeof input !== "string" ? [] as string[] : null;
  let byte = 0, unit = 0;
  const length = input.length;
  while ((typeof input === "string" ? unit : byte) < length) {
    const v = typeof input === "string" ? scalarAt(input, unit) : readUTF8(input, byte);
    const byteEnd = byte + width(v), utf16End = unit + (v > 0xffff ? 2 : 1);
    const id = cells.length;
    if (literal) {
      const value = String.fromCodePoint(v);
      if (pieces) pieces.push(value);
      cells.push(freeze({
        id, value, codePoint: label(v), byteStart: byte, byteEnd,
        utf16Start: unit, utf16End
      }));
    } else {
      cells.push(freeze({id, byteStart: byte, byteEnd, utf16Start: unit, utf16End}));
    }
    slots.push(freeze({from: id, to: id + 1}));
    byte = byteEnd;
    unit = utf16End;
  }
  freeze(cells);
  freeze(slots);
  if (!literal) return freeze({...header, cells, slots});
  const source = typeof input === "string" ? input : pieces!.join("");
  return freeze({...header, source, cells: cells as Cell[], slots});
}

/** Strict UTF-8 input, including empty and nonzero-offset views. */
export function beforeword(input: Uint8Array): RecordMap {
  return build(bytes(input), true);
}

/** A string adapter. Rejects unpaired UTF-16 surrogates instead of repairing them. */
export function fromString(input: string): RecordMap {
  if (typeof input !== "string") throw new RecordError("INVALID_STRING");
  return build(input, true);
}

/** Same coordinates; no source, scalar values, code point labels or hashes. */
export function structureOnly(input: Uint8Array): StructureMap {
  return build(bytes(input), false);
}

/** Compact geometry. The scratch buffer is bounded independently of the input. */
export function compactStructure(input: Uint8Array): CompactMap {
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
  if (at) widths += String.fromCharCode(...chunk.subarray(0, at));
  return freeze({...header, widths});
}

const validIndex = (v: number, max: number): boolean =>
  Number.isSafeInteger(v) && v >= 0 && v <= max && !Object.is(v, -0);

/** Exact scalar interval. Pass a map from the core or a verified JSON copy. */
export function rangeOf(map: Geometry, from: number, to: number): Span {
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

/** Inverse mapping; never rounds an offset inside a scalar. */
export function boundaryAt(map: Geometry, axis: "byte" | "utf16", offset: number): number {
  const cells = map.cells;
  let lo = 0, hi = cells.length;
  if (axis !== "byte" && axis !== "utf16") throw new RecordError("INVALID_RANGE");
  const end = axis === "byte" ? "byteEnd" : "utf16End";
  if (!validIndex(offset, hi ? cells[hi - 1][end] : 0)) throw new RecordError("INVALID_RANGE");
  if (offset === 0) return 0;
  while (lo < hi) {
    const m = lo + Math.floor((hi - lo) / 2);
    if (cells[m][end] < offset) lo = m + 1;
    else hi = m;
  }
  if (cells[lo][end] !== offset) throw new RecordError("NOT_BOUNDARY", offset);
  return lo + 1;
}

// Validate decoded JSON, not arbitrary executable objects. Fixed fields, no extensions.
function shape(v: unknown, size: number): v is Record<string,unknown> {
  if (typeof v !== "object" || v === null || Array.isArray(v)) return false;
  const keys = Reflect.ownKeys(v);
  return keys.length === size && keys.every(k => {
    const d = Object.getOwnPropertyDescriptor(v, k);
    return typeof k === "string" && d?.enumerable === true && "value" in d;
  });
}

function own(o: object, ...keys: string[]): boolean {
  return keys.every(k => Object.hasOwn(o, k));
}

function list(v: unknown): v is unknown[] {
  return Array.isArray(v) && Reflect.ownKeys(v).length === v.length + 1;
}

function headerMatches(data: Record<string, unknown>): boolean {
  return own(data, ...Object.keys(header)) &&
    (Object.keys(header) as (keyof Header)[]).every(k => data[k] === header[k]);
}

export function isCompactMap(data: unknown): data is CompactMap {
  if (!shape(data, 6) || !headerMatches(data) || !own(data, "widths") ||
      typeof data.widths !== "string") return false;
  for (let i = 0; i < data.widths.length; i++) {
    const d = data.widths.charCodeAt(i);
    if (d < 49 || d > 52) return false;
  }
  return true;
}

/** Rebuild exactly the structureOnly result. Values cannot be recovered. */
export function expandStructure(map: CompactMap): StructureMap {
  if (!isCompactMap(map)) throw new RecordError("INVALID_MAP");
  const cells: Coordinates[] = [], slots: Slot[] = [];
  let byte = 0, unit = 0;
  for (let id = 0; id < map.widths.length; id++) {
    const n = map.widths.charCodeAt(id) - 48;
    const byteEnd = byte + n, utf16End = unit + (n === 4 ? 2 : 1);
    cells.push(freeze({id, byteStart: byte, byteEnd, utf16Start: unit, utf16End}));
    slots.push(freeze({from: id, to: id + 1}));
    byte = byteEnd;
    unit = utf16End;
  }
  return freeze({...header, cells: freeze(cells), slots: freeze(slots)});
}

function checked(data: unknown, literal: boolean): boolean {
  if (!shape(data, literal ? 8 : 7) || !headerMatches(data) || !own(data, "cells", "slots")) return false;
  const {cells, slots} = data;
  const source = literal && Object.hasOwn(data,"source") ? data.source : undefined;
  if (!list(cells) || !list(slots) || slots.length !== cells.length) return false;
  if (literal && typeof source !== "string") return false;
  let b = 0, u = 0;
  for (let i = 0; i < cells.length; i++) {
    const cd = Object.getOwnPropertyDescriptor(cells, i);
    const sd = Object.getOwnPropertyDescriptor(slots, i);
    if (!cd?.enumerable || !sd?.enumerable || !("value" in cd) || !("value" in sd)) return false;
    const c: unknown = cd.value, s: unknown = sd.value;
    if (!shape(c, literal ? 7 : 5) || !own(c,"id","byteStart","byteEnd","utf16Start","utf16End") ||
        !shape(s,2) || !own(s,"from","to") || !Object.is(s.from, i) || s.to !== i+1 ||
        !Object.is(c.id,i) || !Object.is(c.byteStart,b) || !Object.is(c.utf16Start,u)) return false;
    if (literal) {
      if (typeof source !== "string" || u >= source.length || !own(c,"value","codePoint")) return false;
      const v = source.codePointAt(u)!;
      if (v >= 0xd800 && v <= 0xdfff) return false;
      if (c.value !== String.fromCodePoint(v) || c.codePoint !== label(v)) return false;
      b += width(v);
      u += v > 0xffff ? 2 : 1;
    } else {
      if (typeof c.byteEnd !== "number" || !Number.isSafeInteger(c.byteEnd)) return false;
      const length = c.byteEnd - b;
      if (length < 1 || length > 4) return false;
      b = c.byteEnd;
      u += length === 4 ? 2 : 1;
    }
    if (c.byteEnd !== b || c.utf16End !== u) return false;
  }
  return !literal || (typeof source === "string" && source.length === u);
}

export function isRecordMap(data: unknown): data is RecordMap {
  return checked(data, true);
}

export function isStructureMap(data: unknown): data is StructureMap {
  return checked(data, false);
}

/** Restore the bytes only after verifying every cell, slot, flag and coordinate. */
export function restore(map: RecordMap): Uint8Array {
  if (!isRecordMap(map)) throw new RecordError("INVALID_MAP");
  const n = map.cells.length;
  const result = new Uint8Array(n ? map.cells[n-1].byteEnd : 0);
  let at = 0;
  for (let i = 0; i < n; i++) {
    const v = map.cells[i].value.codePointAt(0)!;
    if (v < 0x80) result[at++] = v;
    else {
      if (v < 0x800) result[at++] = 0xc0 | (v >> 6);
      else {
        if (v < 0x10000) result[at++] = 0xe0 | (v >> 12);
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
