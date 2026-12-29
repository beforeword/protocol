export declare const PROTOCOL: "beforeword/1.0";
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
export type ErrorCode = "INVALID_UTF8" | "INVALID_UTF16" | "INVALID_BYTES" | "SHARED_BYTES" | "INVALID_STRING" | "INVALID_MAP" | "INVALID_RANGE" | "NOT_BOUNDARY";
export declare class RecordError extends Error {
    readonly code: ErrorCode;
    readonly offset: number | null;
    constructor(code: ErrorCode, offset?: number | null);
}
export declare function beforeword(input: Uint8Array): RecordMap;
export declare function fromString(input: string): RecordMap;
export declare function structureOnly(input: Uint8Array): StructureMap;
export declare function compactStructure(input: Uint8Array): CompactMap;
export declare function rangeOf(map: Geometry, from: number, to: number): Span;
export declare function boundaryAt(map: Geometry, axis: "byte" | "utf16", offset: number): number;
export declare function isCompactMap(data: unknown): data is CompactMap;
export declare function expandStructure(map: CompactMap): StructureMap;
export declare function isRecordMap(data: unknown): data is RecordMap;
export declare function isStructureMap(data: unknown): data is StructureMap;
export declare function restore(map: RecordMap): Uint8Array;
