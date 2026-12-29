import type { RecordMap, Slot, Span } from "./record.js";
export * from "./record.js";
export declare const TRANSFORM: "beforeword/transform/1.0";
export declare const PLACEHOLDER: "[ ___ ]";
declare const header: Readonly<{
    readonly protocol: "beforeword/transform/1.0";
    readonly status: "RECORD_ONLY";
    readonly authority: "NONE";
    readonly finalMeaningAllowed: false;
    readonly encoding: "UTF-8";
}>;
type Header = typeof header;
export type Edit = (Slot & {
    readonly kind: "hide" | "slot";
}) | (Slot & {
    readonly kind: "insert" | "replace";
    readonly value: string;
});
export interface Operation {
    readonly remove: readonly Slot[];
    readonly add: readonly Edit[];
}
export interface Segment {
    readonly kind: "keep" | Edit["kind"];
    readonly source: Span;
    readonly view: Span;
}
export interface Projection extends Header {
    readonly text: string;
    readonly spans: readonly Segment[];
}
export type TransformCode = "INVALID_EDIT" | "OVERLAP" | "MISSING_EDIT" | "INVALID_SESSION";
export declare class TransformError extends Error {
    readonly code: TransformCode;
    constructor(code: TransformCode);
}
interface Delta {
    readonly removed: readonly Edit[];
    readonly added: readonly Edit[];
}
interface Link {
    readonly change: Delta;
    readonly next: Link | null;
    readonly depth: number;
}
export interface Session extends Header {
    readonly record: RecordMap;
    readonly edits: readonly Edit[];
    readonly past: Link | null;
    readonly future: Link | null;
    readonly undoCount: number;
    readonly redoCount: number;
}
export declare const openBytes: (input: Uint8Array) => Session;
export declare const openText: (input: string) => Session;
export declare const originalBytes: (session: Session) => Uint8Array;
export declare function commit(s: Session, op: Operation): Session;
export declare const apply: (s: Session, ...edits: Edit[]) => Session;
export declare const revert: (s: Session, from: number, to: number) => Session;
export declare function reset(s: Session): Session;
export declare function undo(s: Session): Session;
export declare function redo(s: Session): Session;
export declare function project(s: Session): Projection;
export interface Boundary {
    readonly min: number;
    readonly max: number;
    readonly exact: boolean;
}
export declare function mapBoundary(p: Projection, axis: "source" | "view", offset: number): Boundary;
export declare function serialize(s: Session): string;
export declare function deserialize(json: string): Session;
