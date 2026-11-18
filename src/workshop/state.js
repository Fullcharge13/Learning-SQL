// 분석 보고서 공방 저장·열림·보상 (v0.5 작업 2, 설계 docs/specs/2026-11-18-분석-보고서-공방-설계.md W2·W6·W8·W10)
//
// 저장 save.workshop (saveVer 그대로, 없으면 null. migrate가 cleanWorkshop으로 정리):
//   { v: 1,
//     open: { R1: { step: 지금 절(0부터, 절 수와 같으면 완성 차례), best: XP를 받은 절 수(같은 절 XP를 다시 주지 않음),
//                   built: 지금 절의 조립을 통과해 결론을 고를 차례인가, shown: 지금 절을 「정답 보기」로 채웠나,
//                   draft: 지금 절 조립 화면 상태 { line, hintsShown, solutionSeen, submits, hadError } | null (이어 하기) } },
//     done: { R1: { at: "YYYY-MM-DD"|null } },   — 보고서 책장(다시 열면 질의를 다시 돌려 그림)
//     seen: ["R1", …] }                          — 열린 것을 공방 화면에서 본 보고서(홈 카드 새 소식 점)
// 보상: 절을 처음 채우면 XP 5(「정답 보기」로 채운 절은 0), 보고서를 처음 완성하면 XP 20. 엽전은 주지 않는다.
//   XP는 레슨과 같은 길: earnXp(하루 목표·연속 기록·이정표) → 퀘스트 "xp" tick → 배지(첫 보고서·보고서 장인).
// 지금 절·지금 보고서가 아닌 부름(두 번 누르기, 이미 끝난 절)은 아무것도 하지 않고 같은 저장을 돌려준다(XP 0).
// 절 수는 색인(reportIndexOf로 만든 { id, need, steps, title, client, shop })에서 안다. 앱은 setReportIndex로 한 번 넣는다
// (배포판 window.DUEOGI_REPORT_INDEX, 개발판 data/reports.js로 만든 색인). cleanWorkshop은 색인 없이도 돈다.
import { earnXp, isDate } from "../rules.js";
import { ensureQuests, tick } from "../quests.js";
import { checkBadges } from "../badges.js";
import { localDate } from "../today.js";
import { isDev } from "../devgate.js";
import { REPORT_ID_RE, setReportIndex, clearReportIndex, reportIndex, reportEntry, hasReportIndex } from "./reportindex.js";

export { setReportIndex, clearReportIndex, reportIndex };

export const SECTION_XP = 5;
export const REPORT_XP = 20;
const WORKSHOP_VER = 1;
const LINE_MAX = 24;

// ---- 색인(넣기·읽기는 reportindex.js) ----
/** 보고서 목록(REPORTS 또는 보고서 파일) → 색인. 절 글은 넣지 않는다(첫 HTML에 들어감) */
export function reportIndexOf(reports) {
  return (Array.isArray(reports) ? reports : []).map((r) => ({
    id: r.id, need: r.need, steps: Array.isArray(r.sections) ? r.sections.length : 0,
    title: r.title, client: r.client, shop: r.shop,
  }));
}

const isObj = (v) => !!v && typeof v === "object" && !Array.isArray(v);
const nonNegInt = (v) => (typeof v === "number" && Number.isFinite(v) ? Math.max(0, Math.floor(v)) : 0);
const knownId = (id) => typeof id === "string" && REPORT_ID_RE.test(id) && (!hasReportIndex() || !!reportEntry(id));
const stepsOf = (id) => { const e = reportEntry(id); return e ? e.steps : null; };

export function newWorkshop() {
  return { v: WORKSHOP_VER, open: {}, done: {}, seen: [] };
}

function cleanDraft(d) {
  if (!isObj(d)) return null;
  const line = [];
  for (const x of Array.isArray(d.line) ? d.line : []) {
    if (Number.isInteger(x) && x >= 0 && !line.includes(x) && line.length < LINE_MAX) line.push(x);
  }
  return { line, hintsShown: Math.min(9, nonNegInt(d.hintsShown)), solutionSeen: d.solutionSeen === true,
    submits: Math.min(999, nonNegInt(d.submits)), hadError: d.hadError === true };
}

function cleanOpen(id, v) {
  const n = stepsOf(id);
  let step = nonNegInt(v.step);
  if (n !== null) step = Math.min(step, n);   // n = 절을 모두 끝내고 완성(finishReport)을 기다림
  let best = Math.max(step, nonNegInt(v.best));
  if (n !== null) best = Math.min(best, n);
  return { step, best, built: v.built === true, shown: v.shown === true, draft: cleanDraft(v.draft) };
}

/** 저장의 workshop 칸 정리. 객체가 아니면 null(공방을 아직 안 씀) */
export function cleanWorkshop(raw) {
  if (!isObj(raw)) return null;
  const w = newWorkshop();
  if (isObj(raw.open)) for (const [id, v] of Object.entries(raw.open)) if (knownId(id) && isObj(v)) w.open[id] = cleanOpen(id, v);
  if (isObj(raw.done)) {
    for (const [id, v] of Object.entries(raw.done)) {
      if (!knownId(id)) continue;
      w.done[id] = { at: isObj(v) && isDate(v.at) ? v.at : null };
      delete w.open[id];
    }
  }
  if (Array.isArray(raw.seen)) for (const id of raw.seen) if (knownId(id) && !w.seen.includes(id)) w.seen.push(id);
  return w;
}

const toSet = (p) => (p instanceof Set ? p : new Set(p || []));
/** 이 보고서가 열렸나: need장 평가 통과, 개발자 모드 저장이면 모두 */
export const reportOpen = (entry, passed, save = null) => isDev(save) || (!!entry && toSet(passed).has(entry.need));

/** 보고서마다 { id, state: "locked"|"open"|"doing"|"done", step, total } (색인 차례) */
export function reportStates(save, passed) {
  const w = cleanWorkshop(save && save.workshop) || newWorkshop();
  return reportIndex().map((e) => {
    if (w.done[e.id]) return { id: e.id, state: "done", step: e.steps, total: e.steps };
    if (!reportOpen(e, passed, save)) return { id: e.id, state: "locked", step: 0, total: e.steps };
    const o = w.open[e.id];
    const doing = !!o && (o.step > 0 || o.built || (o.draft && o.draft.line.length > 0));
    return { id: e.id, state: doing ? "doing" : "open", step: o ? o.step : 0, total: e.steps };
  });
}

/** 홈 카드 새 소식 점: 열렸는데(완성 전) 공방 화면에서 아직 못 본 보고서가 있음 */
export function workshopNews(save, passed) {
  const w = cleanWorkshop(save && save.workshop) || newWorkshop();
  return reportStates(save, passed).some((r) => (r.state === "open" || r.state === "doing") && !w.seen.includes(r.id));
}

/** 공방 화면을 그릴 때: 지금 열린 보고서를 「봤음」으로. 새로 볼 것이 없으면 같은 저장 */
export function markWorkshopSeen(save, passed) {
  const w = cleanWorkshop(save && save.workshop) || newWorkshop();
  const add = reportStates(save, passed).filter((r) => r.state !== "locked" && !w.seen.includes(r.id)).map((r) => r.id);
  if (!add.length) return save;
  w.seen = [...w.seen, ...add];
  return { ...save, workshop: w };
}

/** 지금 절 상태. 진행이 없으면 { step: 0, built: false, shown: false, draft: null } */
export function sectionState(save, id) {
  const w = cleanWorkshop(save && save.workshop);
  const o = w && knownId(id) ? w.open[id] : null;
  return o ? { step: o.step, built: o.built, shown: o.shown, draft: o.draft } : { step: 0, built: false, shown: false, draft: null };
}

/** 지금 보고서(완성 전)의 지금 절 진행. 아니면 null */
function current(save, id, step) {
  if (!knownId(id)) return null;
  const w = cleanWorkshop(save && save.workshop) || newWorkshop();
  if (w.done[id]) return null;
  const o = w.open[id] || { step: 0, best: 0, built: false, shown: false, draft: null };
  if (o.step !== step) return null;
  return { w, o };
}

/** 조립 화면 상태 저장(이어 하기). 지금 절이 아니면 같은 저장 */
export function saveDraft(save, id, step, draft) {
  const c = current(save, id, step);
  if (!c) return save;
  c.w.open[id] = { ...c.o, draft: cleanDraft(draft) };
  return { ...save, workshop: c.w };
}

/** 지금 절의 조립 통과(결론 고를 차례). shown: 「정답 보기」로 채움(한 번 참이면 이 절은 참으로 남음) */
export function markBuilt(save, id, step, { shown = false } = {}) {
  const c = current(save, id, step);
  if (!c) return save;
  c.w.open[id] = { ...c.o, built: true, shown: c.o.shown || shown === true };
  return { ...save, workshop: c.w };
}

const dateOf = (now) => (typeof now === "string" && isDate(now) ? now : localDate(now instanceof Date ? now : new Date()));

/** XP를 레슨과 같은 길로: earnXp → 퀘스트 "xp" → 배지 */
function award(save, xp, now) {
  const date = dateOf(now);
  const at = now instanceof Date ? now : new Date();
  let s = save;
  const out = { xp, streakUp: false, milestone: null, finished: [], chest: false, badges: [] };
  if (xp > 0) {
    const goalBefore = s.streak && s.streak.lastGoalDate;
    const earned = earnXp(s, xp, date);
    s = earned.save;
    out.streakUp = s.streak.lastGoalDate === date && goalBefore !== date;
    out.milestone = earned.milestone;
    s = ensureQuests(s, date);
    const q = tick(s, "xp", date, xp);
    s = q.save;
    out.finished = q.finished;
    out.chest = q.chest;
  }
  s = { ...s, last_active_at: at.toISOString() };
  const got = checkBadges(s, { hour: at.getHours(), lessonDone: false, advancedIds: [] });
  if (got.length) s = { ...s, badges: [...(s.badges || []), ...got] };
  const had = new Set(save.badges || []);
  out.badges = (s.badges || []).filter((b) => !had.has(b));
  return { save: s, ...out };
}

/**
 * 지금 절의 결론까지 끝냄 → 다음 절. XP 5: 아직 XP를 받지 않은 절이고 「정답 보기」로 채우지 않았을 때.
 * 마지막 절이면 step이 절 수가 된다(완성은 finishReport). 지금 절이 아니면 { save(같음), xp: 0 }.
 * @returns { save, xp, streakUp, milestone, finished, chest, badges }
 */
export function finishSection(save, id, step, { shown = false } = {}, now = new Date()) {
  const none = { save, xp: 0, streakUp: false, milestone: null, finished: [], chest: false, badges: [] };
  const n = stepsOf(id);
  const c = current(save, id, step);
  if (!c || n === null || step >= n) return none;
  const usedSolution = c.o.shown || shown === true;
  const xp = !usedSolution && step >= c.o.best ? SECTION_XP : 0;
  c.w.open[id] = { step: step + 1, best: Math.max(c.o.best, step + 1), built: false, shown: false, draft: null };
  return award({ ...save, workshop: c.w }, xp, now);
}

/**
 * 모든 절을 끝낸 보고서를 완성 → 책장. 처음 완성이면 XP 20(「정답 보기」로 채운 절이 있어도). 배지 둘을 본다.
 * 절이 남았거나 이미 완성했으면 { save(같음), xp: 0, badges: [] }.
 */
export function finishReport(save, id, now = new Date()) {
  const none = { save, xp: 0, streakUp: false, milestone: null, finished: [], chest: false, badges: [] };
  const n = stepsOf(id);
  const c = n === null ? null : current(save, id, n);
  if (!c) return none;
  delete c.w.open[id];
  c.w.done[id] = { at: dateOf(now) };
  return award({ ...save, workshop: c.w }, REPORT_XP, now);
}
