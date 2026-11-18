// 저장: localStorage 한 칸에 JSON 하나. 옛 저장은 migrate로 새 형식에 맞춘다.
// saveVer 1 (두억이와 SQL! v0.1). 리아 저장과는 칸 이름이 달라 섞이지 않는다(dueogi-).
import { OUTFITS } from "../data/outfits.js";
import { BADGES } from "../data/badges.js";
import { cleanSeenUpdates } from "./newcontent.js";
import { newDaily, cleanDaily } from "./daily.js";
import { cleanStall } from "./stall/state.js";
import { cleanWorkshop } from "./workshop/state.js";

export const SAVE_KEY = "dueogi-sql-save";
export const SAVE_VER = 1;
const LOG_CAP = 50;
const BROKEN_SLOTS = 5; // .broken 다음 .broken.1 ~ .broken.5
const BAD_KEYS = new Set(["__proto__", "constructor", "prototype"]);

export function newSave() {
  return {
    saveVer: SAVE_VER,
    current_chapter: 1, current_lesson: "1-1",
    completed_lessons: [],
    submission_logs: [],
    grading_results: {},
    weak_concepts: {},
    review_queue: [],
    last_active_at: null,
    xp: 0, yeopjeon: 0,
    streak: { days: 0, best: 0, lastGoalDate: null, todayDate: null, todayXp: 0 },
    freezes: 0,
    quests: { date: null, ids: [], progress: {}, done: [], chest: false },
    badges: [], outfits: ["basic"], outfit: "basic",
    stats: { lessons: 0, perfect: 0, hintfree: 0, fixed: 0, review_items: 0 },
    settings: { sound: true, dailyGoal: 20, name: "" },
    pending_refund: 0, // 없어진 의상 값으로 돌려준 엽전. 홈에서 한 번 알리고 0으로 (판정 C42). 지금은 돌려줄 일이 없어 늘 0
    seen_updates: {},  // v0.7.1 「새 내용」 점: { 레슨 id: 끝까지 다시 본 판 "v0.7.1" }. saveVer 그대로, 없으면 {}
    daily: newDaily(), // v0.9 매일 도전 { date, picks, done, streak, best, last_done_date }. saveVer 그대로, 없으면 기본값
    stall: null,       // v0.3 두억이의 가게. 없으면 null(처음 열 때 만듦), 있으면 cleanStall로 정리. saveVer 그대로
    tutorial: null,    // v0.3.3 첫 사용 튜토리얼 null(아직)|"done"|"skipped". saveVer 그대로, 없거나 이상하면 migrate의 기록 규칙
    workshop: null,    // v0.5 분석 보고서 공방 { v, open, done, seen }. 없으면 null, 있으면 cleanWorkshop으로 정리. saveVer 그대로
  };
}

const isPlainObject = (v) =>
  v !== null && typeof v === "object" && !Array.isArray(v) &&
  (Object.getPrototypeOf(v) === Object.prototype || Object.getPrototypeOf(v) === null);

// 위험한 키를 빼고 얕게 복사한다.
function safeCopy(obj) {
  const out = {};
  for (const key of Object.keys(obj)) if (!BAD_KEYS.has(key)) out[key] = obj[key];
  return out;
}

// 기본값의 종류에 맞는 옛 값만 받아들이고, 아니면 기본값을 쓴다.
function coerce(d, v) {
  if (d === null) return v;                                   // null 기본: 무엇이든 받음
  if (Array.isArray(d)) return Array.isArray(v) ? v : d;
  if (typeof d === "number") {
    if (typeof v === "number") return Number.isFinite(v) ? v : d;
    if (typeof v === "string" && v.trim() !== "") {
      const n = Number(v);
      return Number.isFinite(n) ? n : d;
    }
    return d;
  }
  if (typeof d === "boolean") return typeof v === "boolean" ? v : d;
  if (typeof d === "string") return typeof v === "string" ? v : d;
  if (isPlainObject(d)) {
    if (!isPlainObject(v)) return d;
    return Object.keys(d).length > 0 ? fill(d, v) : safeCopy(v);
  }
  return v;
}

// 기본값 위에 옛 값을 덮는다. 기본값에 없는 칸은 그대로 남긴다.
function fill(defaults, raw) {
  const out = { ...defaults };
  for (const key of Object.keys(raw)) {
    if (BAD_KEYS.has(key)) continue;
    out[key] = Object.hasOwn(defaults, key) ? coerce(defaults[key], raw[key]) : raw[key];
  }
  return out;
}

const MAX_FREEZES = 2;
const nonNegInt = (v) => Math.max(0, Math.floor(v));

// 값의 범위를 맞춘다(타입은 fill에서 이미 숫자로 맞춰져 있음).
function clampRanges(s) {
  s.freezes = Math.min(MAX_FREEZES, nonNegInt(s.freezes));
  s.xp = nonNegInt(s.xp);
  s.yeopjeon = nonNegInt(s.yeopjeon);
  s.pending_refund = nonNegInt(s.pending_refund);
  s.streak.days = nonNegInt(s.streak.days);
  s.streak.best = nonNegInt(s.streak.best);
  for (const k of Object.keys(s.stats)) {
    if (typeof s.stats[k] === "number") s.stats[k] = nonNegInt(s.stats[k]);
  }
  const wc = {};
  for (const [k, v] of Object.entries(s.weak_concepts)) {
    if (typeof v === "number" && Number.isFinite(v) && v >= 0) wc[k] = v;
  }
  s.weak_concepts = wc;
  s.seen_updates = cleanSeenUpdates(s.seen_updates);
  s.daily = cleanDaily(s.daily);
  s.stall = isPlainObject(s.stall) ? cleanStall(s.stall) : null;
  s.workshop = cleanWorkshop(s.workshop);
  return s;
}

const OUTFIT_ORDER = OUTFITS.map((o) => o.id);

// 가진 의상·입은 의상 정리.
// 결과: 의상 표 순서, 중복 없음, basic 항상 포함, 표에 없는 id(예: 리아 의상 id)는 버림. 입은 옷이 가진 옷이 아니면 basic.
function migrateOutfits(s) {
  const owned = new Set(["basic", ...s.outfits.filter((x) => typeof x === "string")]);
  s.outfits = OUTFIT_ORDER.filter((id) => owned.has(id));
  const worn = typeof s.outfit === "string" ? s.outfit : "basic";
  s.outfit = s.outfits.includes(worn) ? worn : "basic";
  return s;
}

// 배지 정리(작업 10): 리아 시절 이름 first_print는 first_query로, 배지 표에 없는 id(ch1~ch3 등)는 버린다.
// 결과는 배지 표 순서, 중복 없음 — 머리글의 n/16과 진열장이 같은 수를 보이고, 같은 배지를 다시 주지 않게.
const BADGE_ORDER = BADGES.map((b) => b.id);
const BADGE_RENAME = Object.freeze({ first_print: "first_query" });
function migrateBadges(s) {
  const have = new Set(s.badges.filter((x) => typeof x === "string").map((x) => (Object.hasOwn(BADGE_RENAME, x) ? BADGE_RENAME[x] : x)));
  s.badges = BADGE_ORDER.filter((id) => have.has(id));
  return s;
}

export function migrate(raw) {
  if (!isPlainObject(raw)) return newSave();
  const oldVer = raw.saveVer;
  const ver = typeof oldVer === "number" && Number.isFinite(oldVer) ? oldVer : 1; // saveVer 없음 = 첫 판(1)
  const s = clampRanges(fill(newSave(), structuredClone(raw)));
  // fill()은 모르는 칸을 남긴다. 그런데 bytes(리아와 파이썬!의 칸)가 남으면 checkImport가 이 앱의 내보내기를
  // 「다른 앱 저장」으로 막는다(개발 중 저장에 섞인 경우, 마지막 전체 검수). 두억이 저장에는 쓰지 않는 칸이라 버린다.
  delete s.bytes;
  migrateBadges(s);
  migrateOutfits(s);   // 리아 시절 saveVer 1→2 옷 옮기기·환불은 이 앱에 없다(처음부터 saveVer 1)
  // 튜토리얼(v0.3.3): "done"·"skipped"는 그대로. 그 밖(칸 없음·이상한 값)은 기록이 하나라도 있으면(레슨·XP·엽전·가게) 본 것으로 → 바로 홈
  if (s.tutorial !== "done" && s.tutorial !== "skipped") {
    s.tutorial = s.completed_lessons.length > 0 || s.xp > 0 || s.yeopjeon > 0 || s.stall !== null ? "done" : null;
  }
  s.saveVer = ver > SAVE_VER ? ver : SAVE_VER;
  return s;
}

// 「저장 가져오기」로 받을 수 있는 파일인지 (작업 16). 같은 주소의 리아와 파이썬! 저장은 칸 이름이 거의 같아(completed_lessons·xp·streak…)
// 두억이 표시를 따로 본다: 엽전(yeopjeon, 숫자)이 있고 리아의 bytes가 없어야 한다. saveVer는 없으면 1(migrate와 같음), 있으면 1 이상 정수.
// 끝낸 레슨 id는 SQL 레슨 모양(장 1~17, 레슨 1~5 또는 심화 A1~)이어야 한다. 돌려줌 { ok: true } 또는 { ok: false, reason, msg }
// IMPORT_MAX_CHAPTER와 레슨 번호 [1-5]는 커리큘럼(17장 × 5레슨)에 맞춘 값이다. 장·레슨이 늘면
// tests/unit/import.test.js 「import lesson-id range covers the real curriculum」가 실패해 여기를 고치게 한다.
export const IMPORT_MAX_CHAPTER = 17;
const LESSON_ID = /^([1-9]\d*)-([1-5]|A[1-9]\d*)$/;
const IMPORT_MSG = {
  shape: "두억이와 SQL! 저장 파일이 아니에요. 설정의 「저장 내보내기」로 만든 파일을 골라 주세요.",
  ria: "다른 앱의 저장 파일 같아요(진도는 앱마다 따로 저장돼요). 두억이와 SQL!의 「저장 내보내기」로 만든 파일을 골라 주세요.",
  newer: "더 새 판의 두억이와 SQL!에서 만든 저장이에요. 앱을 새로 고친 뒤 다시 가져와 주세요.",
  lessons: "저장 파일의 끝낸 레슨 목록이 두억이와 SQL! 레슨과 맞지 않아요. 「저장 내보내기」로 만든 파일인지 확인해 주세요.",
};
export function checkImport(raw) {
  const no = (reason) => ({ ok: false, reason, msg: IMPORT_MSG[reason] });
  if (!isPlainObject(raw)) return no("shape");
  if (Object.hasOwn(raw, "bytes")) return no("ria");
  if (!Object.hasOwn(raw, "yeopjeon")) return Object.hasOwn(raw, "completed_lessons") || Object.hasOwn(raw, "xp") ? no("ria") : no("shape");
  if (typeof raw.yeopjeon !== "number" || !Number.isFinite(raw.yeopjeon)) return no("shape");
  // saveVer가 없으면 migrate()처럼 첫 판(1)으로 본다(엽전 표시는 위에서 이미 확인). 있으면 1 이상 정수여야 한다.
  if (Object.hasOwn(raw, "saveVer")) {
    if (!Number.isInteger(raw.saveVer) || raw.saveVer < 1) return no("shape");
    if (raw.saveVer > SAVE_VER) return no("newer");
  }
  if (Object.hasOwn(raw, "completed_lessons")) {
    const ids = raw.completed_lessons;
    const okId = (id) => {
      const m = typeof id === "string" && LESSON_ID.exec(id);
      return !!m && Number(m[1]) <= IMPORT_MAX_CHAPTER;
    };
    if (!Array.isArray(ids) || !ids.every(okId)) return no("lessons");
  }
  return { ok: true };
}

// 환불 안내(판정 C42): 알릴 금액과 깃발을 내린(0) 새 저장. 알릴 것이 없으면 같은 저장을 그대로 돌려준다.
export function takeRefundNotice(save) {
  const yeopjeon = save && Number.isInteger(save.pending_refund) && save.pending_refund > 0 ? save.pending_refund : 0;
  return yeopjeon ? { save: { ...save, pending_refund: 0 }, yeopjeon } : { save, yeopjeon: 0 };
}
export const refundNoticeText = (n) => `없어진 옷 값 ${n}엽전을 돌려 드렸어요. 새 옷도 구경해 보세요!`;

// 깨진 원본을 남긴다. 이미 남긴 것은 덮지 않고 .broken.1 ~ .broken.5 중 빈 칸에 쓴다(모두 차면 .broken.5를 덮음).
// key: 그 저장 칸 이름(개발자 모드 저장은 그 칸 옆에 남겨 학습 기록 쪽 .broken을 건드리지 않음)
function keepBroken(storage, text, key = SAVE_KEY) {
  const keys = [key + ".broken"];
  for (let i = 1; i <= BROKEN_SLOTS; i++) keys.push(`${key}.broken.${i}`);
  try {
    const free = keys.find((k) => storage.getItem(k) === null);
    storage.setItem(free ?? keys[keys.length - 1], text);
  } catch { /* 남기지 못해도 새 저장으로 시작 */ }
}

// key: 저장 칸(기본 학습 기록. 개발자 모드 저장은 src/devmode.js가 자기 키를 넘김, v0.3.2)
export function loadEx(storage, key = SAVE_KEY) {
  let text;
  try {
    text = storage.getItem(key);
  } catch {
    return { save: newSave(), readFailed: true };
  }
  if (text === null || text === undefined) return { save: newSave(), readFailed: false };
  let raw;
  try {
    raw = JSON.parse(text);
  } catch {
    keepBroken(storage, text, key);
    return { save: newSave(), readFailed: false };
  }
  if (!isPlainObject(raw)) {
    keepBroken(storage, text, key);
    return { save: newSave(), readFailed: false };
  }
  return { save: migrate(raw), readFailed: false };
}

export function load(storage, key = SAVE_KEY) {
  return loadEx(storage, key).save;
}

export function store(storage, save, key = SAVE_KEY) {
  const logs = Array.isArray(save.submission_logs) ? save.submission_logs.slice(-LOG_CAP) : [];
  try {
    storage.setItem(key, JSON.stringify({ ...save, submission_logs: logs }));
    return true;
  } catch {
    return false;
  }
}
