// 분석 보고서 공방 데이터 (v0.5 작업 1, 설계 docs/specs/2026-11-18-분석-보고서-공방-설계.md §4·§5).
// - 보고서 검사기 tests/reports.js: 좋은 고정 보고서 하나는 문제점 0, 심어 둔 잘못마다 그 규칙이 나온다.
// - 따로 받는 파일 이름·정답 검사(check) 빼기·불러오기(src/reportdata.js).
// - 실제 data/reports.js도 문제점 0(node tests/reports.js와 같은 검사).
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { openEngine } from "../content.js";
import { checkReports, REPORT_RULES } from "../reports.js";
import { REPORTS } from "../../data/reports.js";
import { reportsFileName, REPORTS_FILE_RE, stripReports, createReportData } from "../../src/reportdata.js";

let engine;
before(() => { engine = openEngine(); });
after(() => { if (engine) engine.close(); });

const show = (issues) => issues.map((i) => `[${i.rule}] ${i.where}: ${i.msg}`).join("\n");

// 5장까지의 문법으로 만든 좋은 보고서(구절 카드는 판정 R51처럼 1~3토큰)
function good() {
  return {
    id: "R1", need: 5, client: "최보부", shop: "구름 잡화점", title: "시험 보고서",
    intro: "시험용 보고서예요. 장터 물건을 함께 살펴봐요.",
    finale: "시험 보고서가 완성됐어요. 고마워요!",
    sections: [
      {
        goal: "가장 비싼 물건 다섯 가지의 이름과 값을 비싼 차례로 보여 줘",
        say: "값이 같으면 물건 번호로 차례를 정해요.",
        show: "bars",
        build: {
          id: "R1-1", cards: ["SELECT", "name,", "price", "FROM", "items", "ORDER BY", "price DESC,", "item_id", "LIMIT 5"],
          extra: ["LIMIT 3", "price,"], tables: ["items"],
          hints: ["ORDER BY 뒤에 값이 큰 차례를 먼저 써요.", "LIMIT 5로 다섯 줄만 남겨요."],
        },
        conclude: { q: "막대에서 무엇을 알 수 있나요?", options: ["장승이 가장 비싸요", "금방망이가 가장 비싸요"], answer: 1, why: "금방망이가 400엽전으로 맨 위예요." },
        check: (rows) => rows[0][0] === "금방망이" && rows[0][1] === 400,
      },
      {
        goal: "가장 비싼 물건의 값 하나만 보여 줘",
        say: "맨 위 한 줄만 남기면 값 하나가 돼요.",
        show: "number",
        build: {
          id: "R1-2", cards: ["SELECT", "price", "FROM", "items", "ORDER BY", "price DESC", "LIMIT 1"],
          extra: ["LIMIT 2", "price ASC"], tables: ["items"],
          hints: ["값만 고르고 비싼 차례로 세워요.", "LIMIT 1이면 한 줄만 남아요."],
        },
        conclude: { q: "가장 비싼 값은?", options: ["400엽전", "350엽전", "320엽전"], answer: 0, why: "금방망이 400엽전이에요." },
        check: (rows) => rows[0][0] === 400,
      },
      {
        goal: "약재 가게의 이름과 주인을 가게 번호 차례로 보여 줘",
        say: "분류가 약재인 가게만 골라요.",
        show: "table",
        build: {
          id: "R1-3", cards: ["SELECT", "name,", "owner", "FROM", "shops", "WHERE", "category = '약재'", "ORDER BY", "shop_id"],
          extra: ["LIMIT 1", "owner,"], tables: ["shops"],
          hints: ["WHERE 뒤에 분류 조건을 써요.", "글자 값은 작은따옴표로 감싸요."],
        },
        conclude: { q: "약재 가게는 몇 곳인가요?", options: ["한 곳", "두 곳", "세 곳"], answer: 1, why: "산삼 약방과 달빛 약초방, 두 곳이에요." },
        check: (rows) => rows.length === 2,
      },
    ],
  };
}

const run = (reports) => checkReports(reports, engine);
function expectRule(mutate, rule, where = "") {
  const r = good();
  mutate(r);
  const issues = run([r]);
  assert.ok(issues.some((i) => i.rule === rule && `${i.where} ${i.msg}`.includes(where)),
    `${rule}${where ? ` @ ${where}` : ""} 문제점이 나와야 함. 나온 것:\n${show(issues) || "(없음)"}`);
  for (const i of issues) assert.ok(REPORT_RULES.includes(i.rule), `모르는 규칙 ${i.rule}`);
  return issues;
}

test("good fixture report has no issues", () => {
  const issues = run([good()]);
  assert.deepEqual(issues, [], show(issues));
});

test("answer that fails to run → answer-runs", () => {
  expectRule((r) => { r.sections[0].build.cards[1] = "nme,"; }, "answer-runs", "R1 1절");
});

test("word from a chapter after need → grammar", () => {
  expectRule((r) => {
    r.sections[1].build.cards = ["SELECT", "COUNT(*)", "FROM", "items"];
    r.sections[1].build.extra = ["SUM(price)", "MAX(price)"];
    r.sections[1].check = () => true;
  }, "grammar", "COUNT");
});

test("a card that can be dropped with the same result (남는 카드) → drop-one", () => {
  expectRule((r) => { r.sections[2].build.cards = ["SELECT", "DISTINCT", "name,", "owner", "FROM", "shops", "WHERE", "category = '약재'", "ORDER BY", "shop_id"]; }, "drop-one", "DISTINCT");
});

test("tie at the LIMIT boundary (동점) → stable-order", () => {
  expectRule((r) => {
    Object.assign(r.sections[0].build, { cards: ["SELECT", "name,", "price", "FROM", "items", "ORDER BY", "price", "LIMIT 5"], extra: ["LIMIT 3", "price DESC"] });
    r.sections[0].check = () => true;
  }, "stable-order", "R1 1절");
});

test("deck over 12 cards → bank-size", () => {
  expectRule((r) => { r.sections[0].build.extra = ["LIMIT 3", "price,", "LIMIT 4", "LIMIT 6"]; }, "bank-size");
});

test("bars must be two columns (text, number)", () => {
  expectRule((r) => {
    r.sections[0].build.cards = ["SELECT", "name,", "price,", "stock", "FROM", "items", "ORDER BY", "price DESC,", "item_id", "LIMIT 5"];
    r.sections[0].build.extra = ["LIMIT 3", "price"];
  }, "show", "두 열");
  expectRule((r) => {
    r.sections[0].build.cards = ["SELECT", "item_id,", "price", "FROM", "items", "ORDER BY", "price DESC,", "item_id", "LIMIT 5"];
    r.sections[0].check = () => true;
  }, "show", "글자");
});

test("bars with 13 rows or more → show", () => {
  expectRule((r) => {
    r.sections[0].build.cards = ["SELECT", "name,", "price", "FROM", "items", "ORDER BY", "price DESC,", "item_id", "LIMIT 13"];
  }, "show", "13행");
});

test("number must be 1 row × 1 column", () => {
  expectRule((r) => { r.sections[1].build.cards[6] = "LIMIT 2"; r.sections[1].build.extra = ["LIMIT 1", "price ASC"]; }, "show", "1행 1열");
});

test("check(rows) false or throwing → conclude", () => {
  expectRule((r) => { r.sections[2].check = () => false; }, "conclude", "R1 3절");
  expectRule((r) => { r.sections[2].check = (rows) => rows.nope.x; }, "conclude", "R1 3절");
  expectRule((r) => { delete r.sections[2].check; }, "conclude", "check");
});

test("conclude.answer out of range → conclude", () => {
  expectRule((r) => { r.sections[1].conclude.answer = 3; }, "conclude", "범위");
  expectRule((r) => { r.sections[1].conclude.options = ["400엽전"]; r.sections[1].conclude.answer = 0; }, "conclude", "2~3개");
});

test("client must be a shop owner of that shop", () => {
  expectRule((r) => { r.client = "두억이"; }, "shape", "shops.owner");
  expectRule((r) => { r.shop = "산삼 약방"; }, "shape", "shops.owner");
});

test("report ids, need order, section count and show kind", () => {
  expectRule((r) => { r.id = "X1"; }, "shape", "id");
  expectRule((r) => { r.sections = r.sections.slice(0, 2); }, "shape", "3~4");
  expectRule((r) => { r.sections[0].show = "pie"; }, "shape", "show");
  const a = good(), b = good();
  b.id = "R2"; b.need = 4;
  b.sections.forEach((s, k) => { s.build.id = `R2-${k + 1}`; });
  const issues = run([a, b]);
  assert.ok(issues.some((i) => i.rule === "shape" && /need/.test(i.msg)), show(issues));
});

test("data/reports.js: five reports R1~R5, no issues", () => {
  assert.deepEqual(REPORTS.map((r) => r.id), ["R1", "R2", "R3", "R4", "R5"]);
  assert.deepEqual(REPORTS.map((r) => r.need), [5, 8, 11, 14, 16]);
  const issues = run(REPORTS);
  assert.deepEqual(issues, [], show(issues));
});

// ---- 따로 받는 파일(src/reportdata.js) ----
test("reports file name: reports-<8 hex>.json", () => {
  assert.equal(reportsFileName("0123abcd"), "reports-0123abcd.json");
  assert.ok(REPORTS_FILE_RE.test("reports-0123abcd.json"));
  assert.ok(!REPORTS_FILE_RE.test("reports-0123abc.json"));
  assert.throws(() => reportsFileName("xyz"));
});

test("stripReports drops check functions and keeps the rest", () => {
  const out = stripReports([good()]);
  const text = JSON.stringify(out);
  assert.ok(!/"check"/.test(text));
  assert.equal(out[0].sections.length, 3);
  assert.deepEqual(out[0].sections[0].build.cards, good().sections[0].build.cards);
  assert.ok(out[0].sections.every((s) => !("check" in s)));
  assert.equal(typeof good().sections[0].check, "function", "원본은 그대로");
});

test("createReportData: split loads the file once, failures are not remembered", async () => {
  const body = stripReports([good()]);
  let calls = 0, fail = true;
  const fetchImpl = async (u) => {
    calls++;
    assert.equal(u, "https://x.test/app/reports-0123abcd.json");
    if (fail) { fail = false; throw new Error("offline"); }
    return { ok: true, status: 200, json: async () => body };
  };
  const rd = createReportData({ file: "reports-0123abcd.json", base: "https://x.test/app/", fetch: fetchImpl });
  assert.deepEqual(rd.fileList(), ["reports-0123abcd.json"]);
  await assert.rejects(rd.load());
  const [a, b] = await Promise.all([rd.load(), rd.load()]);
  assert.equal(a, b);
  assert.equal(a[0].id, "R1");
  assert.equal(calls, 2);
});

test("createReportData: HTTP error and bad shape reject; dev mode uses modules", async () => {
  const bad = createReportData({ file: "reports-0123abcd.json", fetch: async () => ({ ok: false, status: 404 }) });
  const err = await bad.load().then(() => null, (e) => e);
  assert.match(String(err && err.message), /404/);
  assert.equal(err.stale, true, "404 = 새 판(화면이 「새로 고치기」를 보임)");
  const net = await createReportData({ file: "reports-0123abcd.json", fetch: async () => { throw new Error("offline"); } }).load().then(() => null, (e) => e);
  assert.equal(net.stale, false, "네트워크 실패는 새 판이 아님(「다시 시도」)");
  const notList = createReportData({ file: "reports-0123abcd.json", fetch: async () => ({ ok: true, json: async () => ({}) }) });
  await assert.rejects(notList.load(), /array/);
  const dev = createReportData({ dev: async () => ({ REPORTS: [good()] }) });
  assert.deepEqual(dev.fileList(), []);
  const got = await dev.load();
  assert.equal(got[0].id, "R1");
  assert.ok(!("check" in got[0].sections[0]), "개발판도 check를 빼고 건넴(배포판과 같은 모양)");
});
