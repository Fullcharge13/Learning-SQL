// 배지 판정 (설계 §7). 새로 얻은 id만 돌려줌
// 장 묶음 배지: 그 묶음 마지막 장의 장 평가(N-5)를 통과(완료)하면 얻는다. 앞 장을 건너뛸 수 없으니 마지막 평가 하나로 본다.
import { BADGES } from "../data/badges.js";
import { isAdvancedId } from "./advanced.js";
import { REPORT_ID_RE, hasReportIndex, reportEntry } from "./workshop/reportindex.js";

const done = (s, id) => (s.completed_lessons || []).includes(id);
const stat = (s, k) => (s.stats && s.stats[k]) || 0;
// 분석 보고서 공방(v0.5): 완성한 보고서 수(save.workshop.done). 보고서 수는 data/reports.js의 5편(이 파일은 보고서 글을 부르지 않음).
// 셀 때는 색인에 있는 보고서만(색인이 없으면 R1~R{REPORT_TOTAL}만): 손으로 고친 저장의 R6~R8로 「보고서 장인」을 받지 않게(최종 검토 사소 4)
export const REPORT_TOTAL = 5;
const realReport = (id) => (hasReportIndex() ? !!reportEntry(id) : REPORT_ID_RE.test(id) && Number(id.slice(1)) <= REPORT_TOTAL);
const reportsDone = (s) => {
  const d = s.workshop && typeof s.workshop === "object" && s.workshop.done && typeof s.workshop.done === "object" ? s.workshop.done : {};
  return Object.keys(d).filter(realReport).length;
};

// ctx = { hour, lessonDone, advancedIds }: 밤 공부는 이번 검사에서 레슨을 끝냈고 22시~새벽 3시 59분일 때만.
// 「깊이 파는 사람」(advancedAll)은 지금 과정에 있는 심화 전부(레슨 목록의 심화 id = ctx.advancedIds)를 끝냈을 때.
//   심화 수는 장 파일에서 센다(v0.2~v0.3.4: 18개, v0.4: 36개). 한 번 받은 배지는 뒤 판에서 심화가 늘어도 그대로 남는다.
export const RULES = {
  first_query: (s) => done(s, "1-1"),
  book_reader: (s) => done(s, "5-5"),
  count_dokkaebi: (s) => done(s, "9-5"),
  join_master: (s) => done(s, "13-5"),
  analyst: (s) => done(s, "17-5"),
  streak7: (s) => ((s.streak && s.streak.best) || 0) >= 7,
  streak30: (s) => ((s.streak && s.streak.best) || 0) >= 30,
  streak100: (s) => ((s.streak && s.streak.best) || 0) >= 100,
  fixer: (s) => stat(s, "fixed") >= 5,
  hintfree10: (s) => stat(s, "hintfree") >= 10,
  perfectionist: (s) => stat(s, "perfect") >= 10,
  reviewer: (s) => stat(s, "review_items") >= 30,
  collector: (s) => (s.outfits || []).filter((o) => o !== "basic").length >= 3,
  night_owl: (s, ctx) => ctx.lessonDone === true && typeof ctx.hour === "number" && (ctx.hour >= 22 || ctx.hour < 4),
  advanced1: (s) => (s.completed_lessons || []).some(isAdvancedId),
  advancedAll: (s, ctx) => Array.isArray(ctx.advancedIds) && ctx.advancedIds.length > 0 && ctx.advancedIds.every((id) => done(s, id)),
  first_report: (s) => reportsDone(s) >= 1,
  report_master: (s) => reportsDone(s) >= REPORT_TOTAL,
};

export function checkBadges(save, ctx = {}) {
  const have = new Set(save.badges || []);
  return BADGES.map((b) => b.id).filter((id) => !have.has(id) && RULES[id](save, ctx || {}));
}

// 판정 R49(D7): 심화 레슨이 하나도 없으면 심화 배지 둘은 얻을 길이 없으니 진열장과 n/전체 수에서 숨긴다.
// 어느 장에라도 심화 레슨이 생기면(advancedCount > 0) 그대로 다시 보인다.
const ADVANCED_BADGES = new Set(["advanced1", "advancedAll"]);
export function shownBadges(advancedCount) {
  return advancedCount > 0 ? BADGES.slice() : BADGES.filter((b) => !ADVANCED_BADGES.has(b.id));
}
