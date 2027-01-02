import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import test from "node:test";

// icons.js draws into the page as it loads, so give it an empty one.
globalThis.document = { querySelectorAll: () => [] };
const { network, step } = await import("./static/graph.js");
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
    for (const url of [s.url, s.article, s.pdf, s.data?.[1]].filter((u) => u != null))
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

test("links join listed sources, and every source is in the graph", () => {
  const links = read("./static/links.json");
  const ids = new Set(list.map((s) => s.id));
  for (const [a, b] of [...links.cites, ...links.uses])
    assert.ok(ids.has(a) && ids.has(b) && a !== b, a + " " + b);
  // Our results are the only sources that "use" others.
  assert.ok(links.uses.every(([a]) => a.startsWith("own:")));
  const net = network(list, topics, links);
  assert.ok(list.every((s) => net.byId.get(s.id).near.size > 0));
  for (let i = 0; i < 200; i++) step(net, 0.985 ** i);
  assert.ok(net.nodes.every((n) => Math.hypot(n.x, n.y) < 5000));
});

test("a source with no links yet still appears under its topic", () => {
  const extra = {
    id: "pmid:1",
    topic: "food",
    use: "read",
    title: "New",
    by: "A",
  };
  const net = network([extra], topics, {
    cites: [["pmid:1", "gone"]],
    uses: [],
  });
  assert.equal(net.lines.length, 1);
  assert.equal(net.nodes.length, 2);
});

test("research availability is searchable independently of model use", () => {
  assert.equal(find(list, "full text screened", "", "").filter(s=>s.audit==="Full text screened").length,318);
  assert.equal(list.filter(s=>s.audit==="Full text unresolved").length,193);
  assert.equal(list.filter(s=>s.audit==="Files checked").length,27);
  assert.equal(list.filter(s=>s.audit==="No files verified").length,14);
  assert.equal(find(list, "pmid:40029149", "", "test").length,1);
});
