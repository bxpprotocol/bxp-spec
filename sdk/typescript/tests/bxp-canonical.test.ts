import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { stableStringify } from "../bxp-canonical.ts";

const cases = JSON.parse(readFileSync(
  new URL("../../../conformance/canonical_json.json", import.meta.url), "utf8"));

test("canonical JSON matches the shared cases", () => {
  for (const c of cases) {
    assert.equal(stableStringify(c.input), c.canonical);
    assert.equal("sha256:" + createHash("sha256").update(c.canonical, "utf8").digest("hex"), c.sha256);
  }
});

test("nested tampering changes the canonical form", () => {
  const record = { agents: [{ value: 5 }] };
  const before = stableStringify(record);
  record.agents[0].value = 500;
  assert.notEqual(stableStringify(record), before);
});
