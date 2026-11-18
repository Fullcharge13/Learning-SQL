// 보고서 한 편 화면 (v0.5 작업 3, 설계 §3·W1·W5·W7·W10).
// 위: 보고서 종이(제목·의뢰인·지금까지 채운 절). 아래: 지금 절의 조립 칸(레슨 조립 화면 mountBuild를 그대로 씀).
// 흐름: 조립 통과 → markBuilt(저장) → 그 절 결과가 종이에 들어가고 「한 줄 결론」 고르기 → 맞으면 finishSection(XP 5, 「정답 보기」면 0)
//       → 다음 절. 마지막 절 → finishReport(XP 20) → 완성 창(의뢰인 한마디) → 공방의 책장.
// - 종이에 그리는 결과는 학습자의 결과가 아니라 **정답 SQL을 다시 돌린 결과**다(검토 메모: ORDER BY가 없는 정답은 judgeBuild가
//   행 차례를 보지 않으므로 학습자 결과의 차례로 그리면 막대·표 차례가 흔들릴 수 있음). 책장의 다시 보기도 같은 방법(W7, 읽기만).
// - 보고서 파일을 못 받으면 레슨 장 파일과 같이 안내: 새 판(404·새 서비스 작업자) → 새로 고치기, 그 밖 → 다시 시도.
// - 이어 하기: 조립 줄·힌트·제출 수를 save.workshop.open[id].draft에 저장(onState). 결론 차례(built)도 저장에 남아 새로 고쳐도 그 자리.
// - 두 번 누르기: pick이 저장의 지금 절과 결론 화면의 절을 견줘 지난 절이면 무시하고(화면), 상태 함수도 지금 절이 아닌 부름을 무시한다(XP 한 번).
// - 화면을 떠나면(cleanup) 조립 화면을 떼고(실행기 구독·눌림 묶음), 늦게 끝난 실행 결과는 버린다(v0.3.3 규칙).
import { reportIndex, reportStates, sectionState, saveDraft, markBuilt, finishSection, finishReport } from "../workshop/state.js";
import { cardsToSql } from "../grade.js";
import { FACES } from "../say.js";
import { BADGES } from "../../data/badges.js";
import { esc, escCode, icon, dueogiSays, toast, dialog, celebrate } from "./dom.js";
import { mountBuild } from "./build.js";
import { showHTML } from "./reportview.js";
import { STALE_LINE } from "./lesson.js";

const WAIT_MS = 300;
export const WRONG_LINE = "표를 다시 봐요. 숫자와 이름을 하나씩 짚어 볼까요?";
export const REPORT_OFFLINE_LINE = "보고서를 아직 받지 못했어요. 인터넷이 될 때 한 번 열어 주세요";
const SHOW_KO = { table: "표", bars: "막대그래프", number: "큰 숫자" };

export function render(root, ctx, params = {}) {
  const id = params && typeof params.id === "string" ? params.id : "";
  const entry = reportIndex().find((e) => e.id === id);
  const state0 = reportStates(ctx.save, ctx.stallPassed()).find((r) => r.id === id);
  if (!entry || !state0 || state0.state === "locked") {
    toast(entry ? `${entry.need}장을 끝내면 열려요` : "보고서를 찾지 못했어요");
    ctx.show("workshop");
    return undefined;
  }
  let alive = true;
  let report = null;
  let offBuild = null;
  let paintNo = 0;           // 그린 차례: 늦게 끝난 결과 넣기는 지금 그림에만
  const wrongPicked = new Set();
  const results = new Map(); // 절 번호 → 정답 실행 결과(같은 화면에서 다시 돌리지 않음)

  function dropBuild() {
    if (offBuild) { try { offBuild(); } catch (e) { console.error(e); } offBuild = null; }
  }

  function header() {
    return `<header class="stall-top ws-top">
      <button class="icon-btn" id="rp-back" aria-label="보고서 닫고 공방으로">${icon("back")}</button>
      <h1 class="stall-title">${esc(entry.title)}</h1>
      <span class="ws-count" id="rp-count"></span>
    </header>`;
  }
  function bindBack() {
    const b = root.querySelector("#rp-back");
    if (b) b.addEventListener("click", () => ctx.show("workshop"));
  }

  // ---- 보고서 파일 받기 ----
  function waitView(kind) {
    const err = kind !== "wait";
    const text = kind === "stale" ? STALE_LINE : kind === "offline" ? REPORT_OFFLINE_LINE : "보고서를 펼치는 중이에요…";
    root.innerHTML = `<div class="screen report">${header()}
      <main class="ws-body report-wait" role="status" aria-live="polite" data-state="${err ? "error" : "wait"}"${err ? ` data-kind="${kind}"` : ""}>
        ${dueogiSays({ outfit: ctx.save.outfit, face: FACES.waiting, text, size: 80 })}
        ${err ? `<div class="btn-row"><button class="btn ghost" id="rp-home">공방으로</button><button class="btn primary" id="rp-retry">${kind === "stale" ? "새로 고치기" : "다시 시도"}</button></div>` : ""}
      </main></div>`;
    bindBack();
    const h = root.querySelector("#rp-home");
    if (h) h.addEventListener("click", () => ctx.show("workshop"));
    const r = root.querySelector("#rp-retry");
    if (r) r.addEventListener("click", () => { if (kind === "stale") location.reload(); else load(); });
  }
  function load() {
    const t = setTimeout(() => { if (alive && !report) waitView("wait"); }, WAIT_MS);
    ctx.loadReports().then((list) => {
      clearTimeout(t);
      if (!alive) return;
      report = (Array.isArray(list) ? list : []).find((r) => r && r.id === id) || null;
      if (!report) { waitView(ctx.swChanged && ctx.swChanged() ? "stale" : "offline"); return; }
      paint();
    }, (e) => {
      clearTimeout(t);
      if (!alive) return;
      console.warn("reports load", e);
      const stale = (e && e.stale) || (ctx.swChanged && ctx.swChanged());
      waitView(stale ? "stale" : "offline");
    });
  }

  // ---- 종이 ----
  const doneNow = () => reportStates(ctx.save, ctx.stallPassed()).find((r) => r.id === id).state === "done";
  function secHTML(sec, k, { concluded }) {
    const c = sec.conclude;
    return `<section class="rp-sec" data-k="${k}" aria-labelledby="rp-sec-${k}">
      <h2 id="rp-sec-${k}"><span class="rp-no">${k + 1}</span>${escCode(sec.goal)}</h2>
      <p class="rp-kind">${esc(SHOW_KO[sec.show] || "표")}</p>
      <div class="rp-result" data-res="${k}"><p class="muted">결과를 그리는 중…</p></div>
      ${concluded ? `<p class="rp-say">${escCode(sec.say)}</p>
        <p class="rp-conc">${icon("check")}<span>${escCode(c.options[c.answer])}</span></p>` : ""}
    </section>`;
  }

  async function fillResult(k, my) {
    const sec = report.sections[k];
    let r = results.get(k);
    if (!r) {
      r = await ctx.sql.run(cardsToSql(sec.build.cards));
      if (!r.error) results.set(k, r);
    }
    if (!alive || my !== paintNo) return;
    const box = root.querySelector(`[data-res="${k}"]`);
    if (!box) return;
    box.innerHTML = r.error
      ? `<div class="err-panel soft"><p>결과를 그리지 못했어요. 실행기가 준비되면 다시 펼쳐 주세요.</p>
          <button class="btn ghost small" data-refill="${k}">다시 그리기</button></div>`
      : showHTML(sec.show, r, { tables: sec.build.tables, sql: cardsToSql(sec.build.cards), label: `${k + 1}절 결과` });
    const again = box.querySelector("[data-refill]");
    if (again) again.addEventListener("click", () => fillResult(k, paintNo));
  }

  function paint() {
    if (!alive || !report) return;
    dropBuild();
    const my = ++paintNo;
    const total = report.sections.length;
    const readOnly = doneNow();
    const st = sectionState(ctx.save, id);
    // 모든 절을 끝냈는데 완성 전이면(완성 처리 중 앱이 닫힘 등) 지금 완성
    if (!readOnly && st.step >= total) { complete(); return; }
    const step = readOnly ? total : st.step;
    const showCur = !readOnly && st.built;
    const secs = report.sections.map((sec, k) => (k < step ? secHTML(sec, k, { concluded: true })
      : k === step && showCur ? secHTML(sec, k, { concluded: false }) : "")).join("");
    const left = readOnly ? "" : `<p class="rp-left muted">${esc(`${step + 1}절 / ${total}절`)}</p>`;
    root.innerHTML = `<div class="screen report${readOnly ? " read-only" : ""}">
      ${header()}
      <main class="ws-body">
        <article class="report-paper" aria-label="${esc(`${entry.title} 보고서`)}">
          <p class="rp-client">${esc(`의뢰: ${entry.shop} ${entry.client}`)}</p>
          <p class="rp-intro">${escCode(report.intro)}</p>
          ${secs}
          ${readOnly ? `<p class="rp-finale">${escCode(report.finale)}<span class="rp-sign">${esc(`— ${entry.client}`)}</span></p>` : ""}
        </article>
        ${readOnly ? `<button class="btn ghost wide" id="rp-shelf">${icon("book")}<span>책장으로</span></button>` : left}
        <section class="rp-work" id="rp-work"></section>
      </main>
    </div>`;
    bindBack();
    const cnt = root.querySelector("#rp-count");
    if (cnt) cnt.textContent = readOnly ? "완성" : `${Math.min(step + (showCur ? 1 : 0), total)}/${total}절`;
    const sh = root.querySelector("#rp-shelf");
    if (sh) sh.addEventListener("click", () => ctx.show("workshop", { shelf: id }));
    for (let k = 0; k < step + (showCur ? 1 : 0) && k < total; k++) fillResult(k, my);
    if (readOnly) return;
    const work = root.querySelector("#rp-work");
    if (showCur) concludeView(work, step);
    else buildView(work, step, st.draft);
  }

  // ---- 지금 절: 조립 ----
  function buildView(work, step, draft) {
    const sec = report.sections[step];
    const item = { type: "build", q: sec.goal, ...sec.build };
    work.innerHTML = `<div class="rp-build" id="rp-build"></div>`;
    offBuild = mountBuild(work.querySelector("#rp-build"), {
      item, seed: 0, sql: ctx.sql, outfit: ctx.save.outfit, init: draft, sound: ctx.sound,
      say: ctx.say, tag: `${step + 1}절 조립`,
      onState: (s) => { if (alive) ctx.commit(saveDraft(ctx.save, id, step, s)); },
      onHint: () => {},
      onWrong: () => {},
      onPass: ({ solutionSeen }) => {
        if (!alive) return;
        const next = markBuilt(ctx.save, id, step, { shown: !!solutionSeen });
        if (next !== ctx.save) ctx.commit(next);
        wrongPicked.clear();
        setTimeout(() => {
          if (!alive) return;
          paint();
          const sec2 = root.querySelector(`.rp-sec[data-k="${step}"]`);
          if (sec2) { try { sec2.scrollIntoView({ block: "start" }); } catch { /* 옛 브라우저 */ } }
        }, 600);
      },
    });
  }

  // ---- 지금 절: 한 줄 결론 ----
  function concludeView(work, step) {
    const c = report.sections[step].conclude;
    work.innerHTML = `<section class="panel rp-conclude" aria-labelledby="rp-q">
      <span class="tag">한 줄 결론</span>
      <h2 id="rp-q">${escCode(c.q)}</h2>
      <div class="rp-opts" role="group" aria-labelledby="rp-q">${c.options.map((o, i) => `<button class="opt rp-opt${wrongPicked.has(i) ? " wrong" : ""}"
        data-opt="${i}"${wrongPicked.has(i) ? ' disabled aria-disabled="true"' : ""}><span class="opt-text">${escCode(o)}</span></button>`).join("")}</div>
      <div class="rp-feedback" id="rp-feedback" aria-live="polite">${wrongPicked.size
        ? dueogiSays({ outfit: ctx.save.outfit, face: FACES.wrongAgain, text: WRONG_LINE, size: 56, cls: "small" }) : ""}</div>
    </section>`;
    work.querySelectorAll("[data-opt]").forEach((b) => b.addEventListener("click", () => pick(step, Number(b.dataset.opt))));
  }

  function pick(step, i) {
    if (!alive) return;
    const c = report.sections[step].conclude;
    const cur = sectionState(ctx.save, id);
    // 두 번 누르기 막기는 이 줄이 한다: pick은 동기 함수라 두 번째 누름은 첫 번째가 저장을 다음 절로 넘긴 뒤에 오고,
    // 저장의 지금 절이 이 결론 화면의 절과 다르면 아무것도 하지 않는다(상태 함수도 같은 검사로 XP를 한 번만 줌)
    if (cur.step !== step || !cur.built) return;
    if (i !== c.answer) {
      wrongPicked.add(i);
      try { ctx.sound.play("wrong"); } catch { /* 소리 없음 */ }
      concludeView(root.querySelector("#rp-work"), step);
      const f = root.querySelector("#rp-feedback");
      if (f) { try { f.scrollIntoView({ block: "nearest" }); } catch { /* 옛 브라우저 */ } }
      return;
    }
    {
      const r = finishSection(ctx.save, id, step, { shown: cur.shown }, new Date());
      if (r.save !== ctx.save) ctx.commit(r.save);
      try { ctx.sound.play("correct"); } catch { /* 소리 없음 */ }
      wrongPicked.clear();
      toast(r.xp ? `${step + 1}절 완성! XP +${r.xp}` : `${step + 1}절 완성!`, "", { ms: 2500 });
      if (r.milestone) celebrate({ outfit: ctx.save.outfit, milestone: r.milestone });
      if (step + 1 >= report.sections.length) { complete(); return; }
      paint();
      const next = root.querySelector("#rp-work");
      if (next) { try { next.scrollIntoView({ block: "start" }); } catch { /* 옛 브라우저 */ } }
    }
  }

  // ---- 완성 ----
  async function complete() {
    const r = finishReport(ctx.save, id, new Date());
    if (r.save !== ctx.save) ctx.commit(r.save);
    dropBuild();
    if (!alive) return;
    if (!r.xp && !doneNow()) { ctx.show("workshop"); return; }   // 완성할 수 없는 상태(다시 그리면 되풀이될 수 있어 공방으로)
    paintNo++;
    const badgeNames = r.badges.map((b) => (BADGES.find((x) => x.id === b) || { name: b }).name);
    const body = `<div class="rp-done">
        ${dueogiSays({ outfit: ctx.save.outfit, face: "cheer", text: `${entry.client} 님의 한마디예요.`, size: 72, cls: "small" })}
        <p class="rp-finale">${escCode(report.finale)}<span class="rp-sign">${esc(`— ${entry.shop} ${entry.client}`)}</span></p>
        ${r.xp ? `<p class="rp-xp">${icon("xp")}<b>XP +${esc(r.xp)}</b></p>` : ""}
        ${badgeNames.length ? `<p class="rp-badge">${icon("badge")}<span>${esc(`새 배지: ${badgeNames.join(", ")}`)}</span></p>` : ""}
      </div>`;
    try { ctx.sound.play("done"); } catch { /* 소리 없음 */ }
    await dialog({ title: `「${entry.title}」 완성!`, body, buttons: [{ label: "책장에 꽂기", value: true, kind: "primary" }], cls: "report-done" });
    if (r.milestone) await celebrate({ outfit: ctx.save.outfit, milestone: r.milestone });
    if (alive) ctx.show("workshop", { shelf: id });
  }

  load();
  return () => {
    alive = false;
    paintNo++;
    dropBuild();
  };
}
