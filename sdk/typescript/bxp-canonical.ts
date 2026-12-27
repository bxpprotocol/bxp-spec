/**
 * Canonical JSON for hashing (SPEC.md 5.5.1a, RFC 8785). Matches Python's
 * bxp_canonical.canonical_json; conformance/canonical_json.json checks both.
 */
export function stableStringify(obj: unknown): string {
  const value = typeof (obj as any)?.toJSON === "function" ? (obj as any).toJSON() : obj;
  if (typeof value === "number" && !Number.isFinite(value)) {
    throw new Error("NaN and Infinity cannot be hashed");
  }
  if (value === null || typeof value !== "object") return JSON.stringify(value) ?? "null";
  if (Array.isArray(value)) return "[" + value.map(stableStringify).join(",") + "]";
  const record = value as Record<string, unknown>;
  return "{" + Object.keys(record).sort()
    .filter((k) => record[k] !== undefined)
    .map((k) => JSON.stringify(k) + ":" + stableStringify(record[k]))
    .join(",") + "}";
}
