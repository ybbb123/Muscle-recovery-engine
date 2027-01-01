import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import test from "node:test";

// icons.js draws into the page as it loads, so give it an empty one.
globalThis.document = { querySelectorAll: () => [] };
const { find, topics, uses } = await import("./static/sources.js");
const read = (name) =>
  JSON.parse(readFileSync(new URL(name, import.meta.url), "utf8"));
const list = read("./static/sources.json");

test("the built page matches the list people edit", () => {
  const pick = ({ id, topic, use, note }) => ({ id, topic, use, note });
  assert.deepEqual(list.map(pick), read("./sources.json").map(pick));
  assert.equal(new Set(list.map((s) => s.id)).size, list.length);
});

test("every source can be shown and opened", () => {
  for (const s of list) {
    assert.ok(s.title && s.by && s.note, s.id);
    assert.ok(
      Object.hasOwn(topics, s.topic) && Object.hasOwn(uses, s.use),
      s.id,
    );
    for (const url of [s.url, s.pdf, s.data?.[1]].filter((u) => u != null))
      assert.equal(new URL(url).protocol, "https:", s.id);
  }
});

test("stored pages are only from papers whose licence allows it", () => {
  for (const s of list.filter((s) => s.preview)) {
    assert.match(s.licence, /^(CC BY|CC BY-SA|CC0)$/, s.id);
    assert.ok(
      existsSync(new URL("./static/" + s.preview, import.meta.url)),
      s.id,
    );
  }
});

test("a retracted paper is flagged and never used", () => {
  const bad = list.filter((s) => s.retracted);
  assert.ok(bad.some((s) => s.id === "pmid:33337690"));
  assert.ok(bad.every((s) => s.use === "out"));
});

test("search combines words, topic and use", () => {
  assert.ok(find(list, "refalo failure", "", "").length >= 2);
  assert.ok(find(list, "", "sets", "fit").every((s) => s.topic === "sets"));
  assert.equal(find(list, "", "", "").length, list.length);
  assert.equal(find(list, "no such paper", "", "").length, 0);
});
