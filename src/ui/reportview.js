// 보고서 절 결과 그리기 (v0.5 작업 3, 설계 W4). 화면 없이 글자(HTML)만 → node 시험(tests/unit/reportview.test.js).
// - "bars": 이름·숫자 두 열 → 가로 막대. 길이는 가장 큰 양수 값 = 100%. 0·음수·빈칸(NULL)은 0%.
//   길이는 data-lay-pct로만 적고 applyLayout이 CSSOM으로 넣는다(엄격한 CSP: style 속성 없음, v0.3.3 장치).
// - "number": 값 하나 → 큰 숫자(열 이름을 작게).
// - "table": 레슨과 같은 결과 표(tableHTML).
// 모든 글자는 esc를 거친다. 숫자는 결과 표처럼 소수 넷째 자리까지.
import { esc } from "./dom.js";
import { tableHTML } from "./table.js";
import { SCHEMA } from "../../data/schema.js";

const isNum = (v) => typeof v === "number" && Number.isFinite(v);
/** 칸 글자: NULL은 「NULL」, 실수는 소수 넷째 자리까지 */
export function cellText(v) {
  if (v === null || v === undefined) return "NULL";
  if (isNum(v)) return String(Math.round(v * 1e4) / 1e4 + 0);
  return String(v);
}

/** 막대 길이(%) 목록. 가장 큰 양수 = 100, 0·음수·NULL·숫자 아님 = 0. 양수가 하나도 없으면 모두 0 */
export function barPcts(rows) {
  const vals = (Array.isArray(rows) ? rows : []).map((r) => (Array.isArray(r) ? r[1] : null));
  const max = Math.max(0, ...vals.filter(isNum));
  return vals.map((v) => (isNum(v) && v > 0 && max > 0 ? Math.max(1, Math.round((v / max) * 100)) : 0));
}

/** 가로 막대그래프. rows = [[이름, 값], …] */
export function barsHTML(rows, { label = "막대그래프" } = {}) {
  const list = Array.isArray(rows) ? rows : [];
  const pct = barPcts(list);
  const items = list.map((r, i) => {
    const name = Array.isArray(r) ? r[0] : "";
    const v = Array.isArray(r) ? r[1] : null;
    return `<li class="bar-row"><span class="bar-name">${esc(cellText(name))}</span>`
      + `<span class="bar-track" aria-hidden="true"><span class="bar-fill" data-lay-pct="${pct[i]}"></span></span>`
      + `<span class="bar-val${v === null || v === undefined ? " null" : ""}">${esc(cellText(v))}</span></li>`;
  }).join("");
  return `<ol class="bars" aria-label="${esc(label)}">${items}</ol>`;
}

/** 큰 숫자 하나. rows = [[값]] */
export function numberHTML(rows, columns = []) {
  const r = Array.isArray(rows) && Array.isArray(rows[0]) ? rows[0] : null;
  if (!r) return `<p class="big-num empty">결과가 없어요</p>`;
  const col = Array.isArray(columns) && columns.length ? columns[0] : "";
  return `<p class="big-num"><span class="big-val${r[0] === null || r[0] === undefined ? " null" : ""}">${esc(cellText(r[0]))}</span>`
    + `${col !== "" ? `<span class="big-col">${esc(col)}</span>` : ""}</p>`;
}

/** 절의 show에 맞춰 그림. r = 실행 결과 { columns, rows } */
export function showHTML(show, r, { tables = null, sql = null, label = "보고서 결과 표" } = {}) {
  const rows = r && Array.isArray(r.rows) ? r.rows : [];
  const columns = r && Array.isArray(r.columns) ? r.columns : [];
  if (show === "bars") return barsHTML(rows, { label: `${label} 막대그래프` });
  if (show === "number") return numberHTML(rows, columns);
  return tableHTML({ columns, rows, truncated: !!(r && r.truncated) }, { ko: SCHEMA, tables, label, sql });
}
