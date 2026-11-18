// 분석 보고서 공방 상태·열림·보상·배지 (v0.5 작업 2, 설계 W2·W6·W8·W10). src/workshop/state.js
import { test, beforeEach } from "node:test";
import assert from "node:assert/strict";
import {
  setReportIndex, clearReportIndex, reportIndexOf, newWorkshop, cleanWorkshop, reportStates, workshopNews,
  markWorkshopSeen, sectionState, saveDraft, markBuilt, finishSection, finishReport, SECTION_XP, REPORT_XP,
} from "../../src/workshop/state.js";
import { newSave, migrate } from "../../src/save.js";
import { checkBadges } from "../../src/badges.js";
import { BADGES } from "../../data/badges.js";
import { REPORTS } from "../../data/reports.js";
import { DEV_MARK } from "../../src/devgate.js";

const INDEX = reportIndexOf(REPORTS);
beforeEach(() => setReportIndex(INDEX));
const DAY = "2026-11-18";
const NOW = new Date(2026, 10, 18, 12, 0, 0);
const passedUpTo = (n) => new Set(Array.from({ length: n }, (_, i) => i + 1));

/** 보고서 하나를 끝까지: 절마다 조립 통과 → 결론 → 마지막에 완성 */
function completeReport(s, id, { shown = false } = {}) {
  const total = INDEX.find((e) => e.id === id).steps;
  let xp = 0;
  for (let k = 0; k < total; k++) {
    s = markBuilt(s, id, k, { shown });
    const r = finishSection(s, id, k, { shown }, NOW);
    s = r.save; xp += r.xp;
  }
  const f = finishReport(s, id, NOW);
  return { save: f.save, xp: xp + f.xp, badges: f.badges };
}

test("report index from REPORTS: id, need, steps, title (no section text)", () => {
  assert.deepEqual(INDEX.map((e) => [e.id, e.need, e.steps]), [["R1", 5, 3], ["R2", 8, 3], ["R3", 11, 3], ["R4", 14, 3], ["R5", 16, 3]]);
  for (const e of INDEX) assert.deepEqual(Object.keys(e).sort(), ["client", "id", "need", "shop", "steps", "title"]);
  assert.throws(() => setReportIndex([]));
});

test("newSave has workshop null; migrate keeps null and cleans broken workshops", () => {
  assert.equal(newSave().workshop, null);
  assert.equal(migrate({ yeopjeon: 3 }).workshop, null);
  for (const bad of [5, "x", [], { open: 7, done: "y", seen: 3 }, { open: { R1: null, R9: { step: 2 }, toString: { step: 1 }, X1: {} } }]) {
    const s = migrate({ yeopjeon: 0, workshop: bad });
    assert.ok(s.workshop === null || (typeof s.workshop === "object" && s.workshop.v === 1), JSON.stringify(bad));
  }
  const s = migrate({ yeopjeon: 0, workshop: { open: { R1: { step: 99, best: -3, draft: { line: [1, "x", 2, 2] } }, R9: { step: 0 } }, done: { R2: { at: "nope" } }, seen: ["R1", "R1", "zz"] } });
  assert.deepEqual(s.workshop.open.R1.step, 3, "step clamped to steps (3 = waiting for completion)");
  assert.equal(s.workshop.open.R9, undefined, "unknown id dropped");
  assert.deepEqual(s.workshop.done, { R2: { at: null } });
  assert.deepEqual(s.workshop.seen, ["R1"]);
  assert.deepEqual(s.workshop.open.R1.draft.line, [1, 2]);
});

test("cleanWorkshop survives weird input without an index", () => {
  clearReportIndex();
  assert.equal(cleanWorkshop(null), null);
  assert.equal(cleanWorkshop("x"), null);
  const w = cleanWorkshop({ open: { R1: { step: 7 } }, done: {}, seen: [] });
  assert.equal(w.open.R1.step, 7);
  assert.deepEqual(newWorkshop(), { v: 1, open: {}, done: {}, seen: [] });
});

test("locked before chapter 5; R1 opens when chapter 5 is passed; dev opens all", () => {
  const s = newSave();
  assert.ok(reportStates(s, passedUpTo(4)).every((r) => r.state === "locked"));
  const st = reportStates(s, passedUpTo(5));
  assert.deepEqual(st.map((r) => r.state), ["open", "locked", "locked", "locked", "locked"]);
  assert.deepEqual(st[0], { id: "R1", state: "open", step: 0, total: 3 });
  assert.ok(reportStates({ ...s, [DEV_MARK]: true }, new Set()).every((r) => r.state === "open"));
  assert.deepEqual(reportStates(s, passedUpTo(17)).map((r) => r.state), ["open", "open", "open", "open", "open"]);
});

test("doing and done states, step counts", () => {
  let s = newSave();
  s = markBuilt(s, "R1", 0, { shown: false });
  assert.equal(reportStates(s, passedUpTo(5))[0].state, "doing");
  s = finishSection(s, "R1", 0, {}, NOW).save;
  assert.deepEqual(reportStates(s, passedUpTo(5))[0], { id: "R1", state: "doing", step: 1, total: 3 });
  s = completeReport(s, "R1").save;
  assert.deepEqual(reportStates(s, passedUpTo(5))[0], { id: "R1", state: "done", step: 3, total: 3 });
});

test("xp once: section XP 5 once, report XP 20 once, double calls give nothing", () => {
  let s = newSave();
  s = markBuilt(s, "R1", 0, { shown: false });
  const a = finishSection(s, "R1", 0, {}, NOW);
  assert.equal(a.xp, SECTION_XP);
  const again = finishSection(a.save, "R1", 0, {}, NOW);   // 두 번 누르기: 지난 절
  assert.equal(again.xp, 0);
  assert.equal(again.save, a.save, "stale step is a no-op");
  s = a.save;
  for (const k of [1, 2]) { s = markBuilt(s, "R1", k, {}); s = finishSection(s, "R1", k, {}, NOW).save; }
  const f = finishReport(s, "R1", NOW);
  assert.equal(f.xp, REPORT_XP);
  assert.equal(f.save.xp, SECTION_XP * 3 + REPORT_XP);
  assert.equal(finishReport(f.save, "R1", NOW).xp, 0, "report XP once");
  assert.equal(finishSection(f.save, "R1", 2, {}, NOW).xp, 0, "done report gives no section XP");
  assert.equal(f.save.yeopjeon - newSave().yeopjeon >= 0, true);
});

test("finishReport before the last section does nothing", () => {
  let s = markBuilt(newSave(), "R1", 0, {});
  s = finishSection(s, "R1", 0, {}, NOW).save;
  const f = finishReport(s, "R1", NOW);
  assert.equal(f.xp, 0);
  assert.equal(f.save, s);
});

test("section filled with 「정답 보기」 gives XP 0 but the report goes on (W10)", () => {
  let s = markBuilt(newSave(), "R1", 0, { shown: true });
  const r = finishSection(s, "R1", 0, { shown: false }, NOW);   // 결론 때 깃발을 잊어도 markBuilt의 shown이 남음
  assert.equal(r.xp, 0);
  assert.equal(sectionState(r.save, "R1").step, 1);
  const all = completeReport(newSave(), "R2", { shown: true });
  assert.equal(all.xp, REPORT_XP, "only the completion XP");
});

test("no yeopjeon from the workshop itself; XP enters daily goal and quests", () => {
  const s0 = { ...newSave(), quests: { date: DAY, ids: ["q_xp20", "q_lessons2", "q_perfect"], progress: {}, done: [], chest: false } };
  const r = completeReport(s0, "R1");
  assert.equal(r.save.xp, 35);
  assert.equal(r.save.streak.todayXp, 35);
  assert.equal(r.save.streak.lastGoalDate, DAY, "daily goal 20 reached");
  assert.ok(r.save.quests.done.includes("q_xp20"));
  assert.equal(r.save.yeopjeon, 5, "only the quest reward (q_xp20), nothing from the workshop");
});

test("badges: first_report after 1 report, report_master after all 5; table has 18", () => {
  assert.equal(BADGES.length, 18);
  assert.deepEqual(BADGES.slice(-2).map((b) => [b.id, b.name]), [["first_report", "첫 보고서"], ["report_master", "보고서 장인"]]);
  let s = newSave();
  const r1 = completeReport(s, "R1");
  assert.deepEqual(r1.badges, ["first_report"]);
  s = r1.save;
  for (const id of ["R2", "R3", "R4"]) { const r = completeReport(s, id); assert.deepEqual(r.badges, []); s = r.save; }
  const r5 = completeReport(s, "R5");
  assert.deepEqual(r5.badges, ["report_master"]);
  assert.deepEqual(checkBadges(r5.save), []);
});

test("badges count only reports in the index: a tampered save with R6~R8 does not earn 보고서 장인", () => {
  const tampered = { ...newSave(), workshop: { v: 1, open: {}, done: { R1: { at: null }, R6: { at: null }, R7: { at: null }, R8: { at: null }, R9: { at: null } }, seen: [] } };
  assert.deepEqual(checkBadges(tampered), ["first_report"], "R1 only is real");
  const migrated = migrate({ yeopjeon: 0, workshop: tampered.workshop });   // 색인이 있으면 정리 때도 색인 밖 id를 버림
  assert.deepEqual(Object.keys(migrated.workshop.done), ["R1"]);
  const all = { ...newSave(), workshop: { v: 1, open: {}, done: Object.fromEntries(INDEX.map((e) => [e.id, { at: null }])), seen: [] } };
  assert.deepEqual(checkBadges(all), ["first_report", "report_master"]);
  clearReportIndex();
  assert.deepEqual(checkBadges(tampered), ["first_report"], "without an index only R1~R5 (REPORT_TOTAL) count");
});

test("news dot: new opened report shows a dot until seen; locked shows none", () => {
  let s = newSave();
  assert.equal(workshopNews(s, passedUpTo(4)), false);
  assert.equal(workshopNews(s, passedUpTo(5)), true);
  s = markWorkshopSeen(s, passedUpTo(5));
  assert.equal(workshopNews(s, passedUpTo(5)), false);
  assert.equal(workshopNews(s, passedUpTo(8)), true, "R2 newly opened");
  s = markWorkshopSeen(s, passedUpTo(8));
  assert.equal(workshopNews(s, passedUpTo(8)), false);
  const same = markWorkshopSeen(s, passedUpTo(8));
  assert.equal(same, s, "nothing new → same save object");
});

test("draft: saved per current step, cleaned, dropped when the section ends", () => {
  let s = saveDraft(newSave(), "R1", 0, { line: [3, 1, "x"], hintsShown: 2, solutionSeen: false, submits: 1, hadError: true });
  assert.deepEqual(sectionState(s, "R1"), { step: 0, built: false, shown: false, draft: { line: [3, 1], hintsShown: 2, solutionSeen: false, submits: 1, hadError: true } });
  assert.equal(saveDraft(s, "R1", 2, { line: [1] }), s, "other step ignored");
  s = markBuilt(s, "R1", 0, {});
  assert.equal(sectionState(s, "R1").built, true);
  s = finishSection(s, "R1", 0, {}, NOW).save;
  assert.deepEqual(sectionState(s, "R1"), { step: 1, built: false, shown: false, draft: null });
  assert.equal(saveDraft(newSave(), "R9", 0, { line: [1] }).workshop, null, "unknown id ignored");
});

test("workshop never touches lesson or stall records", () => {
  const base = { ...newSave(), completed_lessons: ["1-1"], stall: null, yeopjeon: 7 };
  const r = completeReport(base, "R1");
  assert.deepEqual(r.save.completed_lessons, ["1-1"]);
  assert.equal(r.save.stall, null);
  assert.deepEqual(r.save.stats, base.stats);
});
