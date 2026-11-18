// 보고서 그리기 (v0.5 작업 3, 설계 W4): 막대(barsHTML)·큰 숫자(numberHTML). 막대 길이는 data-lay-pct(CSP: style 속성 없음)
import { test } from "node:test";
import assert from "node:assert/strict";
import { barsHTML, numberHTML, barPcts, showHTML } from "../../src/ui/reportview.js";

const pcts = (html) => [...html.matchAll(/data-lay-pct="(\d+)"/g)].map((m) => Number(m[1]));

test("bars: max row is 100%, others proportional", () => {
  const h = barsHTML([["금방망이", 400], ["장승", 350], ["식혜", 5]]);
  assert.deepEqual(pcts(h), [100, 88, 1]);
  assert.match(h, /금방망이/);
  assert.match(h, />400</);
});

test("bars: 0, negative and NULL give 0%", () => {
  assert.deepEqual(barPcts([["a", 0], ["b", -5], ["c", null], ["d", 10]]), [0, 0, 0, 100]);
  const h = barsHTML([["a", 0], ["b", -5], ["c", null], ["d", 10]]);
  assert.deepEqual(pcts(h), [0, 0, 0, 100]);
  assert.match(h, /NULL/);
  assert.match(h, />-5</);
});

test("bars: all zero or all negative → all 0%, no NaN", () => {
  assert.deepEqual(barPcts([["a", 0], ["b", 0]]), [0, 0]);
  assert.deepEqual(barPcts([["a", -1], ["b", -2]]), [0, 0]);
  assert.ok(!/NaN|Infinity/.test(barsHTML([["a", 0]])));
});

test("bars: a single row is drawn full", () => {
  const h = barsHTML([["약과", 9]]);
  assert.deepEqual(pcts(h), [100]);
  assert.equal((h.match(/class="bar-row"/g) || []).length, 1);
});

test("bars: label text is escaped, never a tag", () => {
  const h = barsHTML([["<b>x</b>", 3], ["\"><img src=x onerror=1>", 1]]);
  assert.ok(!h.includes("<b>"));
  assert.ok(!/<img/i.test(h));
  assert.match(h, /&lt;b&gt;x&lt;\/b&gt;/);
});

test("no style= attribute anywhere (strict CSP)", () => {
  for (const h of [barsHTML([["a", 1], ["b", 2]]), numberHTML([[139]], ["n"]),
    showHTML("table", { columns: ["a"], rows: [[1]] }), showHTML("bars", { columns: ["a", "b"], rows: [["x", 1]] })]) {
    assert.ok(!/\sstyle\s*=/.test(h), h);
  }
});

test("bars: real numbers keep up to 4 decimals", () => {
  assert.match(barsHTML([["6번", 46.4], ["3번", 41.8]]), />46\.4</);
  assert.match(barsHTML([["x", 1 / 3]]), />0\.3333</);
});

test("number: one big value with its column name; NULL and text are escaped", () => {
  const h = numberHTML([[139]], ["n"]);
  assert.match(h, /class="big-num"/);
  assert.match(h, />139</);
  assert.match(h, />n</);
  assert.match(numberHTML([[null]], ["n"]), /NULL/);
  assert.ok(!numberHTML([["<i>"]], ["<x>"]).includes("<i>"));
  assert.match(numberHTML([], []), /결과가 없어요/);
});

test("showHTML dispatches table / bars / number", () => {
  const r = { columns: ["name", "price"], rows: [["식혜", 5]] };
  assert.match(showHTML("bars", r), /class="bars"/);
  assert.match(showHTML("table", r), /<table/);
  assert.match(showHTML("number", { columns: ["n"], rows: [[3]] }), /big-num/);
});
