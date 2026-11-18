// 분석 보고서 공방 데이터 불러오기 (v0.5 작업 1, 설계 W9).
//
// - 보고서 내용(data/reports.js의 REPORTS)은 장 파일처럼 따로 받는 파일 reports-<지문8자>.json이다(첫 HTML 크기 보호).
//   지문 = 파일 내용 sha256 앞 8자. 서비스 작업자(sw.js)가 설치 때 미리 받고, 이름이 바뀌지 않아 저장본 먼저로 준다.
// - 배포판: build.py가 window.DUEOGI_REPORTS_FILE(파일 이름)을 index.html에 넣는다 → createReportData({ file, base }).
// - 개발판(tools/dev.py): 그 값이 없다 → src/reportdev.js가 data/reports.js를 import(배포판에서는 빈 모듈).
// - 절마다 있는 check(rows)(결론 정답을 실제 결과로 확인하는 검사기용 함수)는 파일에 넣지 않는다(stripReports).
//   개발판도 같은 모양으로 건넨다.
// 이 파일은 데이터 파일을 import하지 않는다(build.py도 stripReports·reportsFileName을 쓴다).

export const REPORTS_FILE_RE = /^reports-([0-9a-f]{8})\.json$/;

/** 보고서 파일 이름: reports-0123abcd.json */
export function reportsFileName(hash8) {
  if (!/^[0-9a-f]{8}$/.test(String(hash8))) throw new Error("reports hash must be 8 hex chars: " + hash8);
  return `reports-${hash8}.json`;
}

/** 파일에 넣을 모양: 함수 칸(절의 check)을 뺀 깊은 복사. 원본은 그대로 */
export function stripReports(reports) {
  return JSON.parse(JSON.stringify(reports, (k, v) => (typeof v === "function" ? undefined : v)));
}

export class ReportLoadError extends Error {
  constructor(message, { stale = false, cause } = {}) {
    super(message);
    this.name = "ReportLoadError";
    this.stale = stale;
    if (cause) this.cause = cause;
  }
}

/**
 * @param o.file   배포판 파일 이름(window.DUEOGI_REPORTS_FILE). 없으면 개발판
 * @param o.base   파일 주소의 기준(보통 location.href)
 * @param o.fetch  fetch 대신(시험용)
 * @param o.dev    개발판: () => Promise<{ REPORTS }> (src/reportdev.js loadDevReports)
 * @returns {{ split: boolean, load(): Promise<Report[]>, fileList(): string[], isLoaded(): boolean }}
 */
export function createReportData({ file = null, base = null, fetch: fetchImpl = null, dev = null } = {}) {
  const split = !!file;
  let done = null;
  let pending = null;

  async function fetchFile() {
    const url = base ? new URL(file, base).href : file;
    const f = fetchImpl || ((u) => fetch(u));
    let res;
    try { res = await f(url); } catch (e) { throw new ReportLoadError("reports: network error", { cause: e }); }
    if (!res || !res.ok) throw new ReportLoadError(`reports: HTTP ${res ? res.status : "?"}`, { stale: !!res && res.status === 404 });
    let data;
    try { data = await res.json(); } catch (e) { throw new ReportLoadError("reports: bad JSON", { cause: e }); }
    return data;
  }

  async function loadDev() {
    if (!dev) return [];
    const m = await dev();
    return stripReports(m && Array.isArray(m.REPORTS) ? m.REPORTS : []);
  }

  /** 보고서 목록. 한 번 받으면 기억하고, 실패는 기억하지 않아 다음 부름에서 다시 받는다 */
  function load() {
    if (done) return Promise.resolve(done);
    if (pending) return pending;
    pending = (split ? fetchFile() : loadDev()).then((data) => {
      if (!Array.isArray(data)) throw new ReportLoadError("reports: file must hold an array");
      done = data;
      pending = null;
      return data;
    }, (e) => { pending = null; throw e; });
    return pending;
  }

  return { split, load, isLoaded: () => !!done, fileList: () => (split ? [file] : []) };
}
