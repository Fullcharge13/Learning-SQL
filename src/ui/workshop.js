// 분석 보고서 공방 화면 (v0.5 작업 3, 설계 §3): 보고서 목록(잠김·열림·진행 n/m절·완성) + 「보고서 책장」.
// 홈 카드(workshopCardHTML)도 여기서 만든다. 화면 안에는 탭 줄이 없고 「<」는 홈으로.
// 이 화면을 그리면 열린 보고서를 「봤음」으로 적어 홈 카드의 새 소식 점을 끈다(markWorkshopSeen).
import { reportIndex, reportStates, workshopNews, markWorkshopSeen } from "../workshop/state.js";
import { FACES } from "../say.js";
import { esc, icon, dueogiSays, toast } from "./dom.js";

export const FIRST_NEED = 5;
export const LOCKED_LINE = "5장을 끝내면 첫 보고서 의뢰가 와요";
const entryOf = (id) => reportIndex().find((e) => e.id === id) || null;

/** 홈 카드(매일 도전 아래). 색인이 없으면 그리지 않음 */
export function workshopCardHTML(ctx) {
  if (!reportIndex().length) return "";
  const passed = ctx.stallPassed();
  const st = reportStates(ctx.save, passed);
  const opened = st.filter((r) => r.state !== "locked").length;
  if (!opened) {
    return `<section class="panel workshop-card locked" aria-labelledby="ws-card-title">
      <span class="ws-card-ic" aria-hidden="true">${icon("lock")}</span>
      <div class="ws-card-text"><h2 id="ws-card-title">보고서 공방</h2><p>${esc(LOCKED_LINE)}</p></div>
    </section>`;
  }
  const done = st.filter((r) => r.state === "done").length;
  const news = workshopNews(ctx.save, passed);
  return `<section class="panel workshop-card" aria-labelledby="ws-card-title">
    <span class="ws-card-ic" aria-hidden="true">${icon("book")}</span>
    <div class="ws-card-text">
      <h2 id="ws-card-title">보고서 공방${news ? `<span class="ws-dot" role="img" aria-label="새 의뢰">새 의뢰</span>` : ""}</h2>
      <p>의뢰 ${opened}편 · 완성 ${done}편</p>
    </div>
    <button class="btn sun ws-go" id="workshop"${news ? ' aria-describedby="ws-card-title"' : ""}>${icon("play")}<span>공방 가기</span></button>
  </section>`;
}

const STATE_KO = { locked: "잠김", open: "새 의뢰", doing: "진행 중", done: "완성" };

function itemHTML(e, r) {
  const meta = `${esc(e.shop)} ${esc(e.client)}`;
  if (r.state === "locked") {
    return `<li class="ws-item locked">
      <span class="ws-ic" aria-hidden="true">${icon("lock")}</span>
      <div class="ws-main"><h3>${esc(e.title)}</h3><p class="ws-meta">${meta}</p><p class="ws-need">${esc(`${e.need}장을 끝내면 열려요`)}</p></div>
    </li>`;
  }
  const label = r.state === "done" ? "다시 보기" : r.state === "doing" ? "이어서" : "시작";
  const prog = r.state === "done" ? `${r.total}/${r.total}절 · 완성` : r.state === "doing" ? `${Math.min(r.step, r.total)}/${r.total}절` : `${r.total}절 · 새 의뢰`;
  return `<li class="ws-item ${r.state}">
    <span class="ws-ic" aria-hidden="true">${icon(r.state === "done" ? "check" : "book")}</span>
    <div class="ws-main"><h3>${esc(e.title)}</h3><p class="ws-meta">${meta}</p><p class="ws-prog">${esc(prog)}</p></div>
    <button class="btn ${r.state === "done" ? "ghost" : "primary"} small ws-open" data-report="${esc(e.id)}"
      aria-label="${esc(`${e.title} ${STATE_KO[r.state]}, ${label}`)}">${esc(label)}</button>
  </li>`;
}

export function render(root, ctx, params = {}) {
  const passed = ctx.stallPassed();
  // 열린 보고서를 봤음으로(점 끄기). 바뀐 것이 있을 때만 저장
  const seen = markWorkshopSeen(ctx.save, passed);
  if (seen !== ctx.save) ctx.commit(seen);
  const index = reportIndex();
  const st = reportStates(ctx.save, passed);
  const list = st.filter((r) => r.state !== "done");
  const shelf = st.filter((r) => r.state === "done");
  const opened = st.some((r) => r.state !== "locked");
  const line = opened
    ? (shelf.length === index.length ? "보고서 다섯 편을 모두 완성했어요! 책장에서 언제든 다시 펼쳐 봐요." : "장터 사람들이 분석을 맡겼어요. 카드로 SQL을 조립해 보고서를 채워요!")
    : LOCKED_LINE;
  const focus = params && typeof params.shelf === "string" ? params.shelf : null;
  root.innerHTML = `<div class="screen workshop">
    <header class="stall-top ws-top">
      <button class="icon-btn" id="ws-close" aria-label="공방 닫고 학습 길로">${icon("back")}</button>
      <h1 class="stall-title">보고서 공방</h1>
      <span class="ws-count">${esc(`완성 ${shelf.length}/${index.length}`)}</span>
    </header>
    <main class="ws-body">
      ${dueogiSays({ outfit: ctx.save.outfit, face: FACES.home, text: line, size: 72, cls: "small" })}
      ${list.length ? `<section class="panel ws-list" aria-labelledby="ws-list-title">
        <h2 id="ws-list-title">의뢰</h2>
        <ul class="ws-items">${list.map((r) => itemHTML(index.find((e) => e.id === r.id), r)).join("")}</ul>
      </section>` : ""}
      <section class="panel ws-shelf" aria-labelledby="ws-shelf-title">
        <h2 id="ws-shelf-title">${icon("book")}보고서 책장</h2>
        ${shelf.length
          ? `<ul class="ws-items">${shelf.map((r) => itemHTML(index.find((e) => e.id === r.id), r)).join("")}</ul>`
          : `<p class="muted">완성한 보고서가 여기 꽂혀요.</p>`}
      </section>
    </main>
  </div>`;
  root.querySelector("#ws-close").addEventListener("click", () => ctx.show("home"));
  root.querySelectorAll("[data-report]").forEach((b) => b.addEventListener("click", () => {
    const id = b.dataset.report;
    const s = reportStates(ctx.save, ctx.stallPassed()).find((r) => r.id === id);
    if (!s || s.state === "locked") { const e = entryOf(id); toast(e ? `${e.need}장을 끝내면 열려요` : "아직 열리지 않았어요"); return; }
    ctx.show("report", { id });
  }));
  if (focus) {
    const b = root.querySelector(`.ws-shelf [data-report="${CSS.escape(focus)}"]`);
    if (b) { try { b.closest(".ws-item").scrollIntoView({ block: "center" }); } catch { /* 옛 브라우저 */ } }
  }
  return undefined;
}
