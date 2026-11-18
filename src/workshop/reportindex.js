// 보고서 색인(v0.5): { id, need, steps, title, client, shop }[]. 앱이 시작할 때 한 번 넣는다(배포판 window.DUEOGI_REPORT_INDEX,
// 개발판 data/reports.js). 공방 상태(state.js)와 배지 판정(badges.js)이 함께 읽는다 — 배지 코드가 state.js를 부르면
// 서로 부르게 되므로(state.js → badges.js) 색인만 이 파일에 따로 둔다. 보고서 글은 넣지 않는다.
export const REPORT_ID_RE = /^R[1-9]\d*$/;

let INDEX = null;
let BY_ID = null;
const okEntry = (e) => !!e && typeof e === "object" && typeof e.id === "string" && REPORT_ID_RE.test(e.id)
  && Number.isInteger(e.need) && Number.isInteger(e.steps) && e.steps >= 1;

/** 색인 넣기(앱 시작 때 한 번). 비었거나 모양이 틀리면 던짐 */
export function setReportIndex(entries) {
  if (!Array.isArray(entries) || !entries.length || !entries.every(okEntry)) {
    throw new Error("setReportIndex: report index must be a non-empty array of { id: \"R1\", need, steps }");
  }
  INDEX = Object.freeze(entries.map((e) => Object.freeze({ ...e })));
  BY_ID = Object.assign(Object.create(null), Object.fromEntries(INDEX.map((e) => [e.id, e])));
}
/** 시험 전용 */
export function clearReportIndex() { INDEX = null; BY_ID = null; }
/** 색인(없으면 빈 목록) */
export const reportIndex = () => INDEX || [];
/** 색인의 그 보고서(없으면 null). 색인이 없으면 늘 null */
export const reportEntry = (id) => (BY_ID && typeof id === "string" && BY_ID[id]) || null;
/** 색인이 들어 있는가 */
export const hasReportIndex = () => !!INDEX;
