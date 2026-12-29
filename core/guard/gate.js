// beforeword · Kirill Shebetov · beforeword.xyz · MIT
import { fromString, isRecordMap } from "../dist/record.js";
export const GUARD = "beforeword/guard/1.0";
// No input text, positions, fragments or caller-supplied fields in any halt.
function halt(reason) {
    return Object.freeze({ status: "HALT", reason });
}
/** Decoded data only. No text scanning, coercion, inferred operation or default permission. */
export function gate(request) {
    try {
        if (typeof request !== "object" || request === null || Array.isArray(request) ||
            Reflect.ownKeys(request).length !== 2)
            return halt("INVALID_REQUEST");
        const op = Object.getOwnPropertyDescriptor(request, "operation");
        const map = Object.getOwnPropertyDescriptor(request, "record");
        if (!op?.enumerable || !map?.enumerable || !Object.hasOwn(op, "value") ||
            !Object.hasOwn(map, "value"))
            return halt("INVALID_REQUEST");
        switch (op.value) {
            case "OBJECT":
            case "TRUTH":
            case "FINAL_CONCLUSION":
            case "AUTHORITY":
                return halt("DISALLOWED_OPERATION");
            case "RECORD_ONLY": {
                const record = map.value;
                if (!isRecordMap(record))
                    return halt("INVALID_RECORD");
                // Return only immutable objects created by the core, even for a mutable JSON input.
                return fromString(record.source);
            }
            default:
                return halt("INVALID_REQUEST");
        }
    }
    catch {
        // Non-data inputs such as revoked proxies must never authorize a result.
        return halt("INVALID_REQUEST");
    }
}
