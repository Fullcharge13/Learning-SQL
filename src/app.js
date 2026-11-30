// 두억이와 SQL! — 앱 입구. 상태는 app = { save, screen, modal } 하나, 화면 전환은 show() 하나.
import { migrate, takeRefundNotice, refundNoticeText } from "./save.js";
import { rollDay, earnXp } from "./rules.js";
import { stallPassedFor } from "./stall/state.js";
import { readDevFlag, setDevMode, loadSlot, storeSlot, keysFor, markDev } from "./devmode.js";
import { lessonStateOf } from "./curriculum.js";
import { ensureQuests } from "./quests.js";
import { say as pickLine } from "./say.js";
import { OUTFITS } from "../data/outfits.js";
import { localDate, daysSince } from "./today.js";
import { finishLesson } from "./finish.js";
import { ensureDaily, dailyStatus, recordDaily, finishDaily, finishedItems } from "./daily.js";
import { createPersist } from "./persist.js";
import { readResume, writeResume, clearResume } from "./resume.js";
import { createLessonData, chaptersForConcepts } from "./lessondata.js";
import { advancedIds } from "./advanced.js";
import { loadDevChapters } from "./lessondev.js";
import { createReportData } from "./reportdata.js";
import { setReportIndex, reportIndexOf } from "./workshop/state.js";
import { loadDevReports } from "./reportdev.js";
import { createSound } from "./sound.js";
import { applyTheme, watchSystem } from "./theme.js";
import { SqlRun } from "./sqlrun.js";
import MARKET_SQL from "../data/market.sql";   // esbuild가 글자로 묶음(build.py·tools/dev.py: loader .sql=text)
import { toast, applyLayout } from "./ui/dom.js";
import { statusBar } from "./ui/nav.js";
import { installHintKind, installSheetKind, isAndroid, INSTALL_HINT_KEY } from "./install.js";
import { openInstallSheet } from "./ui/installsheet.js";
import * as splash from "./ui/splash.js";
import * as home from "./ui/home.js";
import * as lesson from "./ui/lesson.js";
import * as done from "./ui/done.js";
import * as badges from "./ui/badges.js";
import * as closet from "./ui/closet.js";
import * as settings from "./ui/settings.js";
import * as stall from "./ui/stall.js";
import * as tutorial from "./ui/tutorial.js";
import * as workshop from "./ui/workshop.js";
import * as report from "./ui/report.js";

export const VERSION = "v0.5.1";
const SCREENS = { splash, home, lesson, done, badges, closet, settings, stall, tutorial, workshop, report };

// ---- 저장소 (사파리 사생활 보호 모드 등에서 localStorage 접근이 막혀도 앱은 돈다) ----
function pickStorage() {
  try {
    const s = window.localStorage;
    s.getItem("dueogi-sql-probe");
    return s;
  } catch {
    const m = new Map();
    return { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)), removeItem: (k) => m.delete(k) };
  }
}
const storage = pickStorage();
// 영구 저장 요청(v0.6.2 나): 앱을 열 때 + 첫 진도 저장 뒤. 던지지 않음
const requestPersist = createPersist();

// 레슨 목록과 장 가져오기(v0.3 작업 1). 배포판: build.py가 넣은 목록·장 파일 이름표 → 장은 열 때 받음.
// 개발판: 둘 다 없음 → data/lessons/chN.js를 전부 import(lessondev.js, 배포판에서는 빈 모듈).
async function initLessonData() {
  if (window.DUEOGI_CHAPTER_FILES && window.DUEOGI_LESSON_INDEX) {
    return createLessonData({ index: window.DUEOGI_LESSON_INDEX, files: window.DUEOGI_CHAPTER_FILES, base: location.href });
  }
  return createLessonData({ modules: await loadDevChapters() });
}

// 분석 보고서 공방(v0.5): 배포판은 build.py가 넣은 파일 이름(window.DUEOGI_REPORTS_FILE) → 공방을 열 때 받음(서비스 작업자가 미리 받아 둠).
// 개발판은 data/reports.js를 import(reportdev.js, 배포판에서는 빈 모듈). 어느 쪽이든 check 함수는 빠진 모양
const reportData = createReportData({ file: window.DUEOGI_REPORTS_FILE || null, base: location.href, dev: loadDevReports });
// 보고서 색인(id·열리는 장·절 수·제목·의뢰인): 홈 카드·공방 목록·열림 판정에 쓴다. 배포판은 build.py가 넣은 window.DUEOGI_REPORT_INDEX,
// 개발판은 data/reports.js에서 만든다. 못 만들면 공방 카드를 그리지 않는다(앱은 그대로)
async function initReportIndex() {
  try {
    const idx = Array.isArray(window.DUEOGI_REPORT_INDEX) ? window.DUEOGI_REPORT_INDEX : reportIndexOf(await reportData.load());
    if (idx.length) setReportIndex(idx);
  } catch (e) { console.warn("report index", e); }
}

const app = {
  save: null, screen: null, params: null, modal: null,
  chapters: [], lessons: [],   // 레슨 목록(문제·카드 없음). 전체는 ctx.getLesson / getChapter. lessons는 본 과정만
  advanced: [],                // 심화 레슨 목록(v0.7, 선택 레슨)
  data: null,
  swChanged: false,      // 이 페이지를 다루던 서비스 작업자가 새 판으로 바뀜 → 장 파일 이름표가 옛것일 수 있음
  cleanup: null,
  greetOverride: null,   // 다음 홈 인사 한 번: "welcome_back" | "streak_broken"
  lastLine: {},          // 대사 상황별 직전 줄 번호
  storeFailedShown: false,
  dev: false,            // 개발자 모드(검수용, v0.3.2): 켜 있으면 저장·이어 하기를 따로 둔 칸에서 읽고 씀(src/devmode.js)
};

// SQL 실행기(설계 §4-4): 작업자 worker.js(sql.js를 묶어 넣음)가 sql-wasm.wasm(index.html 옆)을 받아 장터 데이터를 올린다.
// 앱을 열 때 미리 받기 시작하고, 조립 문제는 준비될 때까지 「실행」·「제출」을 막는다. 오프라인: sw.js가 wasm을 dueogi-engine-<판>에 둠
const sql = new SqlRun({ wasmURL: "sql-wasm.wasm", marketSql: MARKET_SQL });

const sound = createSound(() => app.save && app.save.settings && app.save.settings.sound !== false);

// ---- 날 넘김: 앱을 열 때, 다시 보일 때 ----
function dayStart() {
  const today = localDate();
  let s = app.save;
  const before = JSON.stringify(s);
  const r = rollDay(s, today);
  s = r.save;
  const away = daysSince(app.save.last_active_at);
  if (away != null && away >= 3) app.greetOverride = "welcome_back";
  else if (r.broke) app.greetOverride = "streak_broken";
  if (r.usedFreezes > 0) toast(`기록 보호권 ${r.usedFreezes}개로 연속 기록을 지켰어요.`);
  s = ensureQuests(s, today);
  s = ensureDaily(s, today, app.chapters);
  if (JSON.stringify(s) !== before) commit(s);
  else app.save = s;
}

// ---- 저장 ----
function commit(next) {
  next = markDev(next, app.dev);   // 지금 칸에 맞는 개발자 표시(가져오기 등으로 빠지거나 섞여 들어와도)
  app.save = next;
  const ok = storeSlot(storage, next, app.dev);
  if (!ok && !app.storeFailedShown) {
    app.storeFailedShown = true;
    toast("저장하지 못했어요. 브라우저 저장 공간이 꽉 찼거나 막혀 있어요. 설정에서 저장 내보내기를 해 두면 안전해요.", "warn");
  }
  if (ok) app.storeFailedShown = false;
  // 화면에 있는 상태 줄(연속 기록·엽전·XP)을 새 값으로
  const bar = document.querySelector("#app .status");
  if (bar) {
    const t = document.createElement("template");
    t.innerHTML = statusBar(next).trim();
    const fresh = t.content.firstElementChild;
    bar.replaceWith(fresh);
    applyLayout(fresh);
  }
  return ok;
}

// ---- 자리·크기(v0.3.3 CSP) ----
// 화면이 innerHTML로 다시 그린 부분(의상실 다시 그리기·창·알림 등)의 data-lay-*도 빠짐없이: 새로 붙은 요소마다 applyLayout.
// 관찰 콜백은 그리기 전에 돌아 막대가 한 번 꽉 찼다가 줄어드는 깜빡임이 없다
function watchLayout() {
  try {
    const mo = new MutationObserver((list) => {
      for (const m of list) for (const n of m.addedNodes) if (n.nodeType === 1) applyLayout(n);
    });
    mo.observe(document.body, { childList: true, subtree: true });
  } catch { /* 관찰을 못 하는 환경: show()·commit()의 직접 부르기만 */ }
}

// ---- 화면 전환 ----
function show(name, params = {}) {
  if (typeof app.cleanup === "function") { try { app.cleanup(); } catch (e) { console.error(e); } }
  app.cleanup = null;
  app.screen = name;
  app.params = params;
  const root = document.getElementById("app");
  root.innerHTML = "";
  root.dataset.screen = name;
  document.body.dataset.screen = name;
  window.scrollTo(0, 0);
  const out = SCREENS[name].render(root, ctx, params);
  if (typeof out === "function") app.cleanup = out;
  applyLayout(root);   // data-lay-* 자리·크기(CSP: style 속성 대신)
  const h = root.querySelector("h1, [data-autofocus]");
  if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
}

// ---- 레슨 길 ----
function lessonById(id) { return app.lessons.find((l) => l.id === id) || app.advanced.find((l) => l.id === id); }
// 레슨 상태는 curriculum.lessonStateOf 한 곳(본 과정 순서·심화·개발자 모드 isDev). 지금 레슨 계산(아래)은 본 과정 lessons만 본다
function lessonState(id) { return lessonStateOf(app.chapters, app.save, id); }
function currentLessonId() {
  const s = app.save;
  const cur = app.lessons.find((l) => l.id === s.current_lesson);
  if (cur && lessonState(cur.id) === "open") return cur.id;
  const next = app.lessons.find((l) => lessonState(l.id) === "open");
  return next ? next.id : (app.lessons.length ? app.lessons[app.lessons.length - 1].id : null);
}

function outfitShort() {
  const o = OUTFITS.find((x) => x.id === app.save.outfit);
  return o ? o.short : "";
}

/** 대사 고르기: 상황별 직전 줄을 따로 기억(C17) */
function say(situation, vars = {}) {
  const v = { name: app.save.settings.name, streak: app.save.streak.days || undefined, outfit: outfitShort(), ...vars };
  const r = pickLine(situation, v, Math.random, app.lastLine[situation] ?? null);
  app.lastLine[situation] = r.index;
  return r;
}

function finish(info) {
  const all = app.lessons;
  let nextLessonId = null, nextChapter = null;
  if (info.mode !== "review") {
    const doneSet = new Set([...app.save.completed_lessons, info.lesson.id]);
    const next = all.find((l) => !doneSet.has(l.id)) || all[all.length - 1];
    nextLessonId = next.id;
    nextChapter = next.chapter;
  }
  const firstEver = info.mode !== "review" && app.save.completed_lessons.length === 0;
  const { save, result } = finishLesson(app.save, { ...info, nextLessonId, nextChapter, advancedIds: advancedIds(app.chapters) }, new Date());
  commit(save);
  // 개발자 모드(검수용)의 첫 레슨은 학습자의 한 번뿐인 「홈 화면에 추가」 안내·저장 보존 요청을 쓰지 않는다(fix round 1)
  if (firstEver && !app.dev) {
    requestPersist();
    app.installHintPending = true;
  }
  return result;
}

// ---- 매일 도전 (v0.9) ----
/** 오늘 문제를 저장에 고정(필요할 때만 저장)하고 홈 카드 상태를 돌려준다 */
function daily() {
  const today = localDate();
  const next = ensureDaily(app.save, today, app.chapters);
  if (next !== app.save) commit(next);
  return dailyStatus(app.save, today, app.chapters);
}
/** 도전 화면이 문제를 하나 끝낼 때마다: 끝난 문제 번호(+건너뛴 문제)와 새 개념 점수를 바로 저장 */
function dailyStep(lesson, S) {
  const idx = finishedItems(S.flow).map((i) => lesson.items[i] && lesson.items[i].dailyIndex).filter(Number.isInteger);
  const marks = S.marks.slice(S.dailyMarked || 0);
  S.dailyMarked = S.marks.length;
  const next = recordDaily(app.save, lesson.date, [...idx, ...(lesson.skipped || [])], marks);
  if (JSON.stringify(next.daily) !== JSON.stringify(app.save.daily) || marks.length) commit(next);
}
function finishDailyChallenge(info) {
  const { save, result } = finishDaily(app.save, { ...info, advancedIds: advancedIds(app.chapters) }, new Date());
  commit(save);
  return result;
}

// ---- 홈 화면에 추가 안내 (표시 여부는 저장과 따로 둔 칸에) ----
function installShown() {
  try { return localStorage.getItem(INSTALL_HINT_KEY) === "1"; } catch { return false; }
}
function isStandalone() {
  try { return navigator.standalone === true || matchMedia("(display-mode: standalone)").matches; } catch { return false; }
}
// 크롬(안드로이드·PC)이 「설치할 수 있어요」 신호를 주면 받아 두었다가 「바로 설치하기」 단추로 띄운다(v0.3.1)
let installPrompt = null;
try {
  addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); installPrompt = e; });
  addEventListener("appinstalled", () => { installPrompt = null; });
} catch { /* 신호가 없는 브라우저(사파리 등) */ }
async function promptInstall() {
  const p = installPrompt;
  installPrompt = null; // 한 번 쓴 신호는 다시 못 씀
  if (!p) return;
  try { await p.prompt(); } catch { /* 사용자가 닫음 등 */ }
}
/** 설정 단추: 언제든 열기 — 기기에 맞는 안내(아이폰 사파리·안드로이드·앱 안 브라우저, 그 밖은 둘 다) */
function showInstallSheet(kind) {
  const ua = navigator.userAgent;
  const k = kind || installSheetKind({ ua, maxTouchPoints: navigator.maxTouchPoints });
  return openInstallSheet({ outfit: app.save.outfit, kind: k, android: isAndroid(ua), onPrompt: installPrompt ? promptInstall : null });
}
/** 첫 레슨 완료 화면이 끝난 뒤 한 번만 */
async function afterDone() {
  if (!app.installHintPending) return;
  app.installHintPending = false;
  const kind = installHintKind({ ua: navigator.userAgent, maxTouchPoints: navigator.maxTouchPoints, standalone: isStandalone(), shown: installShown() });
  if (!kind) return;
  try { localStorage.setItem(INSTALL_HINT_KEY, "1"); } catch { /* 못 남겨도 안내는 보임 */ }
  await showInstallSheet(kind);
}

// ---- 두억이의 가게 (v0.3) ----
/** 장 평가를 통과한 장 번호들(가게·칸·카드·의뢰 열림). 개발자 모드 저장이면 모든 장(v0.3.2) */
function stallPassed() { return stallPassedFor(app.save, app.chapters); }
/** 가게 상태 + 끝낸 의뢰의 XP를 한 번에 저장한다(재생 전). 의뢰 XP는 earnXp로: 하루 목표·연속 기록에 들어감(설계 S5) */
function stallCommit(nextStall, completed = []) {
  let s = { ...app.save, stall: nextStall };
  let milestone = null;
  for (const r of completed) {
    const e = earnXp(s, r.xp, localDate());
    s = e.save;
    if (e.milestone) milestone = e.milestone;
  }
  const ok = commit(s);
  return { ok, milestone };
}

// 하던 레슨 기록(v0.6.2 다): 본 저장과 따로 한 칸. 없는 레슨·24시간 지난 기록은 읽을 때 지운다
// 개발자 모드에서는 따로 둔 칸(keysFor(true).resume, v0.3.2)
const resume = {
  read: () => readResume(storage, { now: Date.now(), exists: (id) => !!lessonById(id), key: keysFor(app.dev).resume }),
  write: (rec) => writeResume(storage, rec, keysFor(app.dev).resume),
  clear: () => clearResume(storage, keysFor(app.dev).resume),
};

// ---- 개발자 모드 (검수용, v0.3.2) ----
// 모든 화면 맨 위 줄무늬 띠(index.html #dev-banner). 켜 있으면 html.dev-on → --sat에 띠 높이를 더해 화면이 띠 밑으로 내려감
function paintDev() {
  try {
    document.documentElement.classList.toggle("dev-on", app.dev);
    const b = document.getElementById("dev-banner");
    if (b) b.hidden = !app.dev;
  } catch { /* 화면 없음 */ }
}
/** 켜고 끄기: 깃발을 남기고 그 칸의 저장으로 바꾼 뒤 오늘에 맞춤. 학습 기록은 켜 있는 동안 읽지도 쓰지도 않는다 */
function setDev(on) {
  on = !!on;
  if (on === app.dev) return;
  const { save, readFailed } = setDevMode(storage, on);
  app.dev = on;
  app.save = save;
  app.storeFailedShown = false;
  app.greetOverride = null;
  if (readFailed) toast("저장을 읽지 못해 새로 시작해요. 이 브라우저의 저장 공간 설정을 확인해 주세요.", "warn");
  paintDev();
  if (app.lessons.length) resume.read();
  dayStart();
}

const ctx = {
  app, resume,
  afterDone, showInstallSheet,
  version: VERSION,
  get save() { return app.save; },
  get dev() { return app.dev; },
  setDev,
  commit, show, say, sound, toast, finish,
  daily, dailyStep, finishDaily: finishDailyChallenge,
  stallPassed, stallCommit,
  get chapters() { return app.chapters; },
  get lessons() { return app.lessons; },
  get advanced() { return app.advanced; },
  advancedIds: () => advancedIds(app.chapters),
  lessonById,
  getLesson: (id) => (app.data ? app.data.getLesson(id) : Promise.resolve(null)),
  getChapter: (n) => app.data.getChapter(n),
  chaptersForConcepts: (concepts) => chaptersForConcepts(app.chapters, concepts, app.save.completed_lessons),
  swChanged: () => app.swChanged,
  // 오프라인 준비(설정): 장 파일 + 보고서 파일(v0.5)이 모두 저장본에 있어야 준비 완료
  get chapterFiles() { return [...(app.data ? app.data.fileList() : []), ...reportData.fileList()]; },
  loadReports: () => reportData.load(),
  lessonState, currentLessonId,
  today: () => localDate(),
  sql,   // SqlRun: 설명 카드·보기 표·카드 조립·매일 도전 틀이 함께 씀
  dayStart,
  takeGreeting() { const g = app.greetOverride; app.greetOverride = null; return g; },
  // 없어진 의상 값으로 돌려준 엽전 안내(판정 C42): 처음 한 번만. 깃발을 내린 저장을 바로 남긴다
  takeNotice() {
    const r = takeRefundNotice(app.save);
    if (!r.yeopjeon) return null;
    commit(r.save);
    return { text: refundNoticeText(r.yeopjeon), face: "wink", situation: "refund" };
  },
  migrate,
};

async function boot() {
  const root = document.getElementById("app");
  // v0.3.4 밤의 장터: 머리 스크립트가 이미 정했지만 theme-color까지 한 번 더 맞추고, 「시스템 따라가기」면 휴대폰 설정 변화를 따라감
  applyTheme();
  watchSystem();
  app.dev = readDevFlag(storage);
  paintDev();
  const { save, readFailed } = loadSlot(storage, app.dev);
  app.save = save;
  if (readFailed) toast("저장을 읽지 못해 새로 시작해요. 이 브라우저의 저장 공간 설정을 확인해 주세요.", "warn");
  requestPersist();
  try {
    // 처음 설치(작업자 없음 → 생김)는 새 판이 아님. 다루던 작업자가 바뀔 때만
    const sw = navigator.serviceWorker;
    if (sw && sw.controller) sw.addEventListener("controllerchange", () => { app.swChanged = true; });
  } catch { /* 지원 안 함 */ }
  try {
    app.data = await initLessonData();
    app.chapters = app.data.index;
  } catch (e) {
    console.error(e);
    app.chapters = [];
  }
  await initReportIndex();
  app.lessons = app.chapters.flatMap((c) => c.lessons);
  app.advanced = app.chapters.flatMap((c) => c.advanced || []);
  if (app.lessons.length) resume.read();   // 낡은 기록 치우기(레슨 목록을 못 받았으면 건드리지 않음)
  dayStart();
  sql.preload().catch(() => {});   // 실패해도 조립 문제의 「다시 시도」나 다음 실행에서 다시 받는다
  show("splash");
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState !== "visible") return;
    const before = app.save.quests.date + "|" + app.save.streak.lastGoalDate;
    dayStart();
    const after = app.save.quests.date + "|" + app.save.streak.lastGoalDate;
    if (app.screen === "home" && (before !== after || app.greetOverride)) show("home");
  });
  watchLayout();
  root.removeAttribute("aria-busy");
  // 시험 도구가 상태를 볼 수 있게
  window.__dueogi = { app, ctx };
}

boot().catch((e) => {
  console.error(e);
  const root = document.getElementById("app");
  if (root) root.innerHTML = `<p class="fatal">앱을 시작하지 못했어요. 새로고침해 주세요.</p>`;
});
