// v0.5.1 「장부 설계도」: data/schema.js의 키 지도(KEYS)가 data/market.sql과 맞는지,
// 「쓸 표 보기」가 기본 키·외래 키 표시를 그리는지.
//   - 기본 키 = CREATE TABLE의 `INTEGER PRIMARY KEY` 열. order_items에는 없고 (order_id, item_id) 둘이 함께 줄 하나를 가리킨다.
//   - 외래 키 = 다른 장부의 기본 키를 가리키는 열. 그 열의 NULL 아닌 값은 모두 가리키는 장부에 있다(실행기로 셈).
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { SCHEMA, KEYS } from "../../data/schema.js";
import { openEngine } from "../content.js";
import { tablesHTML } from "../../src/ui/tables.js";
import { LEDGER_SCHEMA } from "../../src/stall/ledger.js";

const SQL_TEXT = readFileSync(new URL("../../data/market.sql", import.meta.url), "utf8");

/** CREATE TABLE 줄에서 { 표: { cols: [...], pk: 열|null } } */
function parseCreate(text) {
  const out = {};
  for (const m of text.matchAll(/^CREATE TABLE (\w+) \((.*)\);$/gm)) {
    const defs = m[2].split(",").map((s) => s.trim());
    const cols = defs.map((d) => d.split(/\s+/)[0]);
    const pk = defs.filter((d) => /\bINTEGER PRIMARY KEY\b/i.test(d)).map((d) => d.split(/\s+/)[0]);
    assert.ok(pk.length <= 1, `${m[1]}: 기본 키가 둘 이상`);
    out[m[1]] = { cols, pk: pk[0] || null };
  }
  return out;
}
const DDL = parseCreate(SQL_TEXT);

let engine;
before(() => { engine = openEngine(); });
after(() => { if (engine) engine.close(); });
const one = (sql) => {
  const r = engine.run(sql);
  assert.ok(!r.error, `${sql}: ${r.error}`);
  return r.rows[0][0];
};

test("KEYS covers exactly the five market tables", () => {
  assert.deepEqual(Object.keys(KEYS).sort(), Object.keys(SCHEMA).sort());
  assert.deepEqual(Object.keys(DDL).sort(), Object.keys(SCHEMA).sort());
});

test("primary keys match INTEGER PRIMARY KEY in market.sql", () => {
  for (const t of Object.keys(SCHEMA)) assert.equal(KEYS[t].pk, DDL[t].pk, t);
  assert.equal(KEYS.order_items.pk, null);
  assert.deepEqual(KEYS.order_items.together, ["order_id", "item_id"]);
});

test("primary keys are unique and never NULL in the data", () => {
  for (const [t, k] of Object.entries(KEYS)) {
    const cols = k.pk ? [k.pk] : k.together;
    assert.ok(Array.isArray(cols) && cols.length, `${t}: 기본 키도 함께 가리키는 열도 없음`);
    for (const c of cols) assert.ok(DDL[t].cols.includes(c), `${t}.${c} 열이 없음`);
    const n = one(`SELECT COUNT(*) FROM ${t}`);
    const nulls = one(`SELECT COUNT(*) FROM ${t} WHERE ${cols.map((c) => `${c} IS NULL`).join(" OR ")}`);
    const distinct = one(`SELECT COUNT(*) FROM (SELECT DISTINCT ${cols.join(", ")} FROM ${t})`);
    assert.equal(nulls, 0, `${t}: 키가 빈 줄`);
    assert.equal(distinct, n, `${t}: 키가 겹치는 줄`);
  }
});

test("foreign keys: the agreed four, column exists, target is a primary key", () => {
  const all = Object.entries(KEYS).flatMap(([t, k]) => Object.entries(k.fk || {}).map(([c, to]) => `${t}.${c}->${to}.${KEYS[to] && KEYS[to].pk}`));
  assert.deepEqual(all.sort(), [
    "items.shop_id->shops.shop_id",
    "order_items.item_id->items.item_id",
    "order_items.order_id->orders.order_id",
    "orders.customer_id->customers.customer_id",
  ]);
  for (const [t, k] of Object.entries(KEYS)) {
    for (const [c, to] of Object.entries(k.fk || {})) {
      assert.ok(DDL[t].cols.includes(c), `${t}.${c} 열이 없음`);
      assert.ok(Object.hasOwn(SCHEMA[t].cols, c), `${t}.${c}의 한글 뜻이 없음`);
      assert.ok(KEYS[to] && KEYS[to].pk, `${t}.${c}가 가리키는 ${to}에 기본 키가 없음`);
      assert.ok(DDL[to].cols.includes(KEYS[to].pk));
    }
  }
});

test("every non-NULL foreign key value exists in the target table (engine)", () => {
  for (const [t, k] of Object.entries(KEYS)) {
    for (const [c, to] of Object.entries(k.fk || {})) {
      const pk = KEYS[to].pk;
      const orphan = one(`SELECT COUNT(*) FROM ${t} WHERE ${c} IS NOT NULL AND ${c} NOT IN (SELECT ${pk} FROM ${to})`);
      assert.equal(orphan, 0, `${t}.${c}: ${to}에 없는 번호 ${orphan}개`);
      assert.ok(one(`SELECT COUNT(*) FROM ${t} WHERE ${c} IS NOT NULL`) > 0, `${t}.${c}: 값이 하나도 없음`);
    }
  }
});

// ---- 「쓸 표 보기」 표시 ----
const li = (h, col) => {
  const m = new RegExp(`<li[^>]*data-col="${col}"[^>]*>([\\s\\S]*?)</li>`).exec(h);
  assert.ok(m, `${col} 줄이 없음`);
  return m[0];
};

test("sheet marks the primary key with a key icon and hidden text 기본 키", () => {
  const h = tablesHTML(["orders"]);
  const row = li(h, "order_id");
  assert.match(row, /class="[^"]*\bkey-pk\b/);
  assert.match(row, /<svg class="ic [^"]*"[^>]*aria-hidden="true"/);
  assert.match(row, /<span class="sr">기본 키<\/span>/);
  assert.doesNotMatch(li(h, "status"), /key-pk|key-fk/);
});

test("sheet tags a foreign key with → table and hidden text naming the target ledger", () => {
  const h = tablesHTML(["orders"]);
  const row = li(h, "customer_id");
  assert.match(row, /class="key-fk"[^>]*aria-hidden="true"[^>]*>→ customers</);
  assert.match(row, /<span class="sr">손님\(customers\) 장부의 번호를 가리켜요<\/span>/);
  assert.doesNotMatch(row, /key-pk/);
});

test("order_items has no key icon, two foreign key tags", () => {
  const h = tablesHTML(["order_items"]);
  assert.doesNotMatch(h, /key-pk/);
  assert.match(li(h, "order_id"), /→ orders</);
  assert.match(li(h, "item_id"), /→ items</);
  assert.doesNotMatch(li(h, "qty"), /key-fk/);
});

test("sheet never uses style attributes or emoji", () => {
  const h = tablesHTML(Object.keys(SCHEMA));
  assert.doesNotMatch(h, /\sstyle=/);
  assert.doesNotMatch(h, /\p{Extended_Pictographic}/u);
});

test("ledger sheets (가게 장부, same table names) get no key marks", () => {
  const h = tablesHTML(Object.keys(LEDGER_SCHEMA), LEDGER_SCHEMA);
  assert.match(h, /data-table="items"/);
  assert.doesNotMatch(h, /key-pk|key-fk/);
});
