// 「쓸 표 보기」 시트 (설계 §3): 문제가 쓰는 표마다 한글 이름, 열 목록(`name — 이름`), `SELECT * FROM 표` 결과(작은 표는 통째로, 큰 표는 앞 20행 + 전체 행 수 — v0.2.1).
//   openTables(names, sql) → 닫힐 때 resolve하는 약속. 닫기 단추·Esc·바깥 누르기로 닫힘(dialog 도우미).
//   openTables(names, sql, { schema, ledgerSql }) (v0.3 가게): 장터 대신 가게 장부. 표 설명은 schema(LEDGER_SCHEMA),
//     표는 sql.runLedger(ledgerSql, [SELECT * FROM …])로 오늘 아침 장부를 새로 올려 한 번에 돌린다.
// 시트를 닫은 뒤에 끝난 실행은 아무것도 그리지 않는다.
// v0.5.1 「장부 설계도」: 장터 표의 열 목록에 기본 키는 열쇠 그림, 외래 키는 「→ 표 이름」을 붙인다(data/schema.js KEYS).
//   그림·글자는 읽기 프로그램에 숨기고(aria-hidden) 대신 숨은 글 「기본 키」·「손님(customers) 장부의 번호를 가리켜요」를 읽힌다.
//   가게 장부(LEDGER_SCHEMA)는 표 이름이 같아도 키 표시를 하지 않는다(장터 지도와 다른 장부).
import { SCHEMA, KEYS } from "../../data/schema.js";
import { dialog, esc, icon } from "./dom.js";
import { fillResults, whenEngine, FAIL_LINE, SHEET_FULL, SHEET_HEAD } from "./sqlview.js";
import { tableHTML } from "./table.js";

/** 열 하나의 키 표시(장터 표만). 기본 키: 이름 옆 열쇠 그림 + 끝에 숨은 글 「기본 키」.
 *  외래 키: 끝에 「→ 표」 꼬리표 + 숨은 글 「손님(customers) 장부의 번호를 가리켜요」. 그림·꼬리표는 읽기 프로그램에 숨김 */
function keyMarks(table, col, schema) {
  const none = { cls: "", icon: "", tail: "" };
  if (schema !== SCHEMA || !Object.hasOwn(KEYS, table)) return none;
  const k = KEYS[table];
  if (k.pk === col) return { cls: " key-pk", icon: icon("key", "key-ic"), tail: ` <span class="sr">기본 키</span>` };
  const to = k.fk && Object.hasOwn(k.fk, col) ? k.fk[col] : null;
  if (to && Object.hasOwn(SCHEMA, to)) {
    return { cls: " key-fkrow", icon: "",
      tail: ` <span class="key-fk" aria-hidden="true">→ ${esc(to)}</span><span class="sr">${esc(`${SCHEMA[to].ko}(${to}) 장부의 번호를 가리켜요`)}</span>` };
  }
  return none;
}

/** 이 표들 가운데 키 표시가 붙는 것이 있나(범례를 보일지) */
export function hasKeyMarks(names, schema = SCHEMA) {
  return schema === SCHEMA && (names || []).some((n) => Object.hasOwn(KEYS, n) && Object.hasOwn(SCHEMA, n));
}

export function tablesHTML(names, schema = SCHEMA) {
  return (names || []).filter((n) => Object.hasOwn(schema, n)).map((n) => {
    const t = schema[n];
    const row = ([c, ko]) => {
      const m = keyMarks(n, c, schema);
      return `<li class="col-row${m.cls}" data-col="${esc(c)}"><code>${esc(c)}</code>${m.icon} — ${esc(ko)}${m.tail}</li>`;
    };
    return `<section class="tbl-sec" data-table="${esc(n)}">
      <h3 class="tbl-name">${esc(t.ko)} <small class="mono">${esc(n)}</small></h3>
      <ul class="col-list">${Object.entries(t.cols).map(row).join("")}</ul>
      <div class="sql-result" data-sql="${esc(`SELECT * FROM ${n}`)}" data-box="sheet"><p class="muted">표를 불러오는 중…</p></div>
    </section>`;
  }).join("");
}

/** 가게 장부 표 채우기: 실행기가 준비되면 장부를 올려 표마다 SELECT * 를 한 번에 돌린다. 돌려주는 함수를 부르면 멈춤 */
function fillLedger(root, sql, ledgerSql, schema) {
  let stopped = false;
  const nodes = Array.from(root.querySelectorAll(".sql-result[data-sql]"));
  if (!nodes.length) return () => {};
  const fail = (text) => { for (const n of nodes) if (n.isConnected) n.innerHTML = `<p class="muted sql-err">${esc(text)}</p>`; };
  const w = whenEngine(sql);
  w.promise.then(async (ok) => {
    if (stopped) return;
    if (!ok) { fail(FAIL_LINE); return; }
    let r;
    try { r = await sql.runLedger(ledgerSql, nodes.map((n) => n.dataset.sql)); } catch (e) { r = { error: String(e), results: [] }; }
    if (stopped) return;
    if (r.error) { fail("표를 보여 줄 수 없어요"); return; }
    nodes.forEach((node, i) => {
      if (!node.isConnected) return;
      const res = r.results[i];
      if (!res || res.error) { node.innerHTML = `<p class="muted sql-err">표를 보여 줄 수 없어요</p>`; return; }
      const n = res.rows.length;
      node.innerHTML = n > SHEET_FULL
        ? tableHTML(res, { ko: schema, max: SHEET_HEAD, label: "표 미리 보기", more: `처음 ${SHEET_HEAD}행만 보여요 · 전체 ${n}행` })
        : tableHTML(res, { ko: schema, max: SHEET_FULL, label: "표 보기" });
      node.dataset.filled = "1";
    });
  });
  return () => { stopped = true; w.cancel(); };
}

// 범례: 그림은 숨기고 같은 뜻의 글을 그대로 읽힌다
//   두 덩어리(열쇠 + 기본 키 / → + 다른 장부…)로 묶어 좁은 화면에서는 덩어리째 줄을 바꾼다
export const KEY_LEGEND = `<p class="muted tables-legend"><span class="lg-part">${icon("key", "key-ic")}<span class="sr">열쇠 표시는 </span><span>기본 키</span><span aria-hidden="true"> ·</span></span><span class="lg-part"><span class="key-fk" aria-hidden="true">→</span><span class="sr">, 화살표 표시는 </span><span>다른 장부를 가리키는 번호</span></span></p>`;

export function openTables(names, sql, { schema = null, ledgerSql = null } = {}) {
  const ledger = typeof ledgerSql === "string" && ledgerSql !== "";
  const sc = schema || SCHEMA;
  const p = dialog({
    title: ledger ? "쓸 표 보기 · 가게 장부" : "쓸 표 보기", cls: "tables",
    body: `${ledger ? `<p class="muted tables-note">오늘 아침 가게 장부예요. 칸의 SQL은 이 표들을 봐요.</p>` : ""}${hasKeyMarks(names, sc) ? KEY_LEGEND : ""}<div class="tables-sheet">${tablesHTML(names, sc)}</div>`,
    buttons: [{ label: "닫기", value: true, kind: "primary" }],
  });
  // dialog()는 창을 바로 붙이므로 지금 찾을 수 있다
  const sheet = document.querySelector(".tables-sheet");
  const stop = !sheet ? () => {} : ledger ? fillLedger(sheet, sql, ledgerSql, sc) : fillResults(sheet, sql);
  return p.then((v) => { stop(); return v; });
}
