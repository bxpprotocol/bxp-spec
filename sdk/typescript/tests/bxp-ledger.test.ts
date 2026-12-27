// Regression test: the exposure ledger must work when the SDK runs as an ES module.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

test("ledger code never calls require(), which ES modules do not have", () => {
  const source = readFileSync(new URL("../bxp-sdk.ts", import.meta.url), "utf8");
  assert.equal(/\brequire\(/.test(source.replace(/\/\/.*$/gm, "")), false);
});

test("createExposureEntry emits the sha256: prefix required by SPEC 10.5", () => {
  const source = readFileSync(new URL("../bxp-sdk.ts", import.meta.url), "utf8");
  assert.match(source, /entry\.entryHash = "sha256:" \+/);
});
