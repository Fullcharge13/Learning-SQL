#!/usr/bin/env node
// 분석 보고서 공방 검사기 (v0.5 작업 1, 설계 docs/specs/2026-11-18-분석-보고서-공방-설계.md §5).
//
//   node tests/reports.js            data/reports.js의 보고서를 모두 검사
//   node tests/reports.js --file F   다른 보고서 파일(export const REPORTS)
//   → 보고서마다 「R1: OK (절 3)」 또는 문제점 목록. 문제점이 하나라도 있으면 끝 상태 1.
//
// 절마다 조립 문제는 레슨 점검기(tests/content.js)의 build 규칙을 그대로 쓴다(checkBuildItems):
//   정답 실행·하나 빼기(drop-one, 남는 카드)·바꿔 넣기(swap-extra, 여러 저장 순서 v0.4)·더미 12장(bank-size)·
//   동점 순서(stable-order, R13)·낱말은 need장까지(grammar)·조회 전용(readonly·engine-guard).
//   need가 5장 이하인 보고서는 심화 1~5장처럼 판정 R51 구절 카드(1~3토큰)를 쓴다.
// 그 위에 보고서 규칙:
//   show    "bars"면 두 열(글자, 숫자), 1~12행, 첫 열은 빈칸 없는 글자, 둘째 열은 수(빈칸 NULL 허용)
//           "number"면 1행 1열. "table"은 레슨 build 한도(1~50행)
//           화면에 보이는 차례가 저장 순서에 따라 바뀌지 않음(rev·pragma 데이터베이스에서도 차례까지 같은 결과)
//   conclude 결론 보기 2~3개, answer가 범위 안, 절의 check(rows)가 정답 결과에서 참(저장 순서를 바꾼 판에서도)
//   shape   id R1, R2 … 차례, need는 1~17이고 늘어남, 의뢰인은 shops.owner에 있는 그 가게 주인, 절 3~4개, 글 길이
import { existsSync } from "node:fs";
import { resolve, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { openEngine, checkBuildItems, width } from "./content.js";
import { cardsToSql } from "../src/grade.js";

const ROOT = fileURLToPath(new URL("../", import.meta.url));

export const REPORT_RULES = ["shape", "show", "conclude", "answer-runs", "drop-one", "swap-extra", "bank-size",
  "stable-order", "grammar", "readonly", "engine-guard"];

export const SHOWS = ["table", "bars", "number"];
export const SECTIONS_RANGE = [3, 4];
export const BARS_MAX_ROWS = 12;
export const OPTIONS_RANGE = [2, 3];
const PHRASE_UPTO = 5;   // need가 이 장 이하면 R51 구절 카드
const TITLE_MAX = 16, NAME_MAX = 12, SAY_MAX = 140, GOAL_MAX = 80, Q_MAX = 80, OPT_MAX = 40, WHY_MAX = 160;
const OPT_COLS = 31;     // 결론 보기 한 줄 폭(레슨 .opt와 같은 한도)
const HANGUL = /[가-힣]/;
const REPORT_KEYS = new Set(["id", "need", "client", "shop", "title", "intro", "finale", "sections"]);
const SECTION_KEYS = new Set(["goal", "say", "show", "build", "conclude", "check"]);
const BUILD_KEYS = new Set(["id", "cards", "extra", "tables", "hints", "need", "allowEmpty"]);
const CONCLUDE_KEYS = new Set(["q", "options", "answer", "why"]);

/**
 * @param reports  REPORTS 목록
 * @param engine   openEngine()의 실행기
 * @returns Issue[] = [{ where, rule, msg }]
 */
export function checkReports(reports, engine) {
  const issues = [];
  const add = (where, rule, msg) => issues.push({ where, rule, msg });
  if (!Array.isArray(reports) || !reports.length) { add("REPORTS", "shape", "REPORTS는 보고서 목록 [...]"); return issues; }
  const owners = engine.run("SELECT name, owner FROM shops");
  const ownerOf = new Map(owners.error ? [] : owners.rows.map(([name, owner]) => [owner, name]));
  const buildIds = new Set();
  let prevNeed = 0;
  reports.forEach((r, k) => {
    const rid = r && typeof r.id === "string" ? r.id : `#${k + 1}`;
    try {
      checkReport(r, rid, k);
    } catch (e) {
      add(rid, "shape", `형식이 잘못되어 검사를 마치지 못함(${e && e.name}: ${e && e.message})`);
    }
  });
  return issues;

  function text(where, value, limit, { single = true } = {}) {
    if (typeof value !== "string" || !value.trim()) { add(where, "shape", "글이 비어 있음"); return; }
    if (single && value.includes("\n")) add(where, "shape", "한 줄이어야 함");
    if ([...value].length > limit) add(where, "shape", `너무 김(${[...value].length}자 > ${limit}자)`);
    if (!HANGUL.test(value)) add(where, "shape", `한국어 문장이 아님: ${JSON.stringify(value)}`);
    if (value.includes("TODO") || value.trim() === "…") add(where, "shape", "임시 글이 남아 있음");
  }

  function checkReport(r, rid, k) {
    if (!r || typeof r !== "object") { add(rid, "shape", "보고서가 객체가 아님"); return; }
    for (const key of Object.keys(r)) if (!REPORT_KEYS.has(key)) add(`${rid} ${key}`, "shape", `모르는 칸 ${key}`);
    if (r.id !== `R${k + 1}`) add(`${rid} id`, "shape", `id는 R${k + 1}이어야 함(파일 안 차례, 학습자 저장에 남음)`);
    if (!Number.isInteger(r.need) || r.need < 1 || r.need > 17) add(`${rid} need`, "shape", "need는 1~17 장 번호");
    else {
      if (r.need <= prevNeed) add(`${rid} need`, "shape", `need는 앞 보고서(${prevNeed}장)보다 뒤 장이어야 함(지금 ${r.need}장)`);
      prevNeed = r.need;
    }
    text(`${rid} title`, r.title, TITLE_MAX);
    text(`${rid} client`, r.client, NAME_MAX);
    text(`${rid} shop`, r.shop, NAME_MAX);
    if (typeof r.client === "string" && ownerOf.get(r.client) !== r.shop) {
      add(`${rid} client`, "shape", `의뢰인 ${JSON.stringify(r.client)}·가게 ${JSON.stringify(r.shop)}가 shops.owner·shops.name의 한 줄과 맞지 않음`);
    }
    text(`${rid} intro`, r.intro, SAY_MAX, { single: false });
    text(`${rid} finale`, r.finale, SAY_MAX, { single: false });
    const sections = Array.isArray(r.sections) ? r.sections : null;
    if (!sections || sections.length < SECTIONS_RANGE[0] || sections.length > SECTIONS_RANGE[1]) {
      add(`${rid} sections`, "shape", `절은 ${SECTIONS_RANGE[0]}~${SECTIONS_RANGE[1]}개(지금 ${sections ? sections.length : "목록 아님"})`);
    }
    (sections || []).forEach((s, i) => checkSection(r, s, `${rid} ${i + 1}절`, i));
  }

  function checkSection(r, s, w, i) {
    if (!s || typeof s !== "object") { add(w, "shape", "절이 객체가 아님"); return; }
    for (const key of Object.keys(s)) if (!SECTION_KEYS.has(key)) add(`${w} ${key}`, "shape", `모르는 칸 ${key}`);
    text(`${w} goal`, s.goal, GOAL_MAX);
    text(`${w} say`, s.say, SAY_MAX, { single: false });
    if (!SHOWS.includes(s.show)) add(`${w} show`, "shape", `show는 ${SHOWS.join(" · ")} 중 하나(지금 ${JSON.stringify(s.show)})`);
    const ok = checkConcludeShape(s.conclude, `${w} 결론`);
    if (typeof s.check !== "function") add(`${w} check`, "conclude", "check(rows) 함수가 없음 — 결론 정답을 실제 결과로 확인할 수 없음");

    const b = s.build;
    if (!b || typeof b !== "object") { add(`${w} build`, "shape", "build가 없음"); return; }
    for (const key of Object.keys(b)) if (!BUILD_KEYS.has(key)) add(`${w} build ${key}`, "shape", `모르는 칸 ${key}`);
    const wantId = new RegExp(`^${r.id}-${i + 1}[a-z]?$`);
    if (typeof b.id !== "string" || !wantId.test(b.id)) add(`${w} build id`, "shape", `build.id는 ${r.id}-${i + 1}(섞는 씨앗, 섞인 차례가 정답 차례면 끝에 a~z를 붙임)`);
    else if (buildIds.has(b.id)) add(`${w} build id`, "shape", `build.id ${b.id}가 겹침`);
    else buildIds.add(b.id);
    if (!Array.isArray(b.hints) || b.hints.length !== 2) add(`${w} build hints`, "shape", "힌트는 정확히 2개");
    if (!Array.isArray(b.tables) || !b.tables.length) add(`${w} build tables`, "shape", "tables(쓸 표 보기)가 필요함");

    const before = issues.length;
    const item = { type: "build", q: s.goal, ...b };
    if (Number.isInteger(r.need)) issues.push(...checkBuildItems([{ item, where: w }], r.need, engine, { phraseCards: r.need <= PHRASE_UPTO }));
    if (issues.slice(before).some((x) => x.rule === "answer-runs" || x.rule === "engine-guard")) return;
    const cards = Array.isArray(b.cards) ? b.cards : [];
    if (!cards.length) return;
    const sql = cardsToSql(cards);
    const res = engine.run(sql);
    if (res.error) return;   // answer-runs가 알림

    // show: 화면에 들어갈 모양
    const nc = res.columns.length, nr = res.rows.length;
    if (s.show === "bars") {
      if (nc !== 2) add(w, "show", `막대(bars)는 두 열(이름 글자, 숫자)이어야 함(지금 ${nc}열)`);
      else {
        if (res.rows.some((row) => typeof row[0] !== "string" || !row[0].trim())) add(w, "show", "막대(bars)의 첫 열은 빈칸 없는 글자(막대 이름)여야 함");
        if (res.rows.some((row) => row[1] !== null && typeof row[1] !== "number")) add(w, "show", "막대(bars)의 둘째 열은 숫자(빈칸 NULL은 0 길이)여야 함");
      }
      if (nr < 1 || nr > BARS_MAX_ROWS) add(w, "show", `막대(bars)는 1~${BARS_MAX_ROWS}행(지금 ${nr}행)`);
    } else if (s.show === "number") {
      if (nc !== 1 || nr !== 1) add(w, "show", `큰 숫자(number)는 1행 1열이어야 함(지금 ${nr}행 ${nc}열)`);
    }

    // 화면 차례: 저장 순서를 바꿔도 같은 차례(막대·표의 위아래가 기기마다 흔들리지 않게)
    for (const db of ["rev", "pragma"]) {
      const o = engine.run(sql, { db });
      if (o.error) break;
      if (JSON.stringify(o.columns) !== JSON.stringify(res.columns) || JSON.stringify(o.rows) !== JSON.stringify(res.rows)) {
        add(w, "stable-order", `화면에 보이는 행 차례가 저장 순서에 따라 바뀜(${db}) — ORDER BY로 차례를 정함`);
        break;
      }
    }

    // 결론: check(rows)가 정답 결과에서 참이어야 함(저장 순서를 바꾼 판에서도)
    if (ok && typeof s.check === "function") {
      for (const db of ["main", "rev", "pragma"]) {
        const got = db === "main" ? res : engine.run(sql, { db });
        if (got.error) continue;
        let v;
        try { v = s.check(got.rows.map((row) => row.slice())); } catch (e) {
          add(`${w} check`, "conclude", `check(rows)가 오류를 냄(${db}): ${e && e.message}`);
          break;
        }
        if (v !== true) {
          add(`${w} check`, "conclude", `정답 결과로 돌린 check(rows)가 참이 아님(${db}) — 결론 정답 ${JSON.stringify(s.conclude.options[s.conclude.answer])}이 실제 결과와 맞는지 다시 봄`);
          break;
        }
      }
    }
  }

  /** 결론 모양. 정답 범위까지 맞으면 true */
  function checkConcludeShape(c, w) {
    if (!c || typeof c !== "object") { add(w, "conclude", "conclude(한 줄 결론)가 없음"); return false; }
    for (const key of Object.keys(c)) if (!CONCLUDE_KEYS.has(key)) add(`${w} ${key}`, "shape", `모르는 칸 ${key}`);
    text(`${w} q`, c.q, Q_MAX);
    text(`${w} why`, c.why, WHY_MAX, { single: false });
    const opts = Array.isArray(c.options) ? c.options : [];
    if (opts.length < OPTIONS_RANGE[0] || opts.length > OPTIONS_RANGE[1]) { add(w, "conclude", `결론 보기는 ${OPTIONS_RANGE[0]}~${OPTIONS_RANGE[1]}개(지금 ${opts.length}개)`); return false; }
    opts.forEach((o, k) => {
      text(`${w} options[${k}]`, o, OPT_MAX);
      if (typeof o === "string" && width(o) > OPT_COLS * 2) add(`${w} options[${k}]`, "shape", `보기가 두 줄을 넘음(${width(o)}칸)`);
    });
    if (new Set(opts).size !== opts.length) add(w, "conclude", "같은 결론 보기가 두 번 있음");
    if (!Number.isInteger(c.answer) || c.answer < 0 || c.answer >= opts.length) { add(w, "conclude", `answer가 보기 범위 밖(0~${opts.length - 1})`); return false; }
    return true;
  }
}

// ── 명령줄 ────────────────────────────────────────────────────────────
export async function main(argv) {
  let file = join(ROOT, "data", "reports.js");
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--file" && argv[i + 1]) { file = resolve(argv[++i]); continue; }
    console.error(`unknown option ${argv[i]}`);
    return 2;
  }
  if (!existsSync(file)) { console.error(`no file ${file}`); return 2; }
  const t0 = Date.now();
  const { REPORTS } = await import(pathToFileURL(file).href);
  const engine = openEngine();
  let issues;
  try { issues = checkReports(REPORTS, engine); } finally { engine.close(); }
  const list = Array.isArray(REPORTS) ? REPORTS : [];
  for (const r of list) {
    const mine = issues.filter((i) => i.where === r.id || i.where.startsWith(`${r.id} `));
    const n = Array.isArray(r.sections) ? r.sections.length : 0;
    if (!mine.length) { console.log(`${r.id}: OK (${r.need}장, 절 ${n}, ${r.title})`); continue; }
    console.log(`${r.id}: 문제점 ${mine.length}개 (${r.need}장, 절 ${n})`);
    for (const i of mine) console.log(`  [${i.rule}] ${i.where}: ${i.msg}`);
  }
  const other = issues.filter((i) => !list.some((r) => i.where === r.id || i.where.startsWith(`${r.id} `)));
  for (const i of other) console.log(`  [${i.rule}] ${i.where}: ${i.msg}`);
  const s = engine.stats;
  console.log(`\n합계: 보고서 ${list.length}편, 절 ${list.reduce((n, r) => n + (Array.isArray(r.sections) ? r.sections.length : 0), 0)}개, 문제점 ${issues.length} · SQL ${s.queries}번 실행(캐시 ${s.cached}, 시간 초과 ${s.timeouts}) · ${((Date.now() - t0) / 1000).toFixed(1)}초`);
  return issues.length ? 1 : 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  main(process.argv.slice(2)).then((code) => { process.exitCode = code; });
}
