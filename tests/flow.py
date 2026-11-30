"""화면 순회 시험 (리아 작업 11 → 두억이 작업 6에서 SQL 앱에 맞춤).

실행: python3 tests/flow.py                 전부
      python3 tests/flow.py --only build    이름이 test_build 이거나 test_build_로 시작하는 시험만(여러 번 줄 수 있음)
      python3 tests/flow.py test_first_lesson   정확한 이름
      python3 tests/flow.py --lesson 1-3    실제 레슨(data/lessons) 하나를 아이폰 17 화면으로 끝까지 풀며 화면마다 캡처
      python3 tests/flow.py --lesson 1-A1   심화 레슨(v0.2): 1장 평가까지 끝낸 저장으로 학습 길의 별을 눌러 엶
                                            (tests/out/flow/walk-1-3-*.png). 넘침·화면 밖 단추·콘솔 오류가 있으면 실패

- 배포와 같은 빌드를 시험용으로 만든다: python3 build.py --out tests/out/flow/dist --lessons-dir tests/out/flow/lessons-fixture
  화면 장치 시험은 시험용 레슨 tests/fixtures/lesson_build.js를 1장(ch1.js)으로 복사해 넣은 빌드를 쓴다(문제 수·모양이 고정).
  실제 레슨이 필요한 시험(장 평가, --lesson)은 data/lessons로 따로 빌드한다(real_url, tests/out/flow/dist-real).
  앱 코드에는 시험용 갈래가 없다(레슨은 평소처럼 장 파일로 받음).
- 실행 기록 C2: WebKit이 없어 Chromium에 Playwright 기기 설정("iPhone 17" 등)을 적용한다.
- 캡처: tests/out/flow/*.png

시험
- test_no_overflow: 화면 9개 × 기기 4종 — 가로 스크롤 0, 화면 밖 버튼 0, 콘솔 오류 0
- test_touch_targets: 화면마다 보이는 버튼 44×44 CSS px 이상
- test_first_lesson: 새 저장 → 1-1(객관식 + 조립) 전부 정답 → XP +20, completed_lessons ["1-1"]
- test_old_save: saveVer 없는 {xp: 30} → 홈 정상, XP 30
- test_replay_and_exam: 1-1 다시 하기 XP +10·레슨 엽전 0 / 실제 1장으로 1-1~1-4를 끝낸 저장 → 1-5(장 평가) 첫 완료 XP +40·엽전 15
- test_wrong_then_retry: 객관식 틀림 → 본 문제 끝에 다시 나옴 → 완료 화면은 실수 없음 아님
- test_reduced_motion: 동작 줄이기에서 두억이 .dueogi-body 움직임 없음
- test_status_after_milestone: 연속 6일(어제 달성) → 레슨 완료로 7일 축하 창이 떠 있는 동안 상태 줄 7일
- test_resume_lesson: 조립 문제에 카드 몇 장 놓고 새로고침 → 「이어서 하기」 → 같은 카드가 놓여 있음 → 끝까지: 보상·저장이 끊지 않은 판과 같음
- test_resume_decline: 「처음부터」 → 카드 1부터, 칸 지워짐 / 「그만두기」도 칸을 지움
- test_build_solve: 조립 문제를 카드 누르기로 — 틀린 조립 실행(결과 표) → 오류 실행(설명) → 틀린 제출(내 결과·기대 결과 나란히)
                    → 맞게 고쳐 제출 → 「단서를 따라 고쳐서 통과!」, 통계 fixed·hintfree 1. 캡처 build-*.png (iPhone 17)
- test_lesson: 카드 SQL+결과 표, 행 많은 카드(30vh 상자), 객관식 표 보기(44px·포커스 없음), 「쓸 표 보기」 세 가지 닫기·한글 뜻·5행, 조립에도 단추. 캡처 lesson-*.png\n- test_lesson_wrong_option / test_lesson_no_engine: 틀린 보기 안내(정답 SQL이 문제 SQL과 같으면 정답 표), 실행기 없을 때 카드 안내·보기는
  SQL 글자로(단 보기 하나가 문제 SQL과 같으면 「표를 불러오지 못했어요」만 — 정답이 드러나지 않게)\n- test_build_no_engine: sql-wasm.wasm 받기를 막음 → 객관식은 풀림, 조립 문제는 「실행기 준비 중이에요」·실패 안내, 실행·제출 막힘
- test_daily_challenge(작업 11): 시험용 1장(1-1·1-2)을 끝낸 저장 → 홈 카드 → 틀 객관식(보기 = SQL 결과 표)·틀 빈자리·카드 조립 3문제
  → 새로고침 뒤 이어서 → 완료 화면 XP 15·엽전 10. 캡처 daily-*.png
- test_daily_no_engine: 실행기를 못 받으면 매일 도전은 「SQL 실행기를 깨우는 중에…」 + 다시 시도, 푼 기록 없음
- test_real_lesson_walk(작업 12): 실제 1-1을 끝까지 — 화면마다 넘침 0(열 많은 결과 표 보기 포함)
- test_new_content_dot: 실제 1장 1-2에 updated를 단 빌드 — 홈·설정의 「새 내용」 점, 다시 하기로 끝까지 마치면 사라짐
- test_card_table_above_button(작업 10): 7·8장 장 평가 카드·7-1의 결과 표가 「문제 풀기」 단추 줄에 가리지 않음(처음·끝까지 내림)
- test_foot_clear_after_scroll(버그 B1): 실제 12-1·12-5·13-1·13-5를 폰 3종으로(12-1은 :has 규칙을 지운 판도) 풀며 화면마다 끝까지 내려
  마지막 카드·보기·빈칸·줄·「쓸 표 보기」가 고정 단추 줄 위에 다 보임 + 전체 캡처 맨 아래가 내린 화면의 단추 줄과 같음(App.shot이 고정 줄을 페이지 끝으로 옮겨 찍음)
- test_sql_cols_fit(B1·작업 16): iPhone 17e에서 SQL_COLS(38)칸이 코드 상자·순서 조각, ORDER_COLS(33)칸이 놓은 줄, OPT_COLS(31)칸이
  코드 모양 글자 보기에서 한 줄, 글씨 13px 이상
- test_underscore_gap(4~6장 심화 고침): iPhone 17e로 4-A2를 풀며 이어진 밑줄 '__'이 모두 span.us로 감싸이고 이웃 사이 틈 1px 이상
- test_import_ria_save(작업 16): 다른 앱(리아) 저장 가져오기는 안내만, 두억이 저장은 확인 창
- test_shot_pin_allowlist(작업 16): 전체 캡처는 .lesson-foot·.tabbar만 옮기고, 결과 창이 열리면 안 옮기며, 실패해도 되돌림
- test_foot_clear_safe_area(작업 16): --sab 34px + 힌트 모두 펼침 → 조립 화면 내용이 단추 줄 위에 다 보임
- (심화 가지는 실제 1-A1~3으로 시험)
- test_stall_entrance(v0.3.2 고침): 입구는 아래 탭 줄 「가게」 칸 — 잠김 알림만 / 처음 열면 소개 대사, 가게 화면에는 탭 줄 없음
- test_dev_mode(v0.3.2): 설정 맨 아래 개발자 모드 — 켤 때 확인(그만두기 → 그대로), 띠·17-5·6-A3·8장 칸 카드 열림, 새로고침 유지,
  끄면 확인 없이 학습 기록·이어 하기 칸 원문 그대로(XP 40·5레슨). 아이폰 17·SE 넘침·터치. 캡처 .superpowers/sdd/v0.3.2/shots/dev-*.png
- test_stall_tab(v0.3.2): 탭 5칸, 3장 평가 전 잠김(aria-disabled·알림만), 실제 3-5 통과 → 열림·점, 「<」는 들어온 화면으로, 점 규칙 (a)(b)(c)
- test_dev_install_hint_and_flight(v0.3.2 고침 1): 개발자 모드 첫 레슨은 「홈 화면에 추가」 안내를 쓰지 않음, 가게 하루 계산 중 개발자 모드를 바꾸면 결과 버림, 가져오기 문구
- test_stall_slot_clear(v0.3.2): 「비우기」 확인 창(처음 초점 그만두기), 지우기·되돌리기·5초 뒤 사라짐·다른 편집이면 사라짐·빈 칸이면 흐림, 전체 조립 칸
- test_reentry_screens / test_reentry_stall / test_reentry_tutorial(v0.3.3): 화면마다 10번 드나든 뒤 한 번 누르면 한 번만·저장도 한 번.
  칸 편집기가 열린 채 화면이 바뀐 경우(옛 편집기가 #app 눌림을 계속 받던 문제)도
- test_xss_save_fields / test_xss_query_results(v0.3.3): 저장·가져온 저장의 글자 칸, SQL 결과 칸·열 이름·오류 글에 HTML → 요소·스크립트 0
- test_csp_and_no_foreign_requests(v0.3.3): 배포 CSP 메타로 첫 레슨·가게 하루·칸 시험 실행 → 위반 0·바깥 요청 0, 넣은 on…/style 속성은 막힘
- test_theme_*(v0.3.4 밤의 장터): 첫 그림부터 어둡게(번쩍임 없음)·시스템 따라가기·설정 세 단추(새로 고침·개발자 모드·가져오기 뒤 유지)·
- test_advanced_7 / test_advanced_path_12(v0.4): 7장 평가 뒤 7-A1 끝까지 풀기, 12장까지 통과한 홈 학습 길의 심화 별 36개·캡션·넘침 없음.
  어둡게 배포판 CSP 위반 0. 대비는 tests/contrast.py(어둡게 엄격·밝게 기준 비교)
- test_workshop_*·test_report_*(v0.5 분석 보고서 공방): 5장 전 잠김, R1 처음부터 끝까지(조립 → 표·막대 → 결론 오답 한 번 → 정답 → 완성 창
  → 책장 → 다시 보기), 절 도중 새로 고침 뒤 카드·결론 차례가 남음, 실행·제출·결론 빠르게 두 번 누르기에도 XP 한 번, 10번 드나든 뒤 알림 한 번,
  개발자 모드 다섯 편 열림, 어둡게 + 배포 CSP 위반 0. 캡처 test_workshop_shots → .superpowers/sdd/v0.5/shots(아이폰 17·SE, 밝게·어둡게)
- test_tutorial_*(v0.3.3): 첫 사용 튜토리얼 카드 4장·직접 해 보기·건너뛰기·옛 저장/개발자 모드는 바로 홈·설정 다시 보기·아이폰 17/SE 화면
"""

import atexit
import datetime
import functools
import http.server
import json
import os
import re
import shutil
import socketserver
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tests", "out", "flow")
DIST = os.path.join(OUT, "dist")
SAVE_KEY = "dueogi-sql-save"
RESUME_KEY = "dueogi-sql-resume"
FIXTURE = os.path.join(ROOT, "tests", "fixtures", "lesson_build.js")
GUARD_WAIT = 450          # 결과 창 입력 보호(400ms)보다 조금 길게
ENGINE_READY_MS = 60_000

DEVICES = ["iPhone 17", "iPhone 17e", "iPhone 17 Pro Max", "PC 1280x800"]
SCREENS = ["splash", "home", "lesson-card", "touch-item", "build", "done", "badges", "closet", "settings"]

# 터치 영역 예외(근거가 있는 것만). 비어 있으면 예외 없음.
TOUCH_EXCEPTIONS = {}


# ---------------------------------------------------------------- 서버·브라우저

class _Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript", ".mjs": "text/javascript", ".wasm": "application/wasm",
        ".json": "application/json", ".webmanifest": "application/manifest+json",
        ".zip": "application/zip",
    }

    def translate_path(self, path):
        p = path.split("?")[0]
        if p.startswith("/node_modules/"):
            return os.path.join(ROOT, *p.lstrip("/").split("/"))
        return super().translate_path(path)

    def log_message(self, *a):
        pass


class _Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def handle_error(self, request, client_address):
        # 창을 닫을 때 끊긴 내려받기(ConnectionResetError 등)는 시험과 무관
        if not isinstance(sys.exc_info()[1], (ConnectionError, BrokenPipeError)):
            super().handle_error(request, client_address)


_env = {}


def env():
    """빌드 한 번 + 서버 + Chromium 하나를 시험 전체가 같이 쓴다."""
    if _env:
        return _env
    os.makedirs(OUT, exist_ok=True)
    lessons = os.path.join(OUT, "lessons-fixture")
    if os.path.isdir(lessons):
        shutil.rmtree(lessons)
    os.makedirs(lessons)
    shutil.copy(FIXTURE, os.path.join(lessons, "ch1.js"))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "build.py"), "--out", DIST, "--lessons-dir", lessons],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, "build.py failed:\n" + r.stdout + r.stderr
    httpd = _Server(("127.0.0.1", 0), functools.partial(_Handler, directory=DIST))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    browser = pw.chromium.launch()
    _env.update(httpd=httpd, pw=pw, browser=browser, url="http://127.0.0.1:%d/" % httpd.server_address[1],
                build=r.stdout.strip())

    def stop():
        try:
            browser.close()
            pw.stop()
        finally:
            httpd.shutdown()
    atexit.register(stop)
    return _env


_real_env = {}


def real_url():
    """실제 레슨(data/lessons)으로 만든 빌드를 따로 띄운다(장 평가 시험, --lesson). 시험용 레슨 빌드와 섞이지 않게 다른 폴더·포트."""
    if _real_env:
        return _real_env["url"]
    env()
    dist = os.path.join(OUT, "dist-real")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "build.py"), "--out", dist,
                        "--lessons-dir", os.path.join(ROOT, "data", "lessons")], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, "build.py (data/lessons) failed:\n" + r.stdout + r.stderr
    httpd = _Server(("127.0.0.1", 0), functools.partial(_Handler, directory=dist))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    atexit.register(httpd.shutdown)
    _real_env["url"] = "http://127.0.0.1:%d/" % httpd.server_address[1]
    return _real_env["url"]


def device_opts(name):
    if name.startswith("PC"):
        return {"viewport": {"width": 1280, "height": 800}}
    d = dict(env()["pw"].devices[name])
    d.pop("default_browser_type", None)
    return d


def slug(name):
    return name.lower().replace(" ", "-")


def today(n=0):
    return (datetime.date.today() - datetime.timedelta(days=n)).isoformat()


class SkipTest(Exception):
    """아직 돌릴 수 없는 시험(까닭을 출력하고 실패로 세지 않음)"""


# 전체 캡처 동안 화면 아래에 붙은 고정 줄을 문서 맨 아래로 옮기고 되돌린다(App.shot). 옮기는 것은 이름으로 정한 것만
# (작업 16, B1 검토): 레슨 단추 줄 .lesson-foot과 홈 탭 줄 .tabbar. 결과 창이 열려 있으면(body.result-open,
# 보이는 #result) 결과 창이 화면 아래를 덮는 것이 맞는 모습이라 아무것도 옮기지 않는다.
PIN_SELECTORS = (".lesson-foot", ".tabbar")
PIN_FIXED_JS = r"""(sels) => {
  const vh = innerHeight, sh = document.documentElement.scrollHeight;
  if (sh <= vh + 1) return [];
  const res = document.querySelector('.result');
  if (document.body.classList.contains('result-open') || (res && !res.hidden && res.getBoundingClientRect().height > 0)) return [];
  const out = [];
  for (const e of document.querySelectorAll(sels.join(','))) {
    const cs = getComputedStyle(e);
    if (cs.position !== 'fixed' || cs.display === 'none' || cs.visibility === 'hidden') continue;
    const r = e.getBoundingClientRect();
    if (r.height < 1) continue;
    e.dataset.flowPin = e.getAttribute('style') || '';
    e.style.setProperty('position', 'absolute', 'important');
    e.style.setProperty('top', (sh - r.height) + 'px', 'important');
    e.style.setProperty('bottom', 'auto', 'important');
    out.push(sels.find((x) => e.matches(x)));
  }
  return out;
}"""
UNPIN_FIXED_JS = r"""() => { for (const e of document.querySelectorAll('[data-flow-pin]')) {
  const s = e.dataset.flowPin; if (s) e.setAttribute('style', s); else e.removeAttribute('style'); delete e.dataset.flowPin; } }"""


class App:
    """기기 하나 + 새 저장소의 앱 한 판."""

    def __init__(self, device="iPhone 17", save=None, reduced=False, url=None, block=(), init_js=None, color_scheme=None):
        e = env()
        opts = device_opts(device)
        if reduced:
            opts["reduced_motion"] = "reduce"
        if color_scheme:   # v0.3.4: 휴대폰 어두운 모드 흉내(prefers-color-scheme)
            opts["color_scheme"] = color_scheme
        # sw.js가 옛 빌드를 저장해 두지 않도록 서비스 작업자는 막는다(오프라인은 build_test.py가 시험)
        self.context = e["browser"].new_context(service_workers="block", **opts)
        for pat in block:   # 받기를 막을 주소(예: 실행기 wasm). 작업자 안의 요청도 막히도록 context에 건다
            self.context.route(pat, lambda route: route.abort())
        self.page = self.context.new_page()
        self.device = device
        self.errors = []
        self.page.on("pageerror", lambda x: self.errors.append("pageerror: " + str(x)))
        self.page.on("console", lambda m: self.errors.append("console.error: " + m.text) if m.type == "error" else None)
        if save is not None:
            self.page.add_init_script(
                "if (!sessionStorage.getItem('flow-seeded')) { localStorage.setItem(%s, %s); sessionStorage.setItem('flow-seeded', '1'); }"
                % (json.dumps(SAVE_KEY), json.dumps(json.dumps(save))))
        if init_js:   # v0.3.4: 문서보다 먼저 도는 시험용 스크립트(화면 설정 칸·고정 날짜 등, tests/contrast.py)
            self.page.add_init_script(init_js)
        self.page.goto(url or e["url"])
        self.page.wait_for_selector(".screen.splash #go", timeout=20_000)

    def close(self):
        self.context.close()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()

    # -- 공용 동작 --
    def shot(self, name, full=False):
        """full=True: 페이지 전체 캡처. Chromium 전체 캡처는 position: fixed 요소를 지금 스크롤 자리의 화면 안 위치에
        그대로 그린다(맨 위에서 찍으면 아래 단추 줄이 페이지 중간, 첫 화면 높이 자리에 찍혀 그 밑 내용을 덮는다 — 버그 B1).
        그래서 찍는 동안만 화면 아래에 붙은 고정 요소를 페이지 맨 아래로 옮긴다(끝까지 내린 화면과 같은 자리)."""
        path = os.path.join(OUT, name)
        try:
            if full:
                self.pinned = self.js(PIN_FIXED_JS, list(PIN_SELECTORS))
            self.page.screenshot(path=path, full_page=full)
        finally:
            if full:
                # 옮기다 멈췄어도 되돌린다. 되돌리기 자체가 실패해도(페이지가 닫힘 등) 원래 오류를 덮지 않게 따로 잡는다
                try:
                    self.js(UNPIN_FIXED_JS)
                except Exception as unpin_err:  # noqa: BLE001
                    print("    (shot %s: unpin failed: %s)" % (name, str(unpin_err)[:200]))
        return path

    def js(self, expr, arg=None):
        return self.page.evaluate(expr, arg)

    def save(self):
        return self.js("() => JSON.parse(localStorage.getItem(%s))" % json.dumps(SAVE_KEY))

    def dismiss(self):
        """홈 화면 추가 안내(iOS 사파리 흉내 UA라서 뜰 수 있음)·확인되지 않은 창을 닫는다. 닫은 이름 목록."""
        closed = []
        for _ in range(3):
            if self.page.is_visible("#ins-ok"):
                self.page.wait_for_timeout(100)
                self.page.click("#ins-ok")
                self.page.wait_for_selector(".modal.install", state="detached")
                closed.append("install")
                continue
            break
        return closed

    def start(self):
        self.page.click("#go")
        # v0.3.3: 새 저장이면 튜토리얼이 먼저 뜬다. 이 도우미는 홈까지 가는 길이므로 「건너뛰기」로 건넌다
        # (튜토리얼 자체를 보는 시험은 _tut_open으로 따로 간다)
        self.page.wait_for_selector("#app[data-screen=home] .screen.home, #app[data-screen=tutorial] .screen.tutorial")
        if self.page.query_selector("#app[data-screen=tutorial]"):
            self.page.click("#tut-skip")
        self.page.wait_for_selector("#app[data-screen=home] .screen.home")
        self.page.wait_for_timeout(200)
        self.dismiss()

    def lesson(self, lid):
        # 레슨 목록(index.html)에는 문제가 없어 장 파일에서 받는다(v0.3 작업 1)
        return self.js("(id) => window.__dueogi.ctx.getLesson(id)", lid)

    def wait_engine(self):
        self.page.wait_for_function("() => window.__dueogi.ctx.sql.status === 'ready'", timeout=ENGINE_READY_MS)

    def bank_texts(self):
        return self.js("() => [...document.querySelectorAll('#bbank button.bcard')].map((b) => b.dataset.text)")

    def line_texts(self):
        return self.js("() => [...document.querySelectorAll('#bline button.bcard')].map((b) => b.dataset.text)")

    def tap_card(self, text):
        """카드 더미에서 글자가 text인 카드 하나를 누른다(실제 클릭)"""
        h = self.page.evaluate_handle(
            "(t) => [...document.querySelectorAll('#bbank button.bcard')].find((b) => b.dataset.text === t) || null", text)
        el = h.as_element()
        assert el, "card %r not in bank %s" % (text, self.bank_texts())
        el.click()

    def clear_line(self):
        while self.page.query_selector("#bline button.bcard"):
            self.page.click("#bline button.bcard")

    def place(self, texts):
        self.clear_line()
        for t in texts:
            self.tap_card(t)
        assert self.line_texts() == list(texts), (self.line_texts(), texts)

    def build_press(self, which):
        """「실행」(run) 또는 「제출」(submit)을 누르고 결과가 그려질 때까지 기다린다"""
        self.wait_engine()
        self.page.wait_for_selector("#%s:not([disabled])" % which)
        self.page.click("#" + which)
        self.page.wait_for_function(
            "() => !document.querySelector('#submit') || !document.querySelector('#submit').disabled"
            " || !document.querySelector('#result').hidden", timeout=20_000)

    def which_item(self, items):
        """지금 화면의 문제가 레슨 items의 몇 번인지 (보기 순서가 섞여 있어도 글자 묶음으로 찾음)"""
        if self.page.query_selector(".item.build"):
            q = " ".join(self.page.inner_text("h1.q").split())
            return next(i for i, x in enumerate(items) if x["type"] == "build" and " ".join(str(x.get("q") or "").split()) == q)
        norm = lambda v: " ".join(str(v or "").split())
        q = self.page.inner_text("h1.q")
        # 결과 표 보기(.opt[data-sql])는 표 글자 대신 SQL로 알아본다(작업 11 매일 도전 틀)
        shown = sorted(t.strip() for t in self.page.eval_on_selector_all(
            ".opt, .chip, #op .line",
            "es => es.map(e => e.classList.contains('opt') ? (e.dataset.sql || e.querySelector('.opt-text').innerText) : e.innerText)"))
        code = self.page.eval_on_selector_all("article.item > pre.code", "es => es.map(e => e.innerText).join('')")

        def keyset(x):
            return sorted((v["sql"] if isinstance(v, dict) else str(v)).strip()
                          for v in (x.get("options") or x.get("chips") or x.get("lines") or []))
        cands = [i for i, x in enumerate(items) if x["type"] != "build" and norm(x.get("q")) == norm(q) and keyset(x) == shown]
        if len(cands) > 1:
            cands = [i for i in cands if norm(items[i].get("code")) == norm(code)] or cands
        assert cands, "unknown item on screen: %r %r" % (q, shown)
        return cands[0]

    def answer_touch(self, it, correct=True):
        t = it["type"]
        if t in ("choice", "check"):
            right = it["options"][it["answer"]]
            target = right if correct else next(o for o in it["options"] if o != right)
            if isinstance(target, dict):   # 결과 표 보기: 그 SQL의 보기를 누름
                h = self.page.evaluate_handle("(q) => [...document.querySelectorAll('.opt')].find((b) => b.dataset.sql === q) || null", target["sql"])
                assert h.as_element(), "option %r not on screen" % target["sql"]
                h.as_element().click()
            else:
                for b in self.page.query_selector_all(".opt"):
                    if b.query_selector(".opt-text").inner_text().strip() == target:
                        b.click()
                        break
        elif t == "blank":
            right = it["chips"][it["answer"]]
            target = right if correct else next(c for c in it["chips"] if c != right)
            for b in self.page.query_selector_all(".chip"):
                if b.inner_text().strip() == target:
                    b.click()
                    break
        elif t == "order":
            lines = list(it["lines"]) if correct else list(reversed(it["lines"]))
            for line in lines:
                for b in self.page.query_selector_all("#op .line:not([disabled])"):
                    if b.inner_text().strip() == line.strip():
                        b.click()
                        break
        self.page.click("#act")

    def solve_build(self, it):
        """조립 문제를 정답 카드로 놓고 제출 → 결과 창"""
        self.place(it["cards"])
        self.build_press("submit")
        try:
            self.page.wait_for_selector("#result:not([hidden])", timeout=20_000)
        except Exception:
            raise AssertionError("build not accepted, console: " + self.page.inner_text("#console"))

    def cont(self):
        """결과 창의 「계속」 (입력 보호 시간 뒤)"""
        ok = "ok" in (self.page.get_attribute("#result", "class") or "")
        self.page.wait_for_timeout(GUARD_WAIT)
        self.page.click("#cont")
        return ok

    def play(self, lid, wrong=(), hook=None):
        """레슨 lid를 끝까지 푼다. wrong: 처음 한 번 틀릴 문제 번호들. hook(name, app): 화면별로 부름.
        돌려줌: 본 문제 순서 ["0", "1", ..., "0r", ...]"""
        items = self.lesson(lid)["items"]
        seq = []
        wrong_left = set(wrong)
        first_card = first_touch = True
        for _ in range(60):
            self.page.wait_for_timeout(80)
            if self.page.query_selector(".screen.done"):
                break
            if self.page.query_selector(".card-view"):
                if first_card and hook:
                    hook("lesson-card", self)
                first_card = False
                self.page.click("#act")
                continue
            if not self.page.query_selector("article.item"):
                continue
            idx = self.which_item(items)
            retry = self.page.query_selector(".tag.retry") is not None
            seq.append(str(idx) + ("r" if retry else ""))
            it = items[idx]
            bad = False
            if it["type"] == "build":
                self.page.wait_for_selector("#bbank button.bcard")
                if hook:
                    hook("build", self)
                self.solve_build(it)
            else:
                if first_touch and hook:
                    hook("touch-item", self)
                first_touch = False
                bad = idx in wrong_left
                wrong_left.discard(idx)
                self.answer_touch(it, correct=not bad)
                self.page.wait_for_selector("#result:not([hidden])")
            ok = self.cont()
            assert ok == (not bad), "item %d (%s) judged ok=%s, expected %s" % (idx, it["type"], ok, not bad)
        self.page.wait_for_selector(".screen.done", timeout=10_000)
        self.page.wait_for_timeout(300)
        return seq

    def result(self):
        return self.js("() => window.__dueogi.app.params && window.__dueogi.app.params.result")


# ---------------------------------------------------------------- 화면 측정

MEASURE_JS = r"""() => {
  const vw = window.innerWidth, vh = window.innerHeight;
  const sel = 'button, a[href], input:not([type=hidden]), select, textarea, label.btn, [role=button], [role=radio], [role=switch], [role=tab]';
  const items = [];
  for (const e of document.querySelectorAll(sel)) {
    if (e.closest('[hidden]')) continue;
    const cs = getComputedStyle(e);
    if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) continue;
    const r = e.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) continue;          // .sr로 숨긴 파일 입력 등
    let fixed = false, scroller = false;
    for (let p = e; p && p !== document.body; p = p.parentElement) {
      const ps = getComputedStyle(p);
      if (ps.position === 'fixed' || ps.position === 'sticky') fixed = true;
      if (p !== e && /(auto|scroll)/.test(ps.overflowX) && p.scrollWidth > p.clientWidth + 1) scroller = true;
    }
    const text = (e.getAttribute('aria-label') || e.innerText || e.value || '').trim().replace(/\s+/g, ' ').slice(0, 24);
    const name = e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.classList.length ? '.' + [...e.classList].join('.') : '') + ' "' + text + '"';
    items.push({ name, l: r.left, r: r.right, t: r.top, b: r.bottom, w: r.width, h: r.height, fixed, scroller });
  }
  return { vw, vh, sw: document.documentElement.scrollWidth, bsw: document.body.scrollWidth, items };
}"""


def measure(app, screen):
    m = app.js(MEASURE_JS)
    problems = []
    if max(m["sw"], m["bsw"]) > m["vw"]:
        problems.append("horizontal scroll: scrollWidth %d > %d" % (max(m["sw"], m["bsw"]), m["vw"]))
    # 가로 스크롤을 시도해서 실제로 움직이는지도 확인
    sx = app.js("() => { window.scrollTo(200, window.scrollY); const x = window.scrollX; window.scrollTo(0, window.scrollY); return x; }")
    if sx:
        problems.append("page scrolls horizontally by %dpx" % sx)
    offscreen, small, scrolled = [], [], []
    for it in m["items"]:
        out_h = it["l"] < -1 or it["r"] > m["vw"] + 1
        out_v = it["fixed"] and (it["t"] < -1 or it["b"] > m["vh"] + 1)
        if out_h or out_v:
            (scrolled if it["scroller"] and not out_v else offscreen).append(
                "%s [%d,%d..%d,%d]" % (it["name"], it["l"], it["t"], it["r"], it["b"]))
        if (it["w"] < 43.5 or it["h"] < 43.5) and it["name"] not in TOUCH_EXCEPTIONS:
            small.append("%s %dx%d" % (it["name"], round(it["w"]), round(it["h"])))
    problems += ["offscreen: " + x for x in offscreen]
    return {"screen": screen, "problems": problems, "small": small, "in_scroller": scrolled,
            "errors": list(app.errors), "count": len(m["items"])}


_traversals = {}


def traverse(device):
    """새 저장으로 9개 화면을 차례로 열어 측정하고 캡처한다(기기마다 한 번, 결과는 다시 씀)."""
    if device in _traversals:
        return _traversals[device]
    res = {}
    tag = slug(device)
    with App(device) as a:
        def at(name, app, full=False):
            app.page.wait_for_timeout(150)
            res[name] = measure(app, name)
            app.shot("%s-%s.png" % (tag, name), full=full)
            app.errors.clear()

        at("splash", a)
        a.start()
        at("home", a)
        a.page.click("#continue")
        a.page.wait_for_selector(".screen.lesson")
        a.play("1-1", hook=lambda n, app: at(n, app))
        if a.page.is_visible("#ins-ok"):
            at("install-sheet", a)
            a.dismiss()
        at("done", a, full=False)
        a.page.click("#home")
        a.page.wait_for_selector(".screen.home")
        if a.page.is_visible("#ins-ok"):
            at("install-sheet", a)
            a.dismiss()
        for name in ("badges", "closet", "settings"):
            a.page.click('[data-go="%s"]' % name)
            a.page.wait_for_selector(".screen.%s" % name)
            at(name, a)
            if name == "badges":
                # 판정 R49(D7): 심화 레슨이 없는 빌드는 심화 배지 둘을 숨겨 18개(v0.5 공방 배지 2개 더함) 중 16개만 보임
                title = a.page.inner_text(".page-title")
                assert title.endswith("/16"), title
                assert "심화 첫걸음" not in a.page.inner_text(".badge-grid")
        res["_errors_left"] = list(a.errors)
    _traversals[device] = res
    return res


# ---------------------------------------------------------------- 시험

def test_no_overflow():
    fails = []
    for dev in DEVICES:
        res = traverse(dev)
        missing = [s for s in SCREENS if s not in res]
        if missing:
            fails.append("%s: screens not reached %s" % (dev, missing))
        for s, r in res.items():
            if s.startswith("_"):
                if r:
                    fails.append("%s: console errors %s" % (dev, r))
                continue
            for p in r["problems"]:
                fails.append("%s/%s: %s" % (dev, s, p))
            for e in r["errors"]:
                fails.append("%s/%s: %s" % (dev, s, e))
            if r["in_scroller"]:
                print("    note %s/%s: inside horizontal scroller (partly hidden by design): %s" % (dev, s, r["in_scroller"]))
        print("    %s: %s" % (dev, ", ".join("%s(%d)" % (s, r["count"]) for s, r in res.items() if not s.startswith("_"))))
    assert not fails, "\n".join(fails)


def test_touch_targets():
    fails = []
    for dev in DEVICES:
        res = traverse(dev)
        for s, r in res.items():
            if not s.startswith("_") and r["small"]:
                fails.append("%s/%s: %s" % (dev, s, "; ".join(r["small"])))
    assert not fails, "touch targets < 44x44:\n" + "\n".join(fails)


def test_first_lesson():
    with App("iPhone 17") as a:
        a.start()
        assert "첫 레슨 시작" in a.page.inner_text("#continue")
        a.page.click("#continue")
        seq = a.play("1-1")
        assert seq == ["0", "1"], seq
        xp_tile = a.page.inner_text(".tile.xp b")
        a.shot("first-lesson-done.png", full=True)
        r = a.result()
        s = a.save()
        print("    done tiles: %s | result xp=%s yeopjeon=%s perfect=%s hintfree=%s" % (
            a.page.inner_text(".tiles").replace("\n", " "), r["xp"], r["totalYeopjeon"], r["perfect"], r["hintFreeBuild"]))
        assert xp_tile == "+20", xp_tile
        assert r["xp"] == 20 and r["perfect"] and r["hintFreeBuild"] and r["firstTime"], r
        assert s["completed_lessons"] == ["1-1"], s["completed_lessons"]
        assert s["xp"] == 20, s["xp"]
        a.dismiss()
        assert not a.errors, a.errors


# v0.1.2: 완료 화면을 내리면 제목이 상태 표시줄(시계) 밑으로 지나가며 겹침(실제 아이폰 홈 화면 앱). 투명 상태 표시줄 영역(--sat)을
# 배경색 띠가 덮어야 한다. 시험 브라우저에는 안전 여백이 없으니 --sat를 47px로 직접 둔다.
DONE_SAT_JS = r"""() => {
  const SAT = 47, de = document.documentElement;
  de.style.setProperty('--sat', SAT + 'px');
  const scr = document.querySelector('.screen.done');
  const maxY = document.documentElement.scrollHeight - innerHeight;
  const h1 = scr.querySelector('h1');
  // 제목 윗변이 띠 아래(>= SAT)로 올라오는 쪽이 아니라, 제목이 띠 안으로 들어가는 자리까지 내린다
  const h1Doc = h1.getBoundingClientRect().top + scrollY;
  const y = Math.min(maxY, Math.max(0, h1Doc - 10));
  scrollTo(0, y);
  const hits = [], seen = new Set();
  for (let py = 1; py < SAT; py += 3) for (let px = 4; px < innerWidth; px += 12) {
    const el = document.elementFromPoint(px, py);
    if (el && el.closest('main') && el.tagName !== 'MAIN') { hits.push(el.tagName + '@' + px + ',' + py); }
    if (el) seen.add(el.tagName + '.' + el.className);
  }
  const cs = getComputedStyle(scr, '::before');
  const h1Top = h1.getBoundingClientRect().top;
  return { sat: getComputedStyle(scr).getPropertyValue('--sat').trim() || getComputedStyle(de).getPropertyValue('--sat').trim(),
           maxY, y, scrollY, h1Top, hits: hits.length, sample: hits.slice(0, 4), seen: [...seen],
           strip: { pos: cs.position, top: cs.top, height: cs.height, bg: cs.backgroundColor, content: cs.content } };
}"""


def test_done_not_under_status_bar():
    """v0.1.2: 완료 화면에서 --sat(위쪽 안전 여백)를 47px로 두고 제목이 그 높이 안으로 올라오게 내려도,
    위쪽 47px 안 어느 점에서도 본문(main) 요소가 보이지 않는다 = 배경색 띠가 덮고 있다. 띠는 fixed·높이 47px·불투명."""
    fails = []
    for dev in ("iPhone 17e", "iPhone 17"):
        with App(dev) as a:
            a.start()
            a.page.click("#continue")
            a.play("1-1")
            a.page.wait_for_selector(".screen.done")
            a.page.wait_for_timeout(400)
            a.dismiss()
            p = a.js(DONE_SAT_JS)
            a.page.wait_for_timeout(150)
            print("    %s: maxY %s scrollY %s h1Top %.1f, content under top 47px: %d %s, strip %s" % (
                dev, p["maxY"], p["scrollY"], p["h1Top"], p["hits"], p["sample"], p["strip"]))
            a.shot("done-sat47-%s.png" % slug(dev))
            if p["maxY"] < 40:
                fails.append("%s: done screen does not scroll (maxY %s), the test proves nothing" % (dev, p["maxY"]))
            if p["h1Top"] >= 47:
                fails.append("%s: title (top %.1f) never entered the top 47px, scroll more" % (dev, p["h1Top"]))
            if p["hits"]:
                fails.append("%s: content visible in the top 47px (%d points, e.g. %s)" % (dev, p["hits"], p["sample"]))
            st = p["strip"]
            if st["pos"] != "fixed" or abs(float(st["height"].replace("px", "") or 0) - 47) > 0.5 or st["bg"] in ("rgba(0, 0, 0, 0)", "transparent"):
                fails.append("%s: no opaque fixed 47px cover strip: %s" % (dev, st))
            assert not a.errors, a.errors
    assert not fails, "\n".join(fails)


TAB_SAT_JS = r"""async () => {
  const SAT = 47;
  document.documentElement.style.setProperty('--sat', SAT + 'px');
  scrollTo(0, document.documentElement.scrollHeight);
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 100))));
  // 상태 줄(header.status)은 sticky라 끝까지 내려도 화면 맨 위(0)에 붙어 안전 여백(47px)을 덮는다.
  // 충돌 검사(elementFromPoint)는 홈에서 backdrop-filter 줄 밑의 목록을 잘못 돌려줘서 쓰지 않고, 줄의 자리·불투명도를 잰다.
  const h = document.querySelector('header.status'), r = h.getBoundingClientRect(), cs = getComputedStyle(h);
  const m = cs.backgroundColor.match(/[\d.]+/g).map(Number);
  return { scrollable: document.documentElement.scrollHeight - innerHeight, scrollY, top: r.top, bottom: r.bottom, pos: cs.position,
           z: cs.zIndex, alpha: m.length > 3 ? m[3] : 1, pad: parseFloat(cs.paddingTop) };
}"""


def test_tab_screens_not_under_status_bar():
    """v0.1.2: 홈·배지·의상실·설정은 위쪽에 붙는 상태 줄(header.status)이 안전 여백을 덮는다. --sat 47px로 끝까지 내려도
    위쪽 47px 안에 상태 줄 밖의 본문이 보이지 않는다."""
    fails = []
    with App("iPhone 17e") as a:
        a.start()
        a.page.click("#continue")
        a.play("1-1")
        a.page.wait_for_selector(".screen.done")
        a.dismiss()
        a.page.click("#home")
        for tab in ("home", "badges", "closet", "settings"):
            a.page.wait_for_selector(".screen.with-tabs")
            if tab != "home" or not a.page.query_selector(".screen.home"):
                a.page.click(".tab[data-go=%s]" % tab)
                a.page.wait_for_selector(".screen.%s" % tab)
            a.page.wait_for_timeout(200)
            p = a.js(TAB_SAT_JS)
            print("    %s: scrollable %s scrollY %s, status header %.0f..%.0f %s z%s alpha %s pad-top %s" % (
                tab, p["scrollable"], p["scrollY"], p["top"], p["bottom"], p["pos"], p["z"], p["alpha"], p["pad"]))
            if p["scrollY"] < 50:
                fails.append("%s: did not scroll (%s)" % (tab, p["scrollY"]))
            if p["pos"] != "sticky" or p["top"] > 0.5 or p["bottom"] < 47 or p["pad"] < 47 or p["alpha"] < 0.9:
                fails.append("%s: status header does not cover the top 47px after scrolling: %s" % (tab, p))
        assert not a.errors, a.errors
    assert not fails, "\n".join(fails)


def _to_build(a, lid="1-1"):
    """lid 레슨을 조립 문제까지 진행"""
    items = a.lesson(lid)["items"]
    for _ in range(40):
        a.page.wait_for_timeout(80)
        if a.page.query_selector(".item.build #bbank"):
            return items
        if a.page.query_selector(".card-view"):
            a.page.click("#act")
            continue
        if a.page.query_selector("article.item"):
            a.answer_touch(items[a.which_item(items)])
            a.page.wait_for_selector("#result:not([hidden])")
            a.cont()
    raise AssertionError("build item not reached")


DUEOGI_EXPORT = {"saveVer": 5, "current_chapter": 3, "current_lesson": "3-2", "completed_lessons": ["1-1", "1-2", "2-1"],
              "xp": 340, "bytes": 120, "streak": {"days": 4, "best": 6}, "badges": [], "outfits": ["basic"], "outfit": "basic"}


def test_import_ria_save():
    """작업 16(작업 10 넘김): 설정 「저장 가져오기」에 리아와 파이썬! 저장을 고르면 바꾸지 않고 안내만. 두억이 저장은 확인 창"""
    with App("iPhone 17", save={"saveVer": 1, "xp": 30, "yeopjeon": 5, "completed_lessons": ["1-1"]}) as a:
        a.start()
        a.page.click('[data-go="settings"]')
        a.page.wait_for_selector(".screen.settings")
        before = a.save()
        a.page.set_input_files("#import", files=[{"name": "ria-python-save.json", "mimeType": "application/json",
                                                  "buffer": json.dumps(DUEOGI_EXPORT).encode()}])
        a.page.wait_for_selector(".toast.warn")
        msg = a.page.inner_text(".toast.warn")
        print("    ria save: %r" % msg)
        assert "다른 앱의 저장" in msg and "두억이와 SQL!" in msg, msg
        assert not a.page.query_selector(".modal-back"), "no confirm dialog for a Ria save"
        assert a.save() == before, "save changed by a rejected import"
        mine = dict(before, xp=99, yeopjeon=12, completed_lessons=["1-1", "1-2"])
        a.page.set_input_files("#import", files=[{"name": "dueogi-sql-save.json", "mimeType": "application/json",
                                                  "buffer": json.dumps(mine).encode()}])
        a.page.wait_for_selector(".modal-back")
        body = a.page.inner_text(".modal-back")
        assert "끝낸 레슨 2개" in body and "XP 99" in body and "엽전 12" in body, body
        assert not a.errors, a.errors


def test_old_save():
    with App("iPhone 17", save={"xp": 30}) as a:
        a.start()
        xp = a.page.inner_text(".status .stat.xp b")
        s = a.save()
        a.shot("old-save-home.png")
        assert xp == "30", xp
        assert s["saveVer"] == 1 and s["xp"] == 30 and s["yeopjeon"] == 0, s   # 이 앱은 saveVer 1부터
        assert a.page.is_visible("#continue")
        assert not a.errors, a.errors




def test_replay_and_exam():
    # 1) 1-1 첫 완료 → 다시 하기
    with App("iPhone 17") as a:
        a.start()
        a.page.click("#continue")
        a.play("1-1")
        first = a.result()
        assert first["xp"] == 20, first
        a.dismiss()
        a.page.click("#home")
        a.page.wait_for_selector(".screen.home")
        a.dismiss()
        before = a.save()
        a.page.click('[data-lesson="1-1"]')
        a.page.wait_for_selector(".modal .btn.primary")
        a.page.click(".modal .btn.primary")
        a.page.wait_for_selector(".screen.lesson")
        a.play("1-1")
        r = a.result()
        after = a.save()
        a.shot("replay-done.png", full=True)
        print("    replay: xp +%s, lessonYeopjeon %s, questYeopjeon %s, total yeopjeon +%s, tiles %s" % (
            r["xp"], r["lessonYeopjeon"], r["questYeopjeon"], r["totalYeopjeon"], a.page.inner_text(".tiles").replace("\n", " ")))
        assert a.page.inner_text(".tile.xp b") == "+10"
        assert r["xp"] == 10 and r["lessonYeopjeon"] == 0 and not r["firstTime"], r
        assert after["xp"] - before["xp"] == 10, (before["xp"], after["xp"])
        assert after["completed_lessons"] == ["1-1"]
        assert "다시 하기라서" in a.page.inner_text(".screen.done")
        assert not a.errors, a.errors

    # 2) 실제 1장: 1-1~1-4를 끝낸 저장 → 1-5(장 평가) 첫 완료. 장 평가는 XP 30 + 실수 없음 5 + 힌트 없음 5, 엽전 12 + 5 (v0.1.1)
    seed = {"saveVer": 1, "xp": 80, "yeopjeon": 60, "completed_lessons": ["1-1", "1-2", "1-3", "1-4"],
            "current_lesson": "1-5", "current_chapter": 1,
            "grading_results": {k: {"perfect": True, "attempts": 1} for k in ("1-1", "1-2", "1-3", "1-4")}}
    with App("iPhone 17", save=seed, url=real_url()) as a:
        a.start()
        node = a.page.query_selector('.node[data-lesson="1-5"]')
        assert node and "current" in node.get_attribute("class"), node and node.get_attribute("class")
        assert "1-5" in a.page.inner_text("#continue")
        a.page.click("#continue")
        a.page.wait_for_selector(".screen.lesson")
        assert a.lesson("1-5")["isExam"] is True
        a.play("1-5")
        r = a.result()
        s = a.save()
        a.shot("exam-done.png", full=True)
        print("    exam: xp +%s (perfect %s, hintfree %s), lessonYeopjeon %s, total yeopjeon +%s" % (
            r["xp"], r["perfect"], r["hintFreeBuild"], r["lessonYeopjeon"], r["totalYeopjeon"]))
        assert r["firstTime"] and r["perfect"] and r["hintFreeBuild"], r
        assert r["xp"] == 30 + 5 + 5, r["xp"]
        assert r["lessonYeopjeon"] == 12 + 5, r["lessonYeopjeon"]
        assert a.page.inner_text(".tile.xp b") == "+40"
        assert s["xp"] == 120 and "1-5" in s["completed_lessons"], (s["xp"], s["completed_lessons"])
        assert s["yeopjeon"] - seed["yeopjeon"] == r["totalYeopjeon"], (s["yeopjeon"], r["totalYeopjeon"])
        a.dismiss()
        assert not a.errors, a.errors


def test_wrong_then_retry():
    with App("iPhone 17") as a:
        a.start()
        a.page.click("#continue")
        seq = a.play("1-1", wrong=(0,))
        r = a.result()
        a.shot("retry-done.png", full=True)
        acc = a.page.inner_text(".tile.acc b")
        print("    sequence %s, accuracy tile %s, perfect %s" % (seq, acc, r["perfect"]))
        # 0번(객관식)을 틀림 → 본 문제(0, 1) 뒤에 0번을 다시
        assert seq == ["0", "1", "0r"], seq
        assert r["perfect"] is False and r["xp"] == 15, r     # 10 + 힌트 없이 5
        assert acc != "100%", acc
        assert "실수 없이 끝냈어요" not in a.page.inner_text(".screen.done")
        s = a.save()
        assert s["grading_results"]["1-1"]["perfect"] is False, s["grading_results"]
        a.dismiss()
        assert not a.errors, a.errors



def test_reduced_motion():
    q = """() => [...document.querySelectorAll('svg.dueogi .dueogi-body')].map(e => ({
        name: getComputedStyle(e).animationName,
        running: e.getAnimations().filter(x => x.playState === 'running').length }))"""
    with App("iPhone 17", reduced=True) as a:
        seen = {}
        seen["splash"] = a.js(q)
        a.start()
        seen["home"] = a.js(q)
        a.page.click("#continue")
        a.page.wait_for_selector(".card-view")
        seen["card"] = a.js(q)
        print("    %s" % {k: len(v) for k, v in seen.items()})
        bad = {k: v for k, v in seen.items() if any(x["running"] or x["name"] != "none" for x in v)}
        assert all(seen.values()), "no Dueogi found on some screen: %s" % seen
        assert not bad, bad
    # 대조: 동작 줄이기가 없으면 숨쉬기 움직임이 돈다(측정 방법이 맞는지)
    with App("iPhone 17") as a:
        v = a.js(q)
        assert any(x["running"] for x in v), v


def test_status_after_milestone():
    seed = {"saveVer": 1, "xp": 100, "yeopjeon": 0, "completed_lessons": [],
            "streak": {"days": 6, "best": 6, "lastGoalDate": today(1), "todayDate": today(), "todayXp": 0},
            "settings": {"sound": True, "dailyGoal": 20, "name": ""}}
    fails = []
    # 가) 레슨 완료로 7일 → 축하 창
    with App("iPhone 17", save=seed) as a:
        a.start()
        assert a.page.inner_text(".status .stat.flame b") == "6"
        a.page.click("#continue")
        a.play("1-1")
        a.page.wait_for_selector(".celebrate", timeout=3000)
        bars = a.js("() => [...document.querySelectorAll('.status .stat.flame b')].map(e => e.textContent)")
        tile = a.page.inner_text(".tile.flame b")
        a.shot("milestone-lesson.png")
        print("    lesson path: status bars behind overlay %s, done tile %s, overlay %r" % (
            bars, tile, a.page.inner_text(".celebrate .cel-title")))
        if any(b != "7" for b in bars):
            fails.append("lesson path: status bar shows %s while overlay open" % bars)
        if tile != "7":
            fails.append("lesson path: done tile %s" % tile)
        a.page.wait_for_timeout(GUARD_WAIT)
        a.page.click("#cel-ok")
        a.page.wait_for_selector(".celebrate", state="detached")
        a.dismiss()
        a.page.click("#home")
        a.page.wait_for_selector(".screen.home")
        a.dismiss()
        home = a.page.inner_text(".status .stat.flame b")
        if home != "7":
            fails.append("lesson path: home shows %s" % home)
        if a.errors:
            fails.append("lesson path errors: %s" % a.errors)
    # 나) 설정에서 목표를 낮춰 7일 → 축하 창 (상태 줄이 같은 화면에 있음; 실행 기록 작업 9 남은 경미)
    seed2 = dict(seed, streak=dict(seed["streak"], todayXp=12))
    with App("iPhone 17", save=seed2) as a:
        a.start()
        a.page.click('[data-go="settings"]')
        a.page.wait_for_selector(".screen.settings")
        a.page.click('[data-g="10"]')
        a.page.wait_for_selector(".celebrate", timeout=3000)
        a.page.wait_for_timeout(100)
        bars = a.js("() => [...document.querySelectorAll('.status .stat.flame b')].map(e => e.textContent)")
        a.shot("milestone-settings.png")
        print("    settings path: status bars behind overlay %s" % bars)
        if not bars or any(b != "7" for b in bars):
            fails.append("settings path: status bar shows %s while overlay open" % bars)
        a.page.wait_for_timeout(GUARD_WAIT)
        a.page.click("#cel-ok")
        a.page.wait_for_selector(".celebrate", state="detached")
        after = a.page.inner_text(".status .stat.flame b")
        if after != "7":
            fails.append("settings path: after closing shows %s" % after)
        if a.errors:
            fails.append("settings path errors: %s" % a.errors)
    assert not fails, "\n".join(fails)


# ---------------------------------------------------------------- 이어 하기 (v0.6.2 다)

# 시험용 레슨은 1-1 하나뿐이라 이어 하기도 1-1에서 본다(실제 레슨이 생기면 1-1을 끝낸 저장 + 1-2로 되돌려도 됨)
RESUME_LESSON = "1-1"
SEED_AFTER_11 = {"saveVer": 1, "xp": 0, "yeopjeon": 0, "completed_lessons": [], "current_lesson": "1-1",
                 "current_chapter": 1}


def _resume_rec(a):
    return a.js("() => JSON.parse(localStorage.getItem(%s))" % json.dumps(RESUME_KEY))


def _answer_items(a, items, n):
    """카드를 넘기고 터치 문제 n개를 맞힌다. 푼 문제 번호 목록"""
    done = []
    for _ in range(40):
        if len(done) >= n:
            return done
        a.page.wait_for_timeout(80)
        if a.page.query_selector(".card-view"):
            a.page.click("#act")
            continue
        if a.page.query_selector("article.item"):
            idx = a.which_item(items)
            a.answer_touch(items[idx])
            a.page.wait_for_selector("#result:not([hidden])")
            a.cont()
            done.append(idx)
    raise AssertionError("items not answered: %s" % done)


def _reload_to_prompt(a, lid):
    a.page.reload()
    a.page.wait_for_selector(".screen.splash #go", timeout=20_000)
    a.start()
    assert lid in a.page.inner_text("#continue")
    a.page.click("#continue")
    a.page.wait_for_selector(".modal .resume-ask", timeout=10_000)
    assert "하던 곳부터 이어서 할까요?" in a.page.inner_text(".modal")


def _strip_times(save):
    s = dict(save)
    s.pop("last_active_at", None)
    s["submission_logs"] = [{k: v for k, v in e.items() if k != "at"} for e in s.get("submission_logs", [])]
    return s


def test_resume_lesson():
    # 끊지 않은 판(같은 답: 전부 정답, 조립은 첫 제출에 정답)
    with App("iPhone 17", save=SEED_AFTER_11) as a:
        a.start()
        a.page.click("#continue")
        a.play(RESUME_LESSON)
        whole_r, whole_s = a.result(), a.save()
        a.dismiss()
    with App("iPhone 17", save=SEED_AFTER_11) as a:
        a.start()
        a.page.click("#continue")
        items = a.lesson(RESUME_LESSON)["items"]
        done = _answer_items(a, items, 1)
        a.page.wait_for_selector("article.item")
        on_screen = a.which_item(items)
        rec = _resume_rec(a)
        assert rec and rec["lessonId"] == RESUME_LESSON and rec["flow"]["answered"] == 1, rec
        # 새로고침 → 묻기 → 이어서 하기 → 같은 문제
        _reload_to_prompt(a, RESUME_LESSON)
        path = a.shot("resume-prompt-iphone-17.png")
        a.page.wait_for_timeout(GUARD_WAIT)
        a.page.click(".modal .btn.primary")
        a.page.wait_for_selector("article.item")
        assert a.which_item(items) == on_screen, (done, on_screen)
        assert a.page.inner_text(".lesson-tag") == RESUME_LESSON
        # 진행 막대: 이어서 연 직후에도 aria-valuenow만큼 차 있어야 함(v0.3.3 검토: 0%로 되돌아가던 회귀)
        a.page.wait_for_timeout(500)
        pb = a.page.evaluate("""() => { const b = document.querySelector('.lp-bar');
            return { now: Number(b.getAttribute('aria-valuenow')), w: b.firstElementChild.style.width }; }""")
        assert pb["now"] > 0 and pb["w"] == "%d%%" % pb["now"], pb
        # 조립 문제에서 카드 3장을 놓고 새로고침 → 같은 카드가 같은 차례로
        bi = next(x for x in items if x["type"] == "build")
        a.page.wait_for_selector("#bbank button.bcard")
        part = bi["cards"][:3]
        a.place(part)
        rec = _resume_rec(a)
        assert rec["item"] and len(rec["item"]["line"]) == 3, rec and rec["item"]
        _reload_to_prompt(a, RESUME_LESSON)
        a.page.click(".modal .btn.primary")
        a.page.wait_for_selector("#bline button.bcard")
        assert a.line_texts() == part, a.line_texts()
        # 끝까지 → 보상이 끊지 않은 판과 같음
        a.play(RESUME_LESSON)
        r, s = a.result(), a.save()
        print("    resumed: xp +%s yeopjeon +%s perfect %s | whole: xp +%s yeopjeon +%s perfect %s | prompt %s" % (
            r["xp"], r["totalYeopjeon"], r["perfect"], whole_r["xp"], whole_r["totalYeopjeon"], whole_r["perfect"], path))
        assert r == whole_r, (r, whole_r)
        assert _strip_times(s) == _strip_times(whole_s)
        assert _resume_rec(a) is None
        a.dismiss()
        assert not a.errors, a.errors

def test_resume_decline():
    with App("iPhone 17", save=SEED_AFTER_11) as a:
        a.start()
        a.page.click("#continue")
        items = a.lesson(RESUME_LESSON)["items"]
        _answer_items(a, items, 1)
        assert _resume_rec(a) is not None
        _reload_to_prompt(a, RESUME_LESSON)
        a.page.click(".modal .btn:not(.primary)")       # 처음부터
        a.page.wait_for_selector(".card-view")
        assert "오늘의 목표" in a.page.inner_text(".card-view")   # 첫 카드
        assert _resume_rec(a) is None
        # 카드 하나 넘기면 다시 기록 → 그만두기로 지움
        a.page.click("#act")
        a.page.wait_for_timeout(150)
        assert _resume_rec(a) is not None
        a.page.click("#quit")
        a.page.wait_for_selector(".modal")
        a.page.click(".modal .btn:not(.primary)")       # 그만두기
        a.page.wait_for_selector(".screen.home")
        assert _resume_rec(a) is None
        # 다시 들어가도 묻지 않음
        a.page.click("#continue")
        a.page.wait_for_selector(".card-view")
        assert not a.page.query_selector(".modal")
        assert not a.errors, a.errors


# ---------------------------------------------------------------- 실행

# ---------------------------------------------------------------- 심화 (v0.7 작업 1)

def _adv_classes(a, chapter):
    return a.js("(n) => [1, 2, 3].map((k) => document.querySelector(`.star-node[data-lesson='${n}-A${k}']`)?.className || null)", chapter)


def test_advanced_branch():
    url = real_url()
    ch1 = ["1-%d" % k for k in range(1, 6)]
    seed = {"saveVer": 1, "xp": 120, "yeopjeon": 0, "completed_lessons": ch1, "current_lesson": "2-1", "current_chapter": 2,
            "grading_results": {k: {"perfect": True, "attempts": 1} for k in ch1}, "outfits": ["basic"], "outfit": "basic"}
    with App("iPhone 17", save=seed, url=url) as a:
        a.start()
        # 학습 길: 1장 별 3개 열림, 2장 별 3개 잠김, 지금 레슨 2-1
        c1, c2 = _adv_classes(a, 1), _adv_classes(a, 2)
        assert all(c and "open" in c for c in c1), c1
        assert all(c and "locked" in c for c in c2), c2
        assert "current" in a.page.get_attribute('.node[data-lesson="2-1"]', "class")
        assert "2-1" in a.page.inner_text("#continue")
        a.js("() => document.querySelector(`.star-node[data-lesson='1-A1']`).scrollIntoView({ block: 'center' })")
        a.page.wait_for_timeout(200)
        a.shot("adv-home.png")
        m = measure(a, "home-adv")
        assert not m["problems"] and not m["small"], m
        # 잠긴 별: 열리지 않음
        a.page.click(".star-node[data-lesson='2-A1']")
        a.page.wait_for_timeout(300)
        assert a.page.query_selector(".screen.home"), "locked advanced star must not open"
        # 1-A1 풀기(첫 문제 한 번 틀림 → 실수 없음 아님, 힌트 없이 통과)
        a.page.click(".star-node[data-lesson='1-A1']")
        a.page.wait_for_selector(".screen.lesson")
        a.play("1-A1", wrong=(0,))
        r = a.result()
        s = a.save()
        title = a.page.inner_text(".done-hero h1")
        print("    advanced: %s xp +%s, lessonYeopjeon %s, perfect %s, hintfree %s, badges %s" % (
            title, r["xp"], r["lessonYeopjeon"], r["perfect"], r["hintFreeBuild"], r["newBadges"]))
        assert title == "1-A1 심화 완료!", title
        assert r["firstTime"] and not r["perfect"] and r["hintFreeBuild"], r
        assert r["xp"] == 15 + 5 and r["lessonYeopjeon"] == 15, r
        assert "advanced1" in r["newBadges"], r["newBadges"]
        assert "심화 첫걸음" in a.page.inner_text(".screen.done")
        assert "1-A1" in s["completed_lessons"] and s["current_lesson"] == "2-1" and s["current_chapter"] == 2, s
        a.shot("adv-done.png")
        a.dismiss()
        a.page.click("#home")
        a.page.wait_for_selector(".screen.home")
        a.dismiss()
        c1 = _adv_classes(a, 1)
        assert "done" in c1[0] and "open" in c1[1] and "open" in c1[2], c1
        assert "2-1" in a.page.inner_text("#continue"), "current lesson stays 2-1"
        # 설정: 「심화 1/3」, 펼치면 「심화」 아래 3개
        a.page.click('[data-go="settings"]')
        a.page.wait_for_selector(".screen.settings")
        row = a.page.query_selector('.ch-row[aria-controls="ch-1"]')
        assert "심화 1/3" in row.inner_text(), row.inner_text()
        plain = a.js("() => (window.__dueogi.app.chapters.find((c) => !(c.advanced || []).length) || {}).id")
        assert plain, "need a chapter without ADVANCED"
        assert a.page.query_selector('.ch-row[aria-controls="ch-%d"] .ch-adv' % plain) is None, "chapter without ADVANCED shows no 심화 count"
        assert "심화 0/3" in a.page.inner_text('.ch-row[aria-controls="ch-2"]')
        assert "레슨 중 5개 완료" in a.page.inner_text(".course-sum"), a.page.inner_text(".course-sum")
        row.click()
        a.page.wait_for_selector("#ch-1:not([hidden])")
        assert a.page.inner_text("#ch-1 .ch-adv-head").startswith("심화")
        assert a.page.eval_on_selector_all("#ch-1 .ls.adv", "es => es.map(e => e.className)") == ["ls adv done", "ls adv open", "ls adv open"]
        a.js("() => document.querySelector('#ch-1').scrollIntoView({ block: 'start' })")
        a.page.wait_for_timeout(150)
        a.shot("adv-settings.png")
        m = measure(a, "settings-adv")
        assert not m["problems"] and not m["small"], m
        # 배지: 심화가 있으면 16개 모두(판정 R49)
        a.page.click('[data-go="badges"]')
        a.page.wait_for_selector(".screen.badges")
        got_badges = len(a.save()["badges"])
        assert re.sub(r"\s+", " ", a.page.inner_text(".page-title")).strip() == "배지 %d/18" % got_badges, a.page.inner_text(".page-title")
        assert "끝낸 심화" in a.page.inner_text(".stat-grid")
        a.shot("adv-badges.png", full=True)
        m = measure(a, "badges-adv")
        assert not m["problems"] and not m["small"], m
        assert not a.errors, a.errors


def _main_ids(upto):
    return ["%d-%d" % (n, k) for n in range(1, upto + 1) for k in range(1, 6)]


def test_advanced_7():
    """v0.4: 7장 평가까지 통과한 저장 → 7장 심화 별 셋이 열리고 7-A1을 끝까지 풂(지금 레슨은 8-1 그대로)"""
    url = real_url()
    done = _main_ids(7)
    seed = {"saveVer": 1, "xp": 900, "yeopjeon": 0, "completed_lessons": done, "current_lesson": "8-1", "current_chapter": 8,
            "grading_results": {k: {"perfect": True, "attempts": 1} for k in done}, "outfits": ["basic"], "outfit": "basic"}
    with App("iPhone 17", save=seed, url=url) as a:
        a.start()
        c7, c8 = _adv_classes(a, 7), _adv_classes(a, 8)
        assert all(c and "open" in c for c in c7), c7
        assert all(c and "locked" in c for c in c8), c8
        a.js("() => document.querySelector(`.star-node[data-lesson='7-A1']`).scrollIntoView({ block: 'center' })")
        a.page.wait_for_timeout(200)
        a.shot("adv7-home.png")
        m = measure(a, "home-adv7")
        assert not m["problems"] and not m["small"], m
        a.page.click(".star-node[data-lesson='7-A1']")
        a.page.wait_for_selector(".screen.lesson")
        a.play("7-A1")
        r = a.result()
        s = a.save()
        title = a.page.inner_text(".done-hero h1")
        print("    7-A1: %s xp +%s, lessonYeopjeon %s, badges %s" % (title, r["xp"], r["lessonYeopjeon"], r["newBadges"]))
        assert title == "7-A1 심화 완료!", title
        assert r["firstTime"] and r["perfect"] and r["xp"] == 15 + 5 + 5 and r["lessonYeopjeon"] == 15 + 5, r  # 심화 15 + 실수 없음·힌트 없음 보너스
        assert "7-A1" in s["completed_lessons"] and s["current_lesson"] == "8-1" and s["current_chapter"] == 8, s
        a.shot("adv7-done.png")
        assert not a.errors, a.errors


def test_advanced_path_12():
    """v0.4: 12장까지 통과한 저장 → 홈 학습 길에 7~12장 심화 별 18개(열림)와 「심화 0/3」 캡션, 넘침 없음"""
    url = real_url()
    done = _main_ids(12)
    seed = {"saveVer": 1, "xp": 2000, "yeopjeon": 0, "completed_lessons": done, "current_lesson": "13-1", "current_chapter": 13,
            "grading_results": {k: {"perfect": True, "attempts": 1} for k in done}, "outfits": ["basic"], "outfit": "basic"}
    with App("iPhone 17", save=seed, url=url) as a:
        a.start()
        for n in range(7, 13):
            c = _adv_classes(a, n)
            assert all(x and "open" in x for x in c), (n, c)
        assert all(x and "locked" not in x for n in range(1, 13) for x in _adv_classes(a, n))
        assert a.js("() => document.querySelectorAll('.star-node').length") == 36, "1~12장 심화 별 36개"
        caps = a.js("() => [...document.querySelectorAll('.adv-cap')].map((e) => e.textContent.trim())")
        assert len(caps) == 12 and all(c == "심화 0/3" for c in caps), caps
        for n in (7, 9, 12):
            a.js("(n) => document.querySelector(`.star-node[data-lesson='${n}-A2']`).scrollIntoView({ block: 'center' })", n)
            a.page.wait_for_timeout(200)
            a.shot("adv-path12-ch%d.png" % n)
            m = measure(a, "home-path12-ch%d" % n)
            assert not m["problems"] and not m["small"], m
        assert not a.errors, a.errors


# ---------------------------------------------------------------- 「새 내용」 점 (v0.7.1 작업 1)

_upd_env = {}


UPD_VER = "v0.1.1"   # 시험용 보강 판 이름(실제 판은 v0.1)


def _lessons_with_updated(dst, updated):
    """data/lessons를 dst에 복사하고 레슨 머리 `id: "N-k", chapter: N,` 뒤에 updated: "판"을 끼운다(시험용, 앱 코드는 그대로)"""
    src = os.path.join(ROOT, "data", "lessons")
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    for lid, ver in updated.items():
        n = lid.split("-")[0]
        path = os.path.join(dst, "ch%s.js" % n)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        head = 'id: "%s", chapter: %s,' % (lid, n)
        assert text.count(head) == 1, "lesson head %r not found once in %s" % (head, path)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace(head, '%s updated: "%s",' % (head, ver)))
    return dst


def upd_url():
    """실제 레슨(data/lessons)의 1-2에 updated(UPD_VER)를 단 빌드를 따로 띄운다(실제 보강 내용이 없어도 점·기록을 시험)."""
    if _upd_env:
        return _upd_env["url"]
    env()
    lessons = _lessons_with_updated(os.path.join(OUT, "lessons-upd"), {"1-2": UPD_VER})
    dist = os.path.join(OUT, "dist-upd")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "build.py"), "--out", dist, "--lessons-dir", lessons],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, "build.py (updated fixture) failed:\n" + r.stdout + r.stderr
    httpd = _Server(("127.0.0.1", 0), functools.partial(_Handler, directory=dist))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    atexit.register(httpd.shutdown)
    _upd_env["url"] = "http://127.0.0.1:%d/" % httpd.server_address[1]
    return _upd_env["url"]


def _dots(a):
    return a.js("() => [...document.querySelectorAll('.screen.home .new-dot')].map((d) => d.dataset.for)")


def test_new_content_dot():
    url = upd_url()
    done = ["1-1", "1-2"]
    seed = {"saveVer": 1, "xp": 40, "yeopjeon": 30, "completed_lessons": done, "current_lesson": "1-3", "current_chapter": 1,
            "grading_results": {k: {"perfect": True, "attempts": 1} for k in done}}
    with App("iPhone 17", save=seed, url=url) as a:
        a.start()
        assert _dots(a) == ["1-2"], _dots(a)
        dot = a.page.query_selector('.new-dot[data-for="1-2"]')
        assert dot.get_attribute("aria-label") == "새 내용 있음" and dot.get_attribute("role") == "img"
        assert "새 내용 있음" in a.page.get_attribute('.node[data-lesson="1-2"]', "aria-label")
        assert "새 내용" not in (a.page.get_attribute('.node[data-lesson="1-1"]', "aria-label") or "")
        a.js("() => document.querySelector('.node[data-lesson=\"1-2\"]').scrollIntoView({ block: 'center' })")
        a.page.wait_for_timeout(200)
        # 점이 노드 누르기를 가리지 않음: 노드 가운데·점 자리를 누르면 노드가 받는다, 노드 크기 그대로
        box = a.page.query_selector('.node[data-lesson="1-2"]').bounding_box()
        assert round(box["width"]) == 68 and round(box["height"]) == 68, box
        hit = a.js("([x, y]) => document.elementFromPoint(x, y)?.closest('.node')?.dataset.lesson || null",
                   [box["x"] + box["width"] / 2, box["y"] + box["height"] / 2])
        assert hit == "1-2", hit
        db = dot.bounding_box()
        under = a.js("([x, y]) => document.elementFromPoint(x, y)?.closest('.new-dot') ? 'dot' : 'other'",
                     [db["x"] + db["width"] / 2, db["y"] + db["height"] / 2])
        assert under == "other", "dot must not take taps (pointer-events: none)"
        a.shot("v071-new-dot-home.png")
        m = measure(a, "home-new-dot")
        assert not m["problems"] and not m["small"], m
        # 설정 학습 내용: 1장을 펼치면 1-2 줄에 점
        a.page.click('[data-go="settings"]')
        a.page.wait_for_selector(".screen.settings")
        a.page.click('.ch-row[aria-controls="ch-1"]')
        a.page.wait_for_selector("#ch-1:not([hidden])")
        rows = a.page.eval_on_selector_all("#ch-1 .ls", "es => es.map(e => !!e.querySelector('.new-dot'))")
        assert rows[:3] == [False, True, False], rows
        a.js("() => document.querySelector('#ch-1 .new-dot').scrollIntoView({ block: 'center' })")
        a.page.wait_for_timeout(150)
        a.shot("v071-new-dot-settings.png")
        m = measure(a, "settings-new-dot")
        assert not m["problems"] and not m["small"], m
        # 다시 하기 → 끝까지 → 점 사라짐, 완료 화면은 평소 다시 하기와 같음
        a.page.click('[data-go="home"]')
        a.page.wait_for_selector(".screen.home")
        a.page.click('[data-lesson="1-2"]')
        a.page.wait_for_selector(".modal .btn.primary")
        a.page.click(".modal .btn.primary")
        a.page.wait_for_selector(".screen.lesson")
        a.play("1-2")
        r = a.result()
        s = a.save()
        assert r["xp"] == 10 and r["lessonYeopjeon"] == 0 and not r["firstTime"], r
        assert s["seen_updates"] == {"1-2": UPD_VER}, s.get("seen_updates")
        assert s["completed_lessons"] == done and s["saveVer"] == 1, s
        text = a.page.inner_text(".screen.done")
        assert "다시 하기라서" in text and "새 내용" not in text, text
        a.dismiss()
        a.page.click("#home")
        a.page.wait_for_selector(".screen.home")
        a.dismiss()
        assert _dots(a) == [], _dots(a)
        assert "새 내용" not in a.page.get_attribute('.node[data-lesson="1-2"]', "aria-label")
        a.js("() => document.querySelector('.node[data-lesson=\"1-2\"]').scrollIntoView({ block: 'center' })")
        a.page.wait_for_timeout(200)
        a.shot("v071-new-dot-after-replay.png")
        # 새로 불러도 그대로(저장됨)
        a.page.reload()
        a.page.wait_for_selector(".screen.splash #go", timeout=20_000)
        a.start()
        assert _dots(a) == [], _dots(a)
        assert not a.errors, a.errors



def _updated_lessons_in_data():
    """data/lessons/ch*.js 에서 `updated: "v…"` 가 달린 레슨 id 목록(본 과정·심화 모두). v0.5.1: 1-4가 v0.2 → v0.5.1로 바뀌어 판 이름은 가리지 않는다"""
    ids = []
    d = os.path.join(ROOT, "data", "lessons")
    for f in sorted(os.listdir(d)):
        if not re.fullmatch(r"ch\d+\.js", f):
            continue
        with open(os.path.join(d, f), encoding="utf-8") as fh:
            for m in re.finditer(r'id:\s*"(\d+-A?\d+)"[^\n]*?updated:\s*"v\d+\.\d+(?:\.\d+)?"', fh.read()):
                ids.append(m.group(1))
    return ids


def test_old_save_sees_new_content_dot():
    """v0.1.x 모양 저장(1장 본 과정을 모두 끝냄, 심화 0개, seen_updates 없음)으로 열어도 오류 0,
    「새 내용」 점은 updated가 달린 끝낸 레슨에만(홈·설정), 심화 별에는 없음. 점은 끝낸 레슨에만 켜지므로 1장 밖(9-4·10-1·16-1, v0.5.1)은 빼고 본다"""
    done = ["1-%d" % k for k in range(1, 6)]
    want = [x for x in _updated_lessons_in_data() if x in done]
    assert want, "data/lessons 1장에 updated 레슨이 하나도 없음"
    seed = {"saveVer": 1, "xp": 120, "yeopjeon": 30, "completed_lessons": done, "current_lesson": "2-1", "current_chapter": 2,
            "grading_results": {k: {"perfect": True, "attempts": 1} for k in done}}
    with App("iPhone 17", save=seed, url=real_url()) as a:
        a.start()
        got = _dots(a)
        print("    updated lessons in data (done): %s, dots on home: %s" % (want, got))
        assert sorted(got) == sorted(want), (got, want)
        ch1_flags = [("1-%d" % k) in want for k in range(1, 6)]
        assert any(ch1_flags), "need at least one updated lesson in chapter 1 main course"
        for k, flag in enumerate(ch1_flags, 1):
            label = a.page.get_attribute('.node[data-lesson="1-%d"]' % k, "aria-label") or ""
            assert ("새 내용 있음" in label) == flag, ("1-%d" % k, flag, label)
        assert a.js("() => document.querySelectorAll('.star-node .new-dot').length") == 0, "advanced stars must have no dot"
        assert all("open" in c for c in _adv_classes(a, 1)), _adv_classes(a, 1)
        assert "2-1" in a.page.inner_text("#continue")
        a.page.click('[data-go="settings"]')
        a.page.wait_for_selector(".screen.settings")
        a.page.click('.ch-row[aria-controls="ch-1"]')
        a.page.wait_for_selector("#ch-1:not([hidden])")
        rows = a.page.eval_on_selector_all("#ch-1 .ls:not(.adv)", "es => es.map(e => !!e.querySelector('.new-dot'))")
        assert rows[:5] == ch1_flags, (rows, ch1_flags)
        assert a.page.eval_on_selector_all("#ch-1 .ls.adv .new-dot", "es => es.length") == 0
        assert "심화 0/3" in a.page.inner_text('.ch-row[aria-controls="ch-1"]')
        s = a.save()
        assert s["saveVer"] == 1 and s["completed_lessons"] == done, s
        assert not a.errors, a.errors


# ---------------------------------------------------------------- 매일 도전 (리아 v0.9 작업 2 → 두억이 작업 11)

DAILY_JS = "() => { const l = window.__dueogi.app.dailyLesson; return l ? l.items : null; }"


def _daily_card(a):
    return a.js("""() => { const c = document.querySelector('.panel.daily'); if (!c) return null;
      const b = c.querySelector('#daily');
      return { cls: c.className, text: c.innerText, btn: b ? b.innerText.trim() : null, disabled: b ? b.disabled : null,
               on: c.querySelectorAll('.d-dot.on').length, dots: c.querySelectorAll('.d-dot').length,
               first: [...document.querySelector('main').children].filter((e) => !e.classList.contains('sr'))[0] === c }; }""")


def _daily_answer_one(a, shots):
    """도전 화면의 지금 문제 하나를 맞게 풀고 「계속」. 돌려줌: 문제 종류"""
    a.page.wait_for_selector("article.item", timeout=ENGINE_READY_MS)
    items = a.js(DAILY_JS)
    idx = a.which_item(items)
    it = items[idx]
    if it["type"] == "build":
        a.page.wait_for_selector("#bbank button.bcard")
        if "build" in shots:
            a.shot(shots.pop("build"))
        a.solve_build(it)
    else:
        assert a.page.query_selector(".tag.daily"), "daily tag missing"
        if it["type"] == "choice":
            # 틀 객관식: 보기는 실제로 돌린 결과 표(오답 SQL이 오류면 「오류가 나요」 글자), 정답 SQL이 문제에 보임
            n_sql = sum(1 for o in it["options"] if isinstance(o, dict))
            a.page.wait_for_function("(n) => document.querySelectorAll('.opt .rtable').length === n", arg=n_sql, timeout=ENGINE_READY_MS)
            code = a.page.inner_text("article.item > pre.code")
            assert code.strip() == it["code"].strip() and it["options"][it["answer"]]["sql"] == it["code"], (code, it)
            # 표는 들고 온 결과로 바로 그림: 다시 채울 자리(data-sql 있는 .sql-result)가 없고, 보기에 SQL 글자가 없음
            assert a.js("() => document.querySelectorAll('.opt .sql-result[data-sql]').length") == 0
            assert all("SELECT" not in o["text"] for o in a.js(SQL_CHOICE_JS))
            if "choice" in shots:
                a.shot(shots.pop("choice"))
        elif "blank" in shots:
            a.shot(shots.pop("blank"))
        a.answer_touch(it)
        a.page.wait_for_selector("#result:not([hidden])")
    if it["type"] == "choice":   # 맞힌 결과 창에는 정답 줄이 없다(틀린 경우의 정답 표는 test_lesson_wrong_option)
        res = a.page.inner_text("#result")
        # v0.5.1: 「SELECT」 낱말만 찾으면 해설 글(3장 틀 「… 표는 SELECT가 달라요」)에도 걸려 날짜마다 실패했다 → 문제 SQL 자체가 다시 나오는지 본다
        assert " ".join(it["code"].split()) not in " ".join(res.split()), "feedback must not repeat the question SQL: %r" % res
    assert a.cont(), "daily item %d (%s) judged wrong" % (idx, it["type"])
    return it["type"]


def test_daily_challenge():
    with App("iPhone 17") as a:   # 새 저장: 잠긴 카드
        a.start()
        c = _daily_card(a)
        assert c and "locked" in c["cls"] and "1장을 끝내면 열려요" in c["text"] and c["btn"] is None, c
        assert a.save()["daily"]["picks"] == [], "no picks before chapter 1"
        assert not a.errors, a.errors

    # 시험용 1장은 레슨 2개(1-1·1-2)와 틀 2개(1-T1 객관식, 1-T2 빈자리) — 1장을 끝내면 도전이 열림
    done12 = ["1-1", "1-2"]
    base = {"saveVer": 1, "completed_lessons": done12, "current_chapter": 1, "current_lesson": "1-2",
            "settings": {"sound": False, "dailyGoal": 10, "name": ""}}
    with App("iPhone 17", save=base) as a:
        a.start()
        c = _daily_card(a)
        assert c and c["first"] and "daily new" in c["cls"] and c["btn"] == "시작" and c["on"] == 0 and c["dots"] == 3, c
        assert "첫 도전" in c["text"], c["text"]
        assert a.js("() => window.scrollY") == 0, "home must stay at the top while today's challenge is open"
        a.shot("daily-home.png")
        box = a.page.eval_on_selector("#daily", "e => { const r = e.getBoundingClientRect(); return [r.width, r.height]; }")
        assert box[0] >= 44 and box[1] >= 44, box
        m = measure(a, "home-daily")
        assert not m["problems"], m["problems"]
        assert not [x for x in m["small"] if "daily" in x], m["small"]
        s0 = a.save()
        picks = s0["daily"]["picks"]
        assert s0["daily"]["date"] == today() and len(picks) == 3, s0["daily"]
        assert [p["kind"] for p in picks] == ["tpl", "tpl", "build"], picks
        assert all(p["chapter"] == 1 for p in picks), picks
        assert sorted(p["id"] for p in picks[:2]) == ["1-T1", "1-T2"], picks
        assert picks[2]["lesson"] in done12, picks
        xp0, yeopjeon0 = s0["xp"], s0["yeopjeon"]

        a.wait_engine()
        a.page.click("#daily")
        shots = {"choice": "daily-choice.png", "blank": "daily-blank.png", "build": "daily-build.png"}
        kinds = [_daily_answer_one(a, shots)]
        a.page.wait_for_selector("article.item")
        s1 = a.save()
        assert s1["daily"]["done"] == [0], s1["daily"]

        # 새로고침(같은 날) → 같은 문제, 「이어서」, 점 1
        a.page.reload()
        a.page.wait_for_selector(".screen.splash #go", timeout=20_000)
        a.start()
        c = _daily_card(a)
        assert c["btn"] == "이어서" and c["on"] == 1 and "partial" in c["cls"], c
        assert a.save()["daily"]["picks"] == picks, "same picks after reload"
        a.wait_engine()
        a.page.click("#daily")
        for _ in range(2):
            kinds.append(_daily_answer_one(a, shots))
        assert sorted(kinds) == ["blank", "build", "choice"], kinds
        a.page.wait_for_selector(".screen.done", timeout=10_000)
        a.page.wait_for_timeout(300)
        title = a.page.inner_text(".done-hero h1")
        assert title == "오늘의 도전 완료!", title
        assert "도전 1일째" in a.page.inner_text(".daily-done"), a.page.inner_text(".daily-done")
        assert a.page.inner_text(".tile.xp b") == "+15"
        a.shot("daily-done.png", full=True)
        r = a.result()
        s2 = a.save()
        assert r["mode"] == "daily" and r["xp"] == 15 and r["lessonYeopjeon"] == 10, r
        assert s2["xp"] == xp0 + 15, (s2["xp"], xp0)
        assert s2["yeopjeon"] == yeopjeon0 + 10 + r["questYeopjeon"] + r["milestoneYeopjeon"], (s2["yeopjeon"], yeopjeon0, r)
        assert s2["daily"]["streak"] == 1 and s2["daily"]["last_done_date"] == today() and s2["daily"]["done"] == [0, 1, 2], s2["daily"]
        assert s2["streak"]["todayXp"] >= 15 and s2["streak"]["lastGoalDate"] == today(), s2["streak"]
        assert s2["completed_lessons"] == done12, "daily does not change course progress"

        a.page.click("#home")
        a.page.wait_for_selector(".screen.home")
        c = _daily_card(a)
        assert c["btn"] == "완료됨" and c["disabled"] and c["on"] == 3 and "도전 1일째" in c["text"], c
        a.js("() => window.scrollTo(0, 0)")
        a.shot("daily-home-done.png")
        a.page.reload()
        a.page.wait_for_selector(".screen.splash #go", timeout=20_000)
        a.start()
        c = _daily_card(a)
        assert c["btn"] == "완료됨" and c["disabled"], c
        assert a.save()["daily"]["picks"] == picks
        assert not a.errors, a.errors


def test_daily_no_engine():
    """sql-wasm.wasm을 못 받음 → 틀 보기를 만들 수 없음 → 「SQL 실행기를 깨우는 중에 문제가 생겼어요」 + 다시 시도(푼 기록 그대로)"""
    base = {"saveVer": 1, "completed_lessons": ["1-1", "1-2"], "current_chapter": 1, "current_lesson": "1-2",
            "settings": {"sound": False, "dailyGoal": 10, "name": ""}}
    with App("iPhone 17", save=base, block=("**/sql-wasm.wasm",)) as a:
        a.page.wait_for_function("() => window.__dueogi.ctx.sql.status === 'failed'", timeout=20_000)
        a.start()
        a.page.click("#daily")
        a.page.wait_for_selector(".lesson-wait[data-state=error]", timeout=ENGINE_READY_MS)
        assert a.page.get_attribute(".lesson-wait", "data-kind") == "engine"
        text = a.page.inner_text(".lesson-wait")
        assert "SQL 실행기" in text and "Python" not in text, text
        assert a.page.is_visible("#retry")
        a.shot("daily-no-engine.png")
        assert a.save()["daily"]["done"] == [], "nothing recorded as solved"


# ---------------------------------------------------------------- 카드 조립 (두억이 작업 6)

CARD_JS = """() => {
  const box = (e) => { const r = e.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; };
  const cards = [...document.querySelectorAll('#bbank .bcard, #bline .bcard')].filter((e) => !e.classList.contains('slot'));
  return { sizes: cards.map(box), ko: [...document.querySelectorAll('#bbank button.bcard')].map((b) => [b.dataset.text, (b.querySelector('.bc-ko') || {}).textContent || null]) };
}"""

TABLE_JS = """(sel) => { const t = document.querySelector(sel); if (!t) return null;
  const sc = t.querySelector('.rt-scroll');
  return { heads: [...t.querySelectorAll('thead th')].map((th) => th.innerText.replace(/\\n/g, '/')),
           rows: t.querySelectorAll('tbody tr').length, foot: t.querySelector('.rt-foot').innerText,
           scrollW: sc.scrollWidth, clientW: sc.clientWidth }; }"""


def _shot_dir():
    d = os.path.join(ROOT, ".superpowers", "sdd", "2026-11-05-두억이와-SQL-v0.1", "shots")
    os.makedirs(d, exist_ok=True)
    return d


def test_build_solve():
    shots = []
    with App("iPhone 17") as a:
        a.start()
        a.page.click("#continue")
        items = _to_build(a)
        it = next(x for x in items if x["type"] == "build")
        a.wait_engine()
        assert not a.page.is_visible("#engchip"), "engine ready → no waiting chip"
        # 카드: 높이 44px 이상, 표·열 이름 카드에는 한글 뜻
        c = a.js(CARD_JS)
        assert c["sizes"] and all(h >= 44 and w >= 44 for w, h in c["sizes"]), c["sizes"]
        ko = dict(c["ko"])
        assert ko["items"] == "물건" and ko["name"] == "이름" and ko["customers"] == "손님" and ko["SELECT"] is None, ko
        a.shot("build-before.png")
        shutil.copy(os.path.join(OUT, "build-before.png"), os.path.join(_shot_dir(), "build-1-before-run.png"))
        shots.append("build-1-before-run.png")
        # 카드를 놓아도 더미의 다른 카드 자리는 그대로(빈 칸이 남음)
        before = a.js("() => [...document.querySelectorAll('#bbank .bcard')].map((e) => Math.round(e.getBoundingClientRect().left))")
        a.tap_card("SELECT")
        after = a.js("() => [...document.querySelectorAll('#bbank .bcard')].map((e) => Math.round(e.getBoundingClientRect().left))")
        assert before == after, (before, after)
        assert a.page.query_selector("#bbank .bcard.slot"), "placed card leaves an empty slot"
        a.page.click("#bline button.bcard")
        assert a.line_texts() == []

        wrong = ["SELECT", "name", ",", "price", "FROM", "items", "WHERE", "price", "<", "200"]
        # 1) 틀린 조건으로 「실행」 → 결과 표(35행), 열 이름 아래 한글 뜻. 채점에는 영향 없음
        a.place(wrong)
        a.build_press("run")
        a.page.wait_for_selector("#console .rtable")
        t = a.js(TABLE_JS, "#console .rtable")
        print("    run table: heads %s rows %s foot %r" % (t["heads"], t["rows"], t["foot"]))
        assert t["heads"] == ["name/이름", "price/값(엽전)"] and t["rows"] == 35 and "35행" in t["foot"], t
        a.js("() => { const e = document.querySelector('#console'); window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 160); }")
        a.page.wait_for_timeout(150)
        a.shot("build-run-table.png")
        shutil.copy(os.path.join(OUT, "build-run-table.png"), os.path.join(_shot_dir(), "build-2-after-run-table.png"))
        shots.append("build-2-after-run-table.png")
        m = measure(a, "build-run")
        assert not m["problems"] and not m["small"], m
        # 2) 없는 열(customers에는 price가 없음) 실행 → 오류 설명(hadError)
        a.place(["SELECT", "name", ",", "price", "FROM", "customers"])
        a.build_press("run")
        a.page.wait_for_selector("#console .err-panel")
        err = a.page.inner_text("#console .err-panel")
        assert "no such column: price" in err and "열은 이 표에 없어" in err, err
        # 3) 틀린 제출 → 내 결과·기대 결과 나란히(좁은 화면은 위아래), 결과 창 없음
        a.place(wrong)
        a.build_press("submit")
        a.page.wait_for_selector("#console .cmp")
        assert a.page.is_hidden("#result"), "wrong submit keeps the question open"
        mine, exp = a.js(TABLE_JS, ".cmp-col:nth-child(1) .rtable"), a.js(TABLE_JS, ".cmp-col:nth-child(2) .rtable")
        assert mine["rows"] == 35 and mine["rows"] > 6 and "35행" in mine["foot"], mine   # 50행까지 모두(앞 몇 행만 아님)
        assert exp["rows"] == 5 and "5행" in exp["foot"], exp
        # 비교 표 상자는 높이 제한 + 상자 안 세로 스크롤, 머리 줄은 상자 안에 붙어 있음
        box = a.js("""() => { const sc = document.querySelector('.cmp-col:nth-child(1) .rt-scroll');
          const r0 = sc.getBoundingClientRect(); sc.scrollTop = 200;
          const th = sc.querySelector('thead th').getBoundingClientRect(); const out = { h: r0.height, vh: innerHeight,
            scrollH: sc.scrollHeight, oy: getComputedStyle(sc).overflowY, headTop: Math.round(th.top - sc.getBoundingClientRect().top) };
          sc.scrollTop = 0; return out; }""")
        assert box["oy"] == "auto" and box["h"] <= box["vh"] * 0.3 + 1 and box["scrollH"] > box["h"], box
        assert abs(box["headTop"]) <= 3, "sticky header stays at the top of the box: %s" % box
        assert "제출 1번째" in a.page.inner_text("#console")
        stacked = a.js("() => { const c = [...document.querySelectorAll('.cmp-col')].map((e) => e.getBoundingClientRect()); return c[1].top >= c[0].bottom - 1; }")
        assert stacked, "iPhone width: my result above expected result"
        # 앱이 스스로 비교 표로 내려 준 화면 그대로 본다(시험이 따로 스크롤하지 않음)
        a.page.wait_for_timeout(250)
        # 비교로 내려온 화면에서 기대 결과 표의 머리가 아래 고정 줄(실행·제출) 위에 보여야 한다
        # 틀린 까닭 줄(h3)이 화면 안(위 머리 줄 아래, 아래 실행·제출 줄 위)에 다 보이고, 기대 결과 표 머리도 아래 줄 위에
        vis = a.js("""() => { const r = (sel) => document.querySelector(sel).getBoundingClientRect();
          const why = r('#console .err-panel h3'), mine = r('.cmp-col:nth-child(1) .rt-scroll'), th = r('.cmp-col:nth-child(2) thead');
          return { top: Math.round(r('.lesson-top').bottom), foot: Math.round(r('#foot').top),
                   whyTop: Math.round(why.top), whyBottom: Math.round(why.bottom), mineBottom: Math.round(mine.bottom),
                   expHeadTop: Math.round(th.top), expHeadBottom: Math.round(th.bottom) }; }""")
        print("    compare: box %dpx of %dpx viewport | header %d, reason %d-%d, my box ends %d, expected head %d-%d, action bar %d" % (
            box["h"], box["vh"], vis["top"], vis["whyTop"], vis["whyBottom"], vis["mineBottom"], vis["expHeadTop"], vis["expHeadBottom"], vis["foot"]))
        assert vis["whyTop"] >= vis["top"] and vis["whyBottom"] <= vis["foot"], "reason line fully visible: %s" % vis
        assert vis["mineBottom"] <= vis["foot"], "my result box above the action bar: %s" % vis
        assert vis["expHeadTop"] < vis["foot"] and vis["expHeadBottom"] <= vis["foot"], "expected table header above the action bar: %s" % vis
        a.shot("build-wrong-compare.png")
        shutil.copy(os.path.join(OUT, "build-wrong-compare.png"), os.path.join(_shot_dir(), "build-3-wrong-compare.png"))
        shots.append("build-3-wrong-compare.png")
        m = measure(a, "build-wrong")
        assert not m["problems"] and not m["small"], m
        # 4) 고쳐서 제출 → 통과(오류를 고쳐 통과, 힌트 없이)
        a.place(it["cards"])
        a.build_press("submit")
        a.page.wait_for_selector("#result:not([hidden])")
        title = a.page.inner_text("#result h2")
        assert title == "단서를 따라 고쳐서 통과!", title
        assert a.page.is_disabled("#submit") and a.page.is_disabled("#run"), "locked after pass"
        assert a.cont()
        a.page.wait_for_selector(".screen.done", timeout=10_000)
        a.page.wait_for_timeout(300)
        r, s = a.result(), a.save()
        print("    build done: xp +%s perfect %s hintfree %s stats %s logs %s" % (
            r["xp"], r["perfect"], r["hintFreeBuild"], s["stats"], [e["pass"] for e in s["submission_logs"]]))
        assert r["hintFreeBuild"] and not r["perfect"] and r["xp"] == 15, r
        assert s["stats"]["fixed"] == 1 and s["stats"]["hintfree"] == 1, s["stats"]
        assert [e["pass"] for e in s["submission_logs"]] == [False, True], s["submission_logs"]
        a.dismiss()
        assert not a.errors, a.errors
    print("    screenshots: %s" % ", ".join(shots))


def test_build_extra_card():
    """마지막 전체 검수: 실제 1-1 조립에서 「SELECT *」만 실행하면 FROM 안내(no tables specified),
    표 이름 뒤에 카드를 하나 더 놓아 제출하면(SQLite는 별칭으로 읽어 결과가 같음) 판정 R48 「카드가 하나 더」로 오답"""
    with App("iPhone 17", url=real_url()) as a:
        a.start()
        a.page.click("#continue")
        items = _to_build(a, "1-1")
        it = next(x for x in items if x["type"] == "build")
        assert it["cards"] == ["SELECT", "*", "FROM", "shops"] and "items" in it["extra"], it
        a.place(["SELECT", "*"])
        a.build_press("run")
        a.page.wait_for_selector("#console .err-panel")
        err = a.page.inner_text("#console .err-panel")
        print("    SELECT * run: %r" % err.replace("\n", " / "))
        assert "no tables specified" in err and "FROM 뒤에 어느 표를 볼지" in err, err
        a.place(["SELECT", "*", "FROM", "shops", "items"])
        a.build_press("submit")
        a.page.wait_for_selector("#console .err-panel h3")
        why = a.page.inner_text("#console .err-panel h3")
        print("    extra card submit: %r" % why)
        assert "정답 카드는 다 있는데, 카드가 하나 더 들어갔어요" in why, why
        assert a.page.is_hidden("#result"), "extra card is not a pass"
        assert not a.page.query_selector("#console .cmp"), "same result → no side-by-side tables"
        assert "제출 1번째" in a.page.inner_text("#console")
        a.shot("build-extra-card.png")
        a.place(it["cards"])
        a.build_press("submit")
        a.page.wait_for_selector("#result:not([hidden])")
        assert not a.errors, a.errors


# v0.1.1 느린 기기: 실행기를 감싸 「느린 휴대폰」을 흉내 낸다. Chromium CPU 감속(Emulation.setCPUThrottlingRate)은
# 페이지 주 스레드만 늦추고 sql.js가 도는 작업자(Web Worker)는 늦추지 않아, 정답 실행 시간이 1초를 넘게 만들 수 없다.
# 그래서 실제 SqlRun.run을 감싸서: 학습자 첫 실행(기본 제한)은 시간 초과, 정답 SQL 실행은 실제 결과에 ms만 mode대로
# (fast: 실제 값 그대로, slow: 1500ms), 10초 제한으로 다시 돌린 학습자 실행은 mode가 slow-ok면 실제 결과, 아니면 시간 초과.
SLOW_STUB_JS = r"""(mode) => {
  const sql = window.__dueogi.ctx.sql;
  const orig = sql.run.bind(sql);
  const st = window.__slow = { mode, learnerNext: false, calls: [] };
  const TO = (ms) => ({ columns: [], rows: [], error: "timeout", truncated: false, timeout: true, ms });
  sql.run = async (text, opts = {}) => {
    const limit = opts.timeoutMs || sql.timeoutMs;
    if (st.learnerNext && limit === sql.timeoutMs) {   // 학습자 첫 실행: 3초 시간 초과
      st.learnerNext = false; st.calls.push(["learner", limit]); return TO(limit);
    }
    if (limit > sql.timeoutMs) {                       // 느린 기기로 보고 10초로 다시 돌린 학습자 실행
      st.calls.push(["retry", limit]);
      return st.mode === "slow-ok" ? orig(text, opts) : TO(limit);
    }
    st.calls.push(["other", limit]);                   // 정답 SQL(또는 시간 초과 아닌 보통 실행)
    const r = await orig(text, opts);
    return st.mode === "fast" ? r : { ...r, ms: 1500 };
  };
}"""


def _slow_build(mode):
    a = App("iPhone 17", url=real_url())
    a.start()
    a.page.click("#continue")
    items = _to_build(a, "1-1")
    it = next(x for x in items if x["type"] == "build")
    a.wait_engine()
    a.js(SLOW_STUB_JS, mode)
    return a, it


def test_build_slow_device():
    """v0.1.1 「느린 기기면 한 번 더 기다리기」: (a) 빠른 기기 시간 초과는 그대로 오답·ON 안내,
    (b) 느린 기기는 10초로 다시 돌려 끝나면 채점(통과), (c) 다시 돌려도 시간 초과면 세지 않고 「휴대폰이 좀 바빠서」"""
    # (a) 빠른 기기: 정답 실행이 실제 시간(수 ms) → 다시 돌리지 않음, 제출 1번째 오답 + ON 안내
    a, it = _slow_build("fast")
    try:
        a.place(it["cards"])
        a.js("() => { window.__slow.learnerNext = true; }")
        a.build_press("submit")
        a.page.wait_for_selector("#console .cmp")
        con = a.page.inner_text("#console")
        calls = a.js("() => window.__slow.calls")
        print("    fast: calls %s | %r" % (calls, con.split("\n")[0:3]))
        assert "제출 1번째" in con and "timeout: 3초 안에 끝나지 않음" in con and "ON" in con, con
        assert not any(c[0] == "retry" for c in calls), calls
        assert a.page.is_hidden("#result")
        assert not a.errors, a.errors
    finally:
        a.close()
    # (b) 느린 기기 + 다시 돌려 끝남 → 정답 카드라 통과, 첫 제출로 셈
    a, it = _slow_build("slow-ok")
    try:
        a.place(it["cards"])
        a.js("() => { window.__slow.learnerNext = true; }")
        a.build_press("submit")
        a.page.wait_for_selector("#result:not([hidden])")
        calls = a.js("() => window.__slow.calls")
        print("    slow-ok: calls %s" % calls)
        assert ["retry", 10000] in calls, calls
        # 고침 1: 정답이 1초를 넘으면 한 번 더 재고(두 번 다 느려야) 다시 돌림 → learner, 정답, 정답 다시, retry
        assert [c[0] for c in calls] == ["learner", "other", "other", "retry"], calls
        assert "휴대폰이 좀 바빠서" not in a.page.inner_text("#console")
        assert not a.errors, a.errors
    finally:
        a.close()
    # (c) 느린 기기 + 다시 돌려도 시간 초과 → 「실행」·「제출」 모두 바쁨 안내, 제출 수·오답 기록 없음. 그다음 정상 제출은 1번째
    a, it = _slow_build("slow-busy")
    try:
        a.place(it["cards"])
        a.js("() => { window.__slow.learnerNext = true; }")
        a.build_press("run")
        a.page.wait_for_selector("#console .err-panel.soft")
        run_msg = a.page.inner_text("#console")
        print("    slow-busy run: %r" % run_msg.replace("\n", " / "))
        assert "휴대폰이 좀 바빠서 오래 걸렸어요. 잠시 뒤 다시 눌러 볼까요?" in run_msg, run_msg
        # 고침 3: 바쁨 안내에도 ON을 부드럽게 짚음. 원래 시간 초과 패널(timeout: 3초…)은 보이지 않음
        assert "혹시 표를 잇는 조건(ON)이 빠지진 않았는지도" in run_msg and "timeout" not in run_msg, run_msg
        a.js("() => { window.__slow.learnerNext = true; }")
        a.build_press("submit")
        a.page.wait_for_selector("#console .err-panel.soft")
        sub_msg = a.page.inner_text("#console")
        assert "휴대폰이 좀 바빠서" in sub_msg and "제출 횟수에 들어가지 않아요" in sub_msg, sub_msg
        assert "제출 1번째" not in sub_msg and a.page.is_hidden("#result"), sub_msg
        a.shot("build-slow-busy.png")
        calls = a.js("() => window.__slow.calls")
        assert [c[0] for c in calls].count("retry") == 2, calls
        # 휴대폰이 한가해짐: 다음 제출은 바로 통과, 오답 없이 첫 제출(바쁨은 세지 않음)
        a.build_press("submit")
        a.page.wait_for_selector("#result:not([hidden])")
        title = a.page.inner_text("#result h2")
        print("    slow-busy then pass: %r" % title)
        assert "고쳐서" not in title, "busy was not counted as an error: %s" % title
        assert not a.errors, a.errors
    finally:
        a.close()


def test_build_no_engine():
    with App("iPhone 17", block=("**/sql-wasm.wasm",)) as a:
        a.page.wait_for_function("() => window.__dueogi.ctx.sql.status === 'failed'", timeout=20_000)
        assert "못 받았어요" in a.page.inner_text(".load-text"), a.page.inner_text(".load-text")
        a.start()
        a.page.click("#continue")
        items = a.lesson("1-1")["items"]
        a.page.wait_for_selector(".card-view")
        a.page.click("#act")
        # 보기 전용 카드(판정 R30)는 실행기가 없어도 그대로 읽힌다(실행하지 않으므로 「불러오지 못해」 안내도 없음)
        a.page.wait_for_selector(".card-view.show-card pre.code.show")
        assert "불러오지 못해" not in a.page.inner_text(".card-view"), a.page.inner_text(".card-view")
        a.page.click("#act")
        # 객관식은 그대로 풀림
        a.page.wait_for_selector("article.item")
        idx = a.which_item(items)
        assert items[idx]["type"] == "choice", items[idx]
        a.answer_touch(items[idx])
        a.page.wait_for_selector("#result:not([hidden])")
        assert a.cont(), "choice judged correct without the engine"
        # 조립 문제: 안내 줄, 실행·제출 막힘, 카드 놓기와 힌트는 됨
        a.page.wait_for_selector("#bbank button.bcard")
        chip = a.page.inner_text("#engchip")
        print("    no-engine chip: %r" % chip.replace("\n", " / "))
        assert "실행기 준비 중이에요" in chip and "받지 못했어요" in chip, chip
        assert a.page.is_disabled("#run") and a.page.is_disabled("#submit")
        a.tap_card("SELECT")
        assert a.line_texts() == ["SELECT"]
        a.page.click("#hint")
        assert "힌트 1" in a.page.inner_text("#hints")
        a.page.click("#run", force=True)
        assert a.page.is_hidden("#result")
        # 「다시 시도」를 눌러도 막혀 있으면 계속 실패 안내
        a.page.click("#engretry")
        a.page.wait_for_function("() => window.__dueogi.ctx.sql.status === 'failed'", timeout=20_000)
        a.page.wait_for_selector("#engchip.err")
        assert a.page.is_disabled("#submit")
        a.shot("build-no-engine.png")
        m = measure(a, "build-no-engine")
        assert not m["problems"] and not m["small"], m
        # 막은 wasm 받기에 대한 브라우저·sql.js 자체 기록(일부러 막았으므로 예상한 것)만 허용
        expected = ("sql-wasm.wasm", "Failed to load resource", "wasm streaming compile failed", "falling back to ArrayBuffer")
        bad = [e for e in a.errors if not any(x in e for x in expected)]
        assert not bad, bad


SQL_CHOICE_JS = """() => [...document.querySelectorAll('.opt')].map((b) => { const r = b.getBoundingClientRect(); const t = b.querySelector('.rtable');
  return { sql: b.dataset.sql || null, h: Math.round(r.height), w: Math.round(r.width), rows: t ? t.querySelectorAll('tbody tr').length : 0,
           heads: t ? [...t.querySelectorAll('thead th')].map((th) => th.innerText.replace(/\\n/g, '/')) : [], text: b.innerText.replace(/\\n/g, ' / '),
           label: b.getAttribute('aria-label'), tabbable: t ? t.querySelectorAll('[tabindex]').length : 0 }; })"""

SHEET_JS = """() => [...document.querySelectorAll('.tables-sheet .tbl-sec')].map((s) => ({
  table: s.dataset.table, name: s.querySelector('.tbl-name').innerText.replace(/\\n/g, ' '),
  cols: [...s.querySelectorAll('.col-list li')].map((li) => li.innerText), rows: s.querySelectorAll('tbody tr').length,
  heads: [...s.querySelectorAll('thead th')].map((th) => th.innerText.replace(/\\n/g, '/')),
  foot: (s.querySelector('.rt-foot') || {}).innerText || '' }))"""

# v0.2.1: 시트는 작은 표를 통째로(가게 8·물건 40·손님 60), 큰 표는 앞 20행 + 「전체 N행」
SHEET_ROWS = {"shops": 8, "items": 40, "customers": 60, "orders": 20, "order_items": 20}
SHEET_TOTAL = {"orders": 591, "order_items": 1241}


def _sheet_checks(a, want):
    """「쓸 표 보기」 시트가 열려 있어야 함: 표마다 한글 이름·열 목록·SHEET_ROWS행(큰 표는 「전체 N행」). want: {표: 한글 이름}"""
    a.page.wait_for_selector(".modal[role=dialog] .tables-sheet")
    a.page.wait_for_function("(n) => document.querySelectorAll('.tables-sheet .rtable').length === n", arg=len(want), timeout=20_000)
    secs = a.js(SHEET_JS)
    assert [x["table"] for x in secs] == list(want), secs
    for x in secs:
        assert x["name"].startswith(want[x["table"]]) and x["table"] in x["name"], x
        assert x["rows"] == SHEET_ROWS[x["table"]], x
        if x["table"] in SHEET_TOTAL:
            assert "전체 %d행" % SHEET_TOTAL[x["table"]] in x["foot"], x
        assert any(c.startswith(x["heads"][0].split("/")[0]) and " — " in c for c in x["cols"]), x
    return secs


def _sheet_close_ways(a, open_fn, want):
    """닫기 단추·Esc·바깥 누르기 세 가지로 닫힘"""
    for how in ("button", "escape", "backdrop"):
        open_fn()
        _sheet_checks(a, want)
        if how == "button":
            a.page.click(".modal .btn.primary")
        elif how == "escape":
            a.page.keyboard.press("Escape")
        else:
            a.page.mouse.click(8, 8)
        a.page.wait_for_selector(".modal-back", state="detached", timeout=3000)


def test_lesson():
    shots = []
    sd = _shot_dir()

    def keep(a, name, src):
        a.shot(src)
        shutil.copy(os.path.join(OUT, src), os.path.join(sd, name))
        shots.append(name)
    with App("iPhone 17", save={"completed_lessons": ["1-1"]}) as a:
        a.start()
        a.page.click("#continue")
        a.page.wait_for_selector(".card-view")
        assert "시험용 결과 표" in a.page.inner_text(".lesson-title"), a.page.inner_text(".lesson-title")
        # 1) 설명 카드: SQL(코드 글꼴) + 결과 표
        a.page.wait_for_selector(".card-view .sql-result .rtable", timeout=ENGINE_READY_MS)
        code = a.page.inner_text(".card-view pre.code.sql")
        assert code == "SELECT name, price FROM items WHERE price >= 200", code
        assert "monospace" in a.js("() => getComputedStyle(document.querySelector('.card-view pre.code code')).fontFamily") \
            or "mono" in a.js("() => getComputedStyle(document.querySelector('.card-view pre.code')).fontFamily").lower(), "SQL in mono font"
        t = a.js(TABLE_JS, ".card-view .rtable")
        print("    card table: %s rows %s foot %r" % (t["heads"], t["rows"], t["foot"]))
        assert t["heads"] == ["name/이름", "price/값(엽전)"] and t["rows"] == 5 and "5행" in t["foot"], t
        m = measure(a, "lesson-card-sql")
        assert not m["problems"] and not m["small"], m
        keep(a, "lesson-1-card-table.png", "lesson-card-sql.png")
        # 2) 행이 많은 카드: 표 상자 30vh 안에서 스크롤
        a.page.click("#act")
        a.page.wait_for_selector(".card-view .sql-result .rtable", timeout=20_000)
        a.page.wait_for_function("() => document.querySelectorAll('.card-view tbody tr').length > 5")
        big = a.js("""() => { const sc = document.querySelector('.card-view .rt-scroll'); const r = sc.getBoundingClientRect();
          return { h: r.height, vh: innerHeight, scrollH: sc.scrollHeight, oy: getComputedStyle(sc).overflowY,
                   rows: sc.querySelectorAll('tbody tr').length, foot: document.querySelector('.card-view .rt-foot').innerText }; }""")
        assert big["oy"] == "auto" and big["h"] <= big["vh"] * 0.3 + 1 and big["scrollH"] > big["h"], big
        assert big["rows"] == 40 and "40행" in big["foot"], big
        a.page.click("#act")
        # 3) 객관식: 보기가 결과 표. 한 보기 = 눌리는 요소 하나(44px 이상), 표는 따로 포커스를 받지 않음
        a.page.wait_for_selector("article.item .opt")
        a.page.wait_for_function("() => document.querySelectorAll('.opt .rtable').length === 3", timeout=20_000)
        opts = a.js(SQL_CHOICE_JS)
        print("    options: %s" % [(o["rows"], o["h"], o["heads"]) for o in opts])
        assert len(opts) == 3 and all(o["h"] >= 44 and o["rows"] == 3 and o["heads"] == ["name/이름"] for o in opts), opts
        assert all(o["tabbable"] == 0 and o["label"] and "3행" in o["label"] for o in opts), opts
        assert a.js("() => document.querySelectorAll('.opt button, .opt a').length") == 0
        right = "SELECT name FROM shops ORDER BY shop_id LIMIT 3"
        texts = {o["sql"]: o["text"] for o in opts}
        assert texts[right] != texts["SELECT name FROM items ORDER BY item_id LIMIT 3"], "options must differ"
        m = measure(a, "lesson-choice-sql")
        assert not m["problems"] and not m["small"], m
        keep(a, "lesson-2-choice-tables.png", "lesson-choice-sql.png")
        # 쓸 표 보기: 세 가지 닫기
        assert a.page.is_visible("#tablesbtn")
        _sheet_close_ways(a, lambda: a.page.click("#tablesbtn"), {"shops": "가게", "items": "물건"})
        a.page.click("#tablesbtn")
        secs = _sheet_checks(a, {"shops": "가게", "items": "물건"})
        print("    sheet: %s" % [(x["name"], len(x["cols"]), x["rows"]) for x in secs])
        assert secs[0]["cols"][0].startswith("shop_id — 가게 번호"), secs[0]["cols"]   # v0.5.1: 끝에 숨은 글 「기본 키」
        assert secs[1]["heads"][:2] == ["item_id/물건 번호", "shop_id/가게 번호"], secs[1]["heads"]
        a.page.wait_for_timeout(200)
        keep(a, "lesson-3-tables-sheet.png", "lesson-tables-sheet.png")
        # 처음 열린 그대로(스크롤 없이) 닫기 단추가 화면 안에 있고, 눌러서 닫힌다
        cb = a.js("""() => { const m = document.querySelector('.modal'); const b = document.querySelector('.modal .btn.primary').getBoundingClientRect();
          return { top: Math.round(b.top), bottom: Math.round(b.bottom), vh: innerHeight, scrollTop: m.scrollTop, scrollable: m.scrollHeight > m.clientHeight }; }""")
        print("    sheet close button: %s" % cb)
        assert cb["scrollTop"] == 0 and cb["scrollable"] and cb["top"] >= 0 and cb["bottom"] <= cb["vh"], cb
        a.page.click(".modal .btn.primary")
        a.page.wait_for_selector(".modal-back", state="detached", timeout=3000)
        a.page.click("#tablesbtn")
        _sheet_checks(a, {"shops": "가게", "items": "물건"})
        a.page.keyboard.press("Escape")
        a.page.wait_for_selector(".modal-back", state="detached")
        # 맞는 보기를 눌러 확인 → 정답
        a.page.click('.opt[data-sql="%s"]' % right)
        a.page.click("#act")
        a.page.wait_for_selector("#result:not([hidden])")
        assert "ok" in (a.page.get_attribute("#result", "class") or ""), "tapping the table option that matches is correct"
        assert a.cont()
        # 4) 조립 문제에도 「쓸 표 보기」
        a.page.wait_for_selector("#bbank button.bcard")
        assert a.page.is_visible("#tablesbtn")
        m = measure(a, "lesson-build-tables")
        assert not m["problems"] and not m["small"], m
        _sheet_close_ways(a, lambda: a.page.click("#tablesbtn"), {"shops": "가게", "items": "물건"})
        a.solve_build(next(x for x in a.lesson("1-2")["items"] if x["type"] == "build"))
        assert a.cont()
        a.page.wait_for_selector(".screen.done", timeout=10_000)
        a.dismiss()
        assert not a.errors, a.errors
    print("    screenshots: %s" % ", ".join(shots))


def test_lesson_wrong_option():
    with App("iPhone 17", save={"completed_lessons": ["1-1"]}) as a:
        a.start()
        a.page.click("#continue")
        a.page.wait_for_selector(".card-view")
        a.page.click("#act")
        a.page.click("#act")
        a.page.wait_for_function("() => document.querySelectorAll('.opt .rtable').length === 3", timeout=ENGINE_READY_MS)
        a.page.click('.opt[data-sql="SELECT name FROM items ORDER BY item_id LIMIT 3"]')
        a.page.click("#act")
        a.page.wait_for_selector("#result:not([hidden])")
        res = a.page.inner_text("#result")
        # 정답 보기 SQL이 문제 SQL과 같으면 되풀이하지 않고 정답 결과 표를 보인다(작업 11 고침 1회차)
        assert "bad" in (a.page.get_attribute("#result", "class") or "") and "번 보기" in res and "SELECT" not in res, res
        assert a.page.query_selector("#result .rtable") and "도깨비 국밥집" in res, res
        a.page.wait_for_timeout(300)
        a.shot("lesson-wrong-answer-table.png")
        assert not a.errors, a.errors


def test_lesson_no_engine():
    with App("iPhone 17", save={"completed_lessons": ["1-1"]}, block=("**/sql-wasm.wasm",)) as a:
        a.page.wait_for_function("() => window.__dueogi.ctx.sql.status === 'failed'", timeout=20_000)
        a.start()
        a.page.click("#continue")
        a.page.wait_for_selector(".card-view")
        a.page.wait_for_function("() => /불러오지 못해/.test(document.querySelector('.card-view .sql-result').innerText)", timeout=20_000)
        assert "SELECT name, price FROM items" in a.page.inner_text(".card-view"), "card stays readable"
        assert a.page.is_enabled("#act")
        a.page.click("#act")
        a.page.click("#act")
        # 이 문제는 정답 보기 SQL이 문제 SQL과 같다 → 실행기가 없으면 어떤 보기도 SQL 글자를 보이지 않는다(정답이 드러남, 작업 11 고침 1회차)
        a.page.wait_for_selector("article.item .opt")
        a.page.wait_for_function("() => [...document.querySelectorAll('.opt')].every((b) => /표를 불러오지 못했어요/.test(b.innerText))", timeout=20_000)
        opts = a.js(SQL_CHOICE_JS)
        code = " ".join(a.page.inner_text("article.item > pre.code").split())
        assert code == "SELECT name FROM shops ORDER BY shop_id LIMIT 3", code
        assert all(o["rows"] == 0 and "SELECT" not in o["text"] and "SELECT" not in (o["label"] or "") and o["h"] >= 44 for o in opts), opts
        a.shot("lesson-no-engine.png")
        m = measure(a, "lesson-no-engine")
        assert not m["problems"] and not m["small"], m
        a.page.click('.opt[data-sql="SELECT name FROM shops ORDER BY shop_id LIMIT 3"]')
        a.page.click("#act")
        a.page.wait_for_selector("#result:not([hidden])")
        assert "ok" in (a.page.get_attribute("#result", "class") or ""), "judging still works without the engine"
        assert "SELECT" not in a.page.inner_text("#result"), "feedback does not repeat the question SQL"
        expected = ("sql-wasm.wasm", "Failed to load resource", "wasm streaming compile failed", "falling back to ArrayBuffer")
        bad = [e for e in a.errors if not any(x in e for x in expected)]
        assert not bad, bad



# ---------------------------------------------------------------- 실제 레슨 하나 풀어 보기 (--lesson, 작업 12 내용 검토)

LOADING_TEXT = "표를 불러오는 중"


LESSON_ID_RE = re.compile(r"[1-9]\d*-A?[1-9]\d*")


def lesson_id_ok(lid):
    """본 과정 N-k 또는 심화 N-Ak(v0.2)"""
    return bool(LESSON_ID_RE.fullmatch(lid or ""))


def _is_adv(lid):
    return "-A" in lid


def _seed_before(lid):
    """lid 바로 앞까지 끝낸 저장(그 레슨이 「이어서 하기」가 됨). 레슨 id는 N-1 … N-5.
    심화 N-Ak는 장 평가 뒤에 열리므로 1~N장 본 과정을 모두 끝내고 지금 레슨은 (N+1)-1(심화는 하나도 안 함)."""
    if _is_adv(lid):
        n = int(lid.split("-")[0])
        done = ["%d-%d" % (c, j) for c in range(1, n + 1) for j in range(1, 6)]
        return {"saveVer": 1, "completed_lessons": done, "current_lesson": "%d-1" % (n + 1), "current_chapter": n + 1,
                "grading_results": {x: {"perfect": True, "attempts": 1} for x in done}}
    n, k = (int(x) for x in lid.split("-"))
    done = ["%d-%d" % (c, j) for c in range(1, n) for j in range(1, 6)] + ["%d-%d" % (n, j) for j in range(1, k)]
    return {"saveVer": 1, "completed_lessons": done, "current_lesson": lid, "current_chapter": n,
            "grading_results": {x: {"perfect": True, "attempts": 1} for x in done}}


def walk_lesson(lid, device="iPhone 17", probe=None, wrong_once=None, probe_result=False, color_scheme=None, tag_suffix=""):
    """실제 레슨 lid를 처음부터 끝까지 정답으로 풀며 화면마다 캡처·측정한다. 돌려줌: (캡처 이름 목록, 문제점 목록)
    probe(app, kind)가 있으면 카드·문제 화면마다 캡처 전에 불러 그 문제점 목록을 더한다(probe_result면 결과 창에서도).
    wrong_once(item)가 참인 터치 문제는 처음 한 번 일부러 틀린다(결과 창 「정답:」 줄을 보려고). 다시 나오면 맞게 푼다."""
    shots, fails = [], []
    tag = "walk-%s%s" % (lid, tag_suffix)
    for f in os.listdir(OUT) if os.path.isdir(OUT) else []:
        if f.startswith(tag + "-") and f.endswith(".png"):
            os.remove(os.path.join(OUT, f))
    with App(device, save=_seed_before(lid), url=real_url(), color_scheme=color_scheme) as a:
        a.start()
        if _is_adv(lid):
            # 심화는 「이어서 하기」가 아니라 학습 길의 별(.star-node)로 연다 — 장 평가를 끝냈으니 열려 있어야 함
            star = ".star-node[data-lesson='%s']" % lid
            cls = a.page.get_attribute(star, "class") or ""
            assert "open" in cls, "advanced star %s not open: %r" % (lid, cls)
            a.js("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", star)
            a.page.wait_for_timeout(200)
            a.page.click(star)
        else:
            assert lid in a.page.inner_text("#continue"), a.page.inner_text("#continue")
            a.page.click("#continue")
        a.page.wait_for_selector(".screen.lesson")
        items = a.lesson(lid)["items"]
        n = 0
        wronged = set()

        def at(kind, full=True):
            nonlocal n
            n += 1
            # 결과 창은 0.28초 동안 아래에서 올라온다(.result animation up) — 다 올라온 뒤에 잰다
            a.page.wait_for_timeout(400 if kind == "result" else 150)
            name = "%s-%02d-%s.png" % (tag, n, kind)
            if probe and (kind not in ("result", "done") or (kind == "result" and probe_result)):
                fails.extend("%s %s: %s" % (device, name, p) for p in probe(a, kind))
                a.js("() => window.scrollTo(0, 0)")
            m = measure(a, name)
            fails.extend("%s: %s" % (name, p) for p in m["problems"] + m["errors"])
            if m["small"]:
                fails.append("%s: touch targets < 44px: %s" % (name, "; ".join(m["small"])))
            a.errors.clear()
            a.shot(name, full=full)
            shots.append(name)

        def tables_drawn():
            a.page.wait_for_function("(t) => !document.querySelector('#body').innerText.includes(t)", arg=LOADING_TEXT,
                                     timeout=ENGINE_READY_MS)

        for _ in range(80):
            a.page.wait_for_timeout(80)
            if a.page.query_selector(".screen.done"):
                break
            if a.page.query_selector(".card-view"):
                tables_drawn()
                at("card")
                a.page.click("#act")
                continue
            if not a.page.query_selector("article.item"):
                continue
            idx = a.which_item(items)
            it = items[idx]
            if it["type"] == "build":
                a.page.wait_for_selector("#bbank button.bcard")
                at("build")
                a.solve_build(it)
            else:
                tables_drawn()
                at(it["type"])
                miss = bool(wrong_once and idx not in wronged and wrong_once(it))
                if miss:
                    wronged.add(idx)
                a.answer_touch(it, correct=not miss)
                a.page.wait_for_selector("#result:not([hidden])")
            at("result", full=False)
            ok = a.cont()
            if miss and ok:
                fails.append("item %d (%s) judged right with a wrong answer" % (idx, it["type"]))
            elif not miss and not ok:
                fails.append("item %d (%s) judged wrong with the stored answer" % (idx, it["type"]))
        a.page.wait_for_selector(".screen.done", timeout=10_000)
        a.page.wait_for_timeout(300)
        a.dismiss()
        at("done", full=False)
    return shots, fails


def test_real_lesson_walk():
    """실제 1-1을 아이폰 17로 끝까지: 화면마다 넘침·화면 밖 단추·콘솔 오류 0. 열이 5~6개인 결과 표 보기도
    보기 단추가 화면 폭 안에 있고 표만 옆으로 밀린다(설계 §3)"""
    shots, fails = walk_lesson("1-1")
    print("    %d screens, e.g. %s" % (len(shots), ", ".join(shots[:3])))
    assert not fails, "\n".join(fails)


CARD_FOOT_JS = r"""() => {
  const f = document.querySelector('#foot').getBoundingClientRect();
  const b = document.querySelector('#act').getBoundingClientRect();
  const t = document.querySelector('.card-view .sql-result[data-filled="1"] .rtable');
  const r = t.getBoundingClientRect();
  return { vh: innerHeight, footTop: f.top, footBottom: f.bottom, btnTop: b.top, btnBottom: b.bottom,
           top: r.top, bottom: r.bottom, sy: scrollY, max: document.documentElement.scrollHeight - innerHeight,
           pos: getComputedStyle(document.querySelector('#foot')).position };
}"""


def test_card_table_above_button():
    """작업 10 (작업 13c 이월): 설명 카드의 결과 표가 「다음 카드」/「문제 풀기」 단추에 가리지 않는다.
    7장·8장 장 평가 카드(표가 화면 아래쪽까지 오는 카드)와 7-1을 아이폰 17·17e로: 처음 화면과 끝까지 내린 화면 모두에서
    결과 표(행 수 줄까지)와 단추 줄이 겹치지 않고, 끝까지 내리면 단추가 화면 안에 다 보인다."""
    fails = []
    for dev in ["iPhone 17", "iPhone 17e"]:
        for lid in ["7-5", "8-5", "7-1"]:
            with App(dev, save=_seed_before(lid), url=real_url()) as a:
                a.start()
                a.page.click("#continue")
                a.page.wait_for_selector(".card-view")
                a.page.wait_for_selector(".card-view .sql-result[data-filled='1']", timeout=ENGINE_READY_MS)
                a.page.wait_for_timeout(200)
                for when in ("top", "bottom"):
                    if when == "bottom":
                        a.js("() => window.scrollTo(0, 1e6)")
                        a.page.wait_for_timeout(100)
                    p = a.js(CARD_FOOT_JS)
                    if not a.js("() => document.querySelector('.screen.lesson').classList.contains('on-card')"):
                        fails.append("%s %s: .screen.lesson has no on-card class on a card (:has() fallback)" % (dev, lid))
                    visible_table = p["bottom"] > 0 and p["top"] < p["vh"]
                    overlap = visible_table and p["bottom"] > p["footTop"] + 0.5 and p["top"] < p["footBottom"]
                    if overlap:
                        fails.append("%s %s %s: table %d..%d under button bar %d..%d (%s)" % (
                            dev, lid, when, p["top"], p["bottom"], p["footTop"], p["footBottom"], p["pos"]))
                    if when == "bottom" and not (p["btnTop"] >= -0.5 and p["btnBottom"] <= p["vh"] + 0.5):
                        fails.append("%s %s: button off screen after scrolling %d..%d / %d" % (dev, lid, p["btnTop"], p["btnBottom"], p["vh"]))
                if lid == "8-5" and dev == "iPhone 17e":
                    # :has()를 모르는 브라우저 흉내: :has 규칙을 모두 지운 뒤에도 on-card 클래스만으로 겹치지 않아야 함
                    n = a.js("""() => { let n = 0; for (const sh of document.styleSheets) { let r; try { r = sh.cssRules; } catch { continue; }
                      for (let i = r.length - 1; i >= 0; i--) if (r[i].selectorText && r[i].selectorText.includes(':has(')) { sh.deleteRule(i); n++; } } return n; }""")
                    for when in ("top", "bottom"):
                        a.js("() => window.scrollTo(0, %s)" % ("0" if when == "top" else "1e6"))
                        a.page.wait_for_timeout(100)
                        p = a.js(CARD_FOOT_JS)
                        if p["pos"] != "static" or (p["bottom"] > p["footTop"] + 0.5 and p["top"] < p["footBottom"] and p["top"] < p["vh"]):
                            fails.append("no-:has %s %s (removed %d rules): table %d..%d, bar %d..%d (%s)" % (
                                lid, when, n, p["top"], p["bottom"], p["footTop"], p["footBottom"], p["pos"]))
                    if n < 1:
                        fails.append("no :has rules found to remove")
                if lid == "8-5" and dev == "iPhone 17":
                    a.js("() => window.scrollTo(0, 0)")
                    a.shot("card-8-5-top.png")
                    a.js("() => window.scrollTo(0, 1e6)")
                    a.shot("card-8-5-bottom.png")
                # 문제로 넘어가면 on-card가 빠지고 단추 줄은 다시 고정
                for _ in range(6):   # 카드가 여러 장이면 문제가 나올 때까지 넘김
                    if a.page.query_selector("article.item"):
                        break
                    a.js("() => window.scrollTo(0, 1e6)")
                    a.page.click("#act")
                    a.page.wait_for_timeout(150)
                a.page.wait_for_selector("article.item")
                st = a.js("() => [document.querySelector('.screen.lesson').classList.contains('on-card'), getComputedStyle(document.querySelector('#foot')).position]")
                if st != [False, "fixed"]:
                    fails.append("%s %s: after the card, on-card/foot = %s (want no class, fixed)" % (dev, lid, st))
                assert not a.errors, a.errors
    assert not fails, "\n".join(fails)


FOOT_CLEAR_JS = r"""() => {
  window.scrollTo(0, 1e6);
  const foot = document.querySelector('#foot');
  const f = foot.getBoundingClientRect();
  const last = (sel) => { let b = null; for (const e of document.querySelectorAll(sel)) {
      const r = e.getBoundingClientRect(); if (r.height && (!b || r.bottom > b.bottom)) b = r; } return b && { t: r2(b.top), b: r2(b.bottom) }; };
  function r2(x) { return Math.round(x * 10) / 10; }
  return { vh: innerHeight, sh: document.documentElement.scrollHeight, footTop: r2(f.top), footBottom: r2(f.bottom),
    pos: getComputedStyle(foot).position, dpr: devicePixelRatio,
    targets: { 'last card': last('#bbank .bcard'), '쓸 표 보기': last('#tablesbtn'), 'last option': last('.options .opt'),
               'last chip': last('.chips .chip'), 'last line': last('#op .line, .order-pool .line'),
               'card end': last('.card-view') } };
}"""

DROP_HAS_JS = r"""() => { let n = 0; for (const sh of document.styleSheets) { let r; try { r = sh.cssRules; } catch { continue; }
  for (let i = r.length - 1; i >= 0; i--) if (r[i].selectorText && r[i].selectorText.includes(':has(')) { sh.deleteRule(i); n++; } } return n; }"""


def _foot_probe(no_has=False):
    """버그 B1 확인: 끝까지 내리면 마지막 카드·보기·「쓸 표 보기」가 아래 단추 줄 위에 다 보이고,
    전체 화면 캡처(walk-*.png)에 고정 단추 줄이 페이지 맨 아래(내린 화면과 같은 자리)에 그려진다."""
    from PIL import Image, ImageChops

    def probe(a, kind):
        out = []
        if no_has:
            a.js(DROP_HAS_JS)
        a.page.wait_for_timeout(60)
        p = a.js(FOOT_CLEAR_JS)
        if p["footBottom"] > p["vh"] + 0.5 or p["footTop"] < -0.5:
            out.append("%s: button bar %s..%s outside the screen (vh %d)" % (kind, p["footTop"], p["footBottom"], p["vh"]))
        for name, r in p["targets"].items():
            # 긴 설명 카드는 위가 화면 밖으로 나가는 것이 정상 — 카드 끝만 본다.
            # v0.2.1: 「쓸 표 보기」는 객관식·빈칸·순서 문제에서 보기 위(문제 SQL 아래)에 있어, 긴 문제를 끝까지 내리면 위로 지나가는 것이 정상.
            #   단추 줄 밑에 가리지 않는지는 모든 화면에서, 끝에서도 보이는지는 단추가 맨 아래에 있는 카드 조립 화면에서만 본다.
            top_ok = name == "card end" or (name == "쓸 표 보기" and kind != "build")
            if r and (r["b"] > p["footTop"] + 0.5 or (r["t"] < 0 and not top_ok)):
                out.append("%s: %s %s..%s not fully above the button bar top %s after scrolling to the end (%s, sh %d, vh %d)" % (
                    kind, name, r["t"], r["b"], p["footTop"], p["pos"], p["sh"], p["vh"]))
        # 캡처: 전체 화면 캡처의 맨 아래 띠 = 끝까지 내린 화면의 맨 아래 띠(단추 줄)
        if p["pos"] == "fixed" and p["sh"] > p["vh"] + 1:
            a.js("() => window.scrollTo(0, 0)")   # walk-*.png처럼 처음 화면에서 전체 캡처
            a.page.wait_for_timeout(60)
            full = Image.open(a.shot("_foot-full.png", full=True)).convert("RGB")
            a.js("() => window.scrollTo(0, 1e6)")
            a.page.wait_for_timeout(60)
            view = Image.open(a.shot("_foot-view.png")).convert("RGB")
            band = int((p["footBottom"] - p["footTop"]) * p["dpr"])
            fb = full.crop((0, full.height - band, full.width, full.height))
            vb = view.crop((0, view.height - band, view.width, view.height))
            diff = ImageChops.difference(fb, vb).convert("L")
            bad = sum(1 for v in diff.tobytes() if v > 24) / float(band * full.width)
            if bad > 0.01:
                out.append("%s: full-page shot bottom %dpx differs from the scrolled screen's button bar (%.0f%% pixels) — "
                           "the fixed bar is drawn mid-page in the shot" % (kind, band, bad * 100))
        return out
    return probe


def test_shot_pin_allowlist():
    """작업 16(B1 검토): App.shot(full=True)는 이름으로 정한 고정 줄(.lesson-foot, .tabbar)만 페이지 끝으로 옮기고,
    결과 창이 열려 있으면 아무것도 옮기지 않으며, 찍다가 실패해도 늘 되돌린다."""
    STATE = "() => ({ pins: document.querySelectorAll('[data-flow-pin]').length, decoy: document.querySelector('#decoy').getAttribute('style'),"
    STATE += " tab: document.querySelector('.tabbar') && document.querySelector('.tabbar').getAttribute('style') })"
    with App("iPhone 17") as a:
        a.start()
        # 화면 아래에 붙은 다른 고정 요소(이름 목록에 없음)와 긴 페이지
        a.js("""() => { const d = document.createElement('div'); d.id = 'decoy';
          d.setAttribute('style', 'position:fixed;left:0;right:0;bottom:0;height:40px;background:red');
          document.body.appendChild(d);
          const sp = document.createElement('div'); sp.style.height = '3000px'; document.querySelector('#app').appendChild(sp); }""")
        before = a.js(STATE)
        a.shot("_pin-home.png", full=True)
        assert a.pinned == [".tabbar"], a.pinned
        assert a.js(STATE) == before, (before, a.js(STATE))
        # 찍다가 실패해도 되돌림
        real = a.page.screenshot

        def boom(**kw):
            raise RuntimeError("screenshot failed")
        a.page.screenshot = boom
        try:
            a.shot("_pin-fail.png", full=True)
        except RuntimeError:
            pass
        else:
            raise AssertionError("shot must re-raise")
        finally:
            a.page.screenshot = real
        assert a.js(STATE) == before, "pins not restored after a failed shot: %s" % a.js(STATE)
        # 결과 창이 열린 레슨 화면: 옮기지 않음
        a.js("() => { document.querySelector('#decoy').remove(); }")
        a.page.click('[data-go="home"]') if a.page.query_selector('[data-go="home"]') else None
        a.page.click("#continue")
        items = a.lesson("1-1")["items"]
        for _ in range(20):
            a.page.wait_for_timeout(80)
            if a.page.query_selector(".card-view"):
                a.page.click("#act")
                continue
            if a.page.query_selector("article.item:not(.build)"):
                break
        a.answer_touch(items[a.which_item(items)])
        a.page.wait_for_selector("#result:not([hidden])")
        a.js("() => { const sp = document.createElement('div'); sp.style.height = '3000px'; document.querySelector('#body').appendChild(sp); }")
        a.shot("_pin-result.png", full=True)
        assert a.pinned == [], "nothing is pinned while the result sheet is open: %s" % a.pinned
        assert a.js("() => document.querySelectorAll('[data-flow-pin]').length") == 0
    for x in ("_pin-home.png", "_pin-fail.png", "_pin-result.png"):
        if os.path.exists(os.path.join(OUT, x)):
            os.remove(os.path.join(OUT, x))


SAB_JS = r"""() => {
  window.scrollTo(0, 1e6);
  const foot = document.querySelector('#foot').getBoundingClientRect();
  const last = (sel) => { let b = null; for (const e of document.querySelectorAll(sel)) {
      const r = e.getBoundingClientRect(); if (r.height && (!b || r.bottom > b.bottom)) b = r; } return b && Math.round(b.bottom * 10) / 10; };
  return { vh: innerHeight, footTop: Math.round(foot.top * 10) / 10, footBottom: Math.round(foot.bottom * 10) / 10,
    footPadBottom: parseFloat(getComputedStyle(document.querySelector('#foot')).paddingBottom),
    sab: getComputedStyle(document.documentElement).getPropertyValue('--sab').trim(),
    hints: document.querySelectorAll('#hints > li').length,
    targets: { 'last hint': last('#hints > li'), 'last card': last('#bbank .bcard'), 'line': last('#bline'),
               '쓸 표 보기': last('#tablesbtn'), 'hint button': last('#hint') } };
}"""


def test_foot_clear_safe_area():
    """작업 16(B1 검토): 홈 표시줄이 있는 폰처럼 --sab(아래 안전 여백)를 34px로 두고, 조립 문제에서 힌트를 모두 펼친 뒤
    끝까지 내려도 힌트·카드·「쓸 표 보기」가 고정 단추 줄 윗변보다 위에 다 보인다. 단추 줄은 화면 안, 아래 여백은 34px 이상."""
    fails = []
    for dev in ("iPhone 17e", "iPhone 17"):
        with App(dev) as a:
            a.start()
            a.js("() => document.documentElement.style.setProperty('--sab', '34px')")
            a.page.click("#continue")
            _to_build(a)
            for _ in range(4):
                if a.page.is_enabled("#hint"):
                    a.page.click("#hint")
                    a.page.wait_for_timeout(120)
            a.page.wait_for_timeout(200)
            p = a.js(SAB_JS)
            print("    %s sab %s: foot %s..%s (pad %s), hints %d, targets %s" % (
                dev, p["sab"], p["footTop"], p["footBottom"], p["footPadBottom"], p["hints"], p["targets"]))
            if p["sab"] != "34px" or p["footPadBottom"] < 34:
                fails.append("%s: --sab not applied to the button bar (%s, padding-bottom %s)" % (dev, p["sab"], p["footPadBottom"]))
            if p["hints"] < 1:
                fails.append("%s: no hint expanded" % dev)
            if p["footBottom"] > p["vh"] + 0.5:
                fails.append("%s: button bar bottom %s below the screen %d" % (dev, p["footBottom"], p["vh"]))
            for name, b in p["targets"].items():
                if b is not None and b > p["footTop"] + 0.5:
                    fails.append("%s: %s bottom %s under the button bar top %s" % (dev, name, b, p["footTop"]))
            a.shot("sab-34-%s.png" % slug(dev), full=True)
            assert not a.errors, a.errors
    assert not fails, "\n".join(fails)


def test_foot_clear_after_scroll():
    """버그 B1: 레슨 화면 종류(카드·객관식·빈칸·순서·조립)마다 휴대폰 화면에서 끝까지 내리면
    마지막 카드·마지막 보기·「쓸 표 보기」가 고정 단추 줄 윗변보다 위에 다 보인다(:has() 없이도).
    walk-*.png 전체 캡처에는 단추 줄이 페이지 맨 아래에 그려진다(내린 화면과 같은 모습)."""
    fails, kinds = [], set()
    runs = [("12-1", "iPhone 17e", False), ("13-5", "iPhone 17e", False), ("12-5", "iPhone 17", False),
            ("13-1", "iPhone 17 Pro Max", False), ("12-1", "iPhone 17e", True)]
    for lid, dev, no_has in runs:
        shots, f = walk_lesson(lid, dev, probe=_foot_probe(no_has))
        kinds.update(s.split("-")[-1][:-4] for s in shots)
        fails += [("no-:has " if no_has else "") + x for x in f]
    for x in ("_foot-full.png", "_foot-view.png"):
        if os.path.exists(os.path.join(OUT, x)):
            os.remove(os.path.join(OUT, x))
    missing = {"card", "choice", "blank", "order", "build"} - kinds
    assert not missing, "screen kinds not covered: %s" % missing
    assert not fails, "\n".join(fails[:40]) + ("\n… %d more" % (len(fails) - 40) if len(fails) > 40 else "")


SQL_COLS_JS = r"""() => {
  const body = document.querySelector('#body');
  body.innerHTML = `<article class="item"><pre class="code" id="c1"><code></code></pre>
    <ol class="order-answer"><li><button class="line mono placed" id="c3"></button></li></ol>
    <div class="order-pool"><button class="line mono" id="c2"></button></div>
    <div class="options"><button class="opt mono"><span class="opt-key">1</span><span class="opt-text" id="c4"></span></button></div></article>`;
  // 한 줄에 드는 가장 긴 글자 수(고정폭이라 'S'로 잼)
  const fit = (box, t) => { t.textContent = 'S'; const one = box.getBoundingClientRect().height; let k = 1;
    while (k < 80) { t.textContent = 'S'.repeat(k + 1); if (box.getBoundingClientRect().height > one + 0.5) break; k++; }
    t.textContent = ''; return k; };
  const g = (id) => document.querySelector(id), px = (id) => parseFloat(getComputedStyle(g(id)).fontSize);
  // 밑줄 span.us(escCode)는 자리 너비를 바꾸지 않는다: 'S' 38칸과 밑줄 38칸(감싼 것)의 높이·너비가 같아야 함
  const usFit = (box, t) => { const n = 38; t.textContent = 'S'.repeat(n); const h = box.getBoundingClientRect().height, w = t.getBoundingClientRect().width;
    t.innerHTML = '<span class="us-run">' + '<span class="us">_</span>'.repeat(n) + '</span>';
    const ok = Math.abs(box.getBoundingClientRect().height - h) < 0.5 && Math.abs(t.getBoundingClientRect().width - w) < 0.5; t.textContent = ''; return ok; };
  return { code: fit(g('#c1'), g('#c1 code')), pool: fit(g('#c2'), g('#c2')), placed: fit(g('#c3'), g('#c3')),
           opt: fit(g('#c4').closest('.opt'), g('#c4')),
           codePx: px('#c1'), linePx: px('#c2'), placedPx: px('#c3'), optPx: px('#c4'), vw: innerWidth,
           usFits: usFit(g('#c1'), g('#c1 code')) };
}"""


def test_sql_cols_fit():
    """B1·작업 16: 점검기(tests/content.js) 한도가 가장 좁은 휴대폰(iPhone 17e, 390px)에서 줄바꿈 없이 한 줄에 든다.
    SQL_COLS(38): 코드 상자(pre.code)·순서 문제 조각(.line). ORDER_COLS(33): 놓은 줄(.line.placed, 앞에 번호).
    OPT_COLS(31): 코드 모양 글자 보기(.opt.mono). 글씨는 13px 이상."""
    src = open(os.path.join(ROOT, "tests", "content.js"), encoding="utf-8").read()
    lim = {k: int(re.search(r"const %s = (\d+);" % k, src).group(1)) for k in ("SQL_COLS", "ORDER_COLS", "OPT_COLS")}
    with App("iPhone 17e") as a:
        a.start()
        a.page.click("#continue")
        a.page.wait_for_selector("#body")
        r = a.js(SQL_COLS_JS)
    print("    iPhone 17e fits: code %d, pool line %d, placed line %d, code option %d cols (limits %s)" % (
        r["code"], r["pool"], r["placed"], r["opt"], lim))
    assert r["code"] >= lim["SQL_COLS"] and r["pool"] >= lim["SQL_COLS"], (lim, r)
    assert r["placed"] >= lim["ORDER_COLS"], "placed order line wraps below ORDER_COLS: %s %s" % (lim, r)
    assert r["opt"] >= lim["OPT_COLS"], "code option wraps below OPT_COLS: %s %s" % (lim, r)
    assert min(r["codePx"], r["linePx"], r["placedPx"], r["optPx"]) >= 13, r
    assert r["usFits"], "38 wrapped underscores (span.us) do not take the same room as 38 letters: %s" % r


SHOW_CARD_JS = r"""() => {
  const card = document.querySelector('.card-view');
  const pre = card.querySelector('.example.show-only pre.code.show');
  const code = pre && pre.querySelector('code');
  const lh = code ? parseFloat(getComputedStyle(code).lineHeight) : 0;
  const lines = code ? code.textContent.split('\n').length : 0;
  const r = pre ? pre.getBoundingClientRect() : null;
  return { show: card.classList.contains('show-card'), dialect: (card.querySelector('.dialect') || {}).innerText || '',
    note: (card.querySelector('.show-note') || {}).innerText || '', code: code ? code.textContent : '',
    results: card.querySelectorAll('.sql-result, [data-sql], .rtable').length, buttons: card.querySelectorAll('button').length,
    exLabel: [...card.querySelectorAll('.ex-label')].map((e) => e.innerText).join(' / '),
    lines, rendered: code ? Math.round(code.getBoundingClientRect().height / lh) : 0,
    left: r && r.left, right: r && r.right, vw: innerWidth, px: pre ? parseFloat(getComputedStyle(pre).fontSize) : 0 };
}"""


UNDERSCORE_JS = r"""() => {
  // 밑줄 두 개 이상이 이어진 글자(LIKE '__%')는 고정폭 글꼴에서 한 줄로 붙어 보인다 → 글자마다 span.us로 감싸 조금 좁혀 그린다.
  // 돌려줌: 감싸지 않은 「__」 글자 조각, 이웃한 .us 두 개 사이의 보이는 틈(px), .us의 transform
  const root = document.querySelector('.screen.lesson') || document.body;
  const raw = [];
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  for (let n = w.nextNode(); n; n = w.nextNode()) if (n.nodeValue.includes('__')) raw.push(n.nodeValue.slice(0, 40));
  const gaps = [];
  for (const u of root.querySelectorAll('.us')) {
    const nx = u.nextSibling;
    if (!(nx && nx.nodeType === 1 && nx.classList.contains('us'))) continue;
    const a = u.getBoundingClientRect(), b = nx.getBoundingClientRect();
    if (!a.width || !b.width || Math.abs(a.top - b.top) > 1) continue;   // 숨은 것·줄바꿈 걸친 것 빼고
    gaps.push(+(b.left - a.right).toFixed(2));
  }
  const one = root.querySelector('.us');
  const ans = document.querySelector('#result:not([hidden]) .answer');
  const answerUs = ans && ans.textContent.includes('__') ? 1 : 0;   // 결과 창 「정답:」 줄에 이어진 밑줄이 있었나(감쌌는지는 raw가 봄)
  return { raw, gaps, answerUs, transform: one ? getComputedStyle(one).transform : null };
}"""


def test_underscore_gap():
    """fix round(4~6장 심화): 이어진 밑줄 '__'·'___'이 휴대폰(iPhone 17e) 고정폭 글꼴에서 한 줄로 붙어 보여 셀 수 없었다.
    4-A2를 끝까지 풀며 화면마다(결과 창 포함, 밑줄 무늬 글자 보기는 한 번 틀려 「정답:」 줄도): 「__」가 든 글자 조각이 남지 않음(모두 span.us), 이웃한 밑줄 사이 틈 1px 이상.
    밑줄 너비는 그대로라(transform) SQL_COLS 한 줄 칸 수는 test_sql_cols_fit가 따로 본다. 캡처 walk-4-A2-*.png"""
    seen = {"pairs": 0, "min": None, "answers": 0}

    def probe(a, kind):
        r = a.js(UNDERSCORE_JS)
        out = ["%s: underscore run not wrapped: %r" % (kind, x) for x in r["raw"]]
        out += ["%s: adjacent underscores gap %.2fpx < 1px (transform %s)" % (kind, g, r["transform"]) for g in r["gaps"] if g < 1]
        seen["pairs"] += len(r["gaps"])
        seen["answers"] += r["answerUs"]
        if r["gaps"]:
            seen["min"] = min(r["gaps"] + ([seen["min"]] if seen["min"] is not None else []))
        return out

    # 글자 보기(밑줄 무늬) 문제는 한 번 틀려 결과 창 「정답: '___'」 줄도 본다(answerFeedbackHTML)
    codey = lambda it: it["type"] == "choice" and isinstance(it["options"][it["answer"]], str) and "__" in it["options"][it["answer"]]
    shots, fails = walk_lesson("4-A2", "iPhone 17e", probe=probe, wrong_once=codey, probe_result=True)
    print("    4-A2 on iPhone 17e: %d screens, %d adjacent underscore pairs, smallest gap %s px, answer lines %d" % (
        len(shots), seen["pairs"], seen["min"], seen["answers"]))
    assert seen["pairs"] >= 20, seen
    assert seen["answers"] >= 1, "no wrong-answer 「정답」 line with underscores was probed: %s" % seen
    assert not fails, "\n".join(fails[:40])


LEDGER_Q_JS = """() => {
  const art = document.querySelector('article.item');
  if (!art) return null;
  const sqlText = [...art.querySelectorAll('pre.code, .order-pool .line, .sqlopt')].map((n) => n.dataset.sql || n.innerText).join(' ');
  const t = ['shops', 'items', 'customers', 'orders', 'order_items'].filter((x) => new RegExp('\\\\b' + x + '\\\\b').test(sqlText));
  return { q: (art.querySelector('h1.q') || {}).innerText || '', tables: t, btn: !!art.querySelector('#tablesbtn') };
}"""


def test_sheet_on_ledger_questions():
    """v0.2.1 (아이폰 확인): 1-2 「국밥의 값은?」·「shops 열 개수는?」에 「쓸 표 보기」가 없어 데이터를 볼 수 없었다.
    1-2를 끝까지 풀며 SQL에 장부 이름이 보이는 문제 화면마다 단추가 있어야 하고, 「국밥」 문제에서 시트를 열면 물건 40행이 다 보인다."""
    seen = {"ledger": 0, "gukbap": 0}

    def probe(a, kind):
        if kind not in ("choice", "blank", "order"):
            return []
        r = a.js(LEDGER_Q_JS)
        if not r or not r["tables"]:
            return []
        seen["ledger"] += 1
        out = [] if r["btn"] else ["no 쓸 표 보기 on ledger question %r (%s)" % (r["q"], r["tables"])]
        if r["btn"] and "국밥" in r["q"]:
            seen["gukbap"] += 1
            a.page.click("#tablesbtn")
            secs = _sheet_checks(a, {"items": "물건"})
            print("    국밥 sheet: %d rows, foot %r" % (secs[0]["rows"], secs[0]["foot"]))
            a.page.wait_for_timeout(600)  # 시트가 아래에서 다 올라온 뒤
            box = a.js("() => { const b = document.querySelector('.modal .btn.primary').getBoundingClientRect(); return { top: b.top, bottom: b.bottom, vh: innerHeight }; }")
            inner = a.js("() => [...document.querySelectorAll('.tables-sheet .rt-scroll')].map((n) => n.scrollHeight - n.clientHeight)")
            if any(d > 2 for d in inner):
                out.append("sheet table scrolls inside a small box (hidden rows %r px) — rows look like only 5" % inner)
            if not (box["top"] >= 0 and box["bottom"] <= box["vh"]):
                out.append("닫기 off screen with 40 rows: %r" % box)
            a.shot("sheet-1-2-gukbap.png", full=False)
            a.page.click(".modal .btn.primary")
            a.page.wait_for_selector(".modal-back", state="detached", timeout=3000)
        return out

    shots, fails = walk_lesson("1-2", probe=probe)
    print("    1-2: %d ledger question screens, 국밥 sheet opened %d" % (seen["ledger"], seen["gukbap"]))
    assert seen["ledger"] >= 3 and seen["gukbap"] >= 1, seen
    assert not fails, "\n".join(fails[:40])


SHEET_KEYS_JS = """() => {
  const sec = (t) => document.querySelector('.tables-sheet .tbl-sec[data-table="' + t + '"]');
  const li = (t, c) => { const s = sec(t); return s ? s.querySelector('li[data-col="' + c + '"]') : null; };
  const info = (n) => n ? { cls: n.className, svg: !!n.querySelector('svg.key-ic'), tag: (n.querySelector('.key-fk') || {}).innerText || '',
    sr: [...n.querySelectorAll('.sr')].map((x) => x.textContent), tagHidden: !!n.querySelector('.key-fk[aria-hidden="true"]'),
    right: Math.round(n.getBoundingClientRect().right) } : null;
  const lg = document.querySelector('.modal .tables-legend');
  const sheet = document.querySelector('.modal');
  return { orderId: info(li('orders', 'order_id')), custId: info(li('orders', 'customer_id')), status: info(li('orders', 'status')),
    custPk: info(li('customers', 'customer_id')), legend: lg ? lg.innerText.replace(/\\n/g, ' ') : null,
    legendSr: lg ? [...lg.querySelectorAll('.sr')].map((x) => x.textContent).join('') : '',
    styled: document.querySelectorAll('.modal [style]').length,
    vw: document.documentElement.clientWidth, sheetRight: Math.round(sheet.getBoundingClientRect().right),
    hscroll: document.documentElement.scrollWidth > document.documentElement.clientWidth };
}"""


def _check_sheet_keys(a, shot):
    """10-1 「customer_id가 가리키는 장부」 문제에서 쓸 표 보기를 열어 키 표시를 본다. 돌려줌: 문제점 목록"""
    out = []
    a.page.click("#tablesbtn")
    _sheet_checks(a, {"orders": "주문", "customers": "손님"})
    a.page.wait_for_timeout(600)
    k = a.js(SHEET_KEYS_JS)
    print("    sheet keys: order_id %s / customer_id %s / legend %r" % (k["orderId"], k["custId"], k["legend"]))
    if not (k["orderId"] and "key-pk" in k["orderId"]["cls"] and k["orderId"]["svg"] and k["orderId"]["sr"] == ["기본 키"]):
        out.append("orders.order_id has no primary key mark: %r" % k["orderId"])
    if not (k["custPk"] and "key-pk" in k["custPk"]["cls"] and k["custPk"]["svg"]):
        out.append("customers.customer_id has no primary key mark: %r" % k["custPk"])
    c = k["custId"]
    if not (c and c["tag"] == "→ customers" and c["tagHidden"] and not c["svg"] and c["sr"] == ["손님(customers) 장부의 번호를 가리켜요"]):
        out.append("orders.customer_id has no foreign key tag: %r" % c)
    if not (k["status"] and "key-" not in k["status"]["cls"] and not k["status"]["tag"]):
        out.append("orders.status should have no key mark: %r" % k["status"])
    if not (k["legend"] and "기본 키" in k["legend"] and "→" in k["legend"] and "다른 장부를 가리키는 번호" in k["legend"]):
        out.append("legend missing: %r" % k["legend"])
    if k["styled"]:
        out.append("style attributes in sheet: %d" % k["styled"])
    if k["hscroll"] or any(x and x["right"] > k["vw"] for x in (k["orderId"], k["custId"])):
        out.append("sheet rows overflow the screen: %r" % k)
    a.shot(shot, full=False)
    a.page.click(".modal .btn.primary")
    a.page.wait_for_selector(".modal-back", state="detached", timeout=3000)
    return out


def test_sheet_keys_10_1():
    """v0.5.1 「장부 설계도」: 10-1을 끝까지 풀며(셋째 카드 기본 키·외래 키 포함) 「customer_id는 어느 장부」 문제에서 쓸 표 보기를 열면
    orders 표의 order_id에 열쇠(기본 키), customer_id에 「→ customers」(외래 키), 맨 위에 범례. 아이폰 17 밝게 · 아이폰 SE 어둡게"""
    for dev, scheme, suffix in (("iPhone 17", None, ""), ("iPhone SE", "dark", "-se-dark")):
        seen = {"sheet": 0, "keycard": 0}

        def probe(a, kind, dev=dev, suffix=suffix, seen=seen):
            if kind == "card":
                if "기본 키" in (a.page.inner_text(".card-view") or ""):
                    seen["keycard"] += 1
                return []
            if kind != "choice":
                return []
            q = a.page.inner_text("article.item h1.q")
            if "customer_id는 어느 장부" not in q:
                return []
            seen["sheet"] += 1
            return _check_sheet_keys(a, "sheet-keys-10-1%s.png" % suffix)

        shots, fails = walk_lesson("10-1", device=dev, probe=probe, color_scheme=scheme, tag_suffix=suffix)
        print("    10-1 %s %s: %d screens, key card %d, sheet %d" % (dev, scheme or "light", len(shots), seen["keycard"], seen["sheet"]))
        assert seen["keycard"] == 1 and seen["sheet"] >= 1, seen
        assert not fails, "\n".join(fails[:40])


FAKE_BIP_JS = """() => {
  // 크롬의 「설치할 수 있어요」 신호를 흉내 낸다: prompt()를 부르면 표시를 남김
  window.__prompted = 0;
  const e = new Event("beforeinstallprompt", { cancelable: true });
  e.prompt = () => { window.__prompted++; return Promise.resolve(); };
  dispatchEvent(e);
}"""

SHEET_PROBE_JS = """() => {
  const m = document.querySelector('.modal.install');
  if (!m) return null;
  return { cls: m.className, steps: m.querySelectorAll('.ins-steps li').length, text: m.innerText,
           prompt: !!m.querySelector('#ins-prompt'), overflowX: m.scrollWidth > m.clientWidth + 1,
           okH: m.querySelector('#ins-ok').getBoundingClientRect().height,
           promptH: (m.querySelector('#ins-prompt') || { getBoundingClientRect: () => ({ height: 99 }) }).getBoundingClientRect().height };
}"""


def test_install_android():
    """v0.3.1 (사용자 요청): 안드로이드 크롬에서도 「홈 화면에 추가」 안내 — 설정 단추는 ⋮ 메뉴 3단계(사파리 공유·7일 경고 없음),
    크롬이 설치 신호를 주면 「바로 설치하기」 단추가 설치 창을 띄움, 첫 레슨을 끝내면 한 번 자동 안내, 넘침 없음·터치 44px."""
    with App("Pixel 7") as a:
        a.start()   # v0.3.3: 새 저장의 튜토리얼은 건너뜀
        a.page.click('[data-go="settings"]')
        a.page.wait_for_selector(".screen.settings")
        assert "인터넷이 없어도" in a.page.inner_text(".screen.settings")
        # 1) 신호 없이: 3단계만
        a.page.click("#install")
        a.page.wait_for_selector(".modal.install")
        r = a.js(SHEET_PROBE_JS)
        print("    android sheet:", {k: r[k] for k in ("cls", "steps", "prompt", "overflowX")})
        assert "android" in r["cls"] and r["steps"] == 3 and not r["prompt"], r
        assert "⋮" in r["text"] and "앱 설치" in r["text"] and "공유 버튼" not in r["text"] and "7일" not in r["text"], r["text"]
        assert not r["overflowX"] and r["okH"] >= 44, r
        a.shot("install-android.png")
        a.page.click("#ins-ok")
        a.page.wait_for_selector(".modal.install", state="detached")
        # 2) 설치 신호가 오면 「바로 설치하기」 → 설치 창(prompt) 한 번, 시트 닫힘
        a.js(FAKE_BIP_JS)
        a.page.click("#install")
        a.page.wait_for_selector("#ins-prompt")
        r = a.js(SHEET_PROBE_JS)
        assert r["prompt"] and r["promptH"] >= 44 and not r["overflowX"], r
        a.shot("install-android-prompt.png")
        a.page.click("#ins-prompt")
        a.page.wait_for_selector(".modal.install", state="detached")
        assert a.js("() => window.__prompted") == 1
        # 한 번 쓴 신호는 다시 못 쓰므로, 다시 열면 3단계만
        a.page.click("#install")
        a.page.wait_for_selector(".modal.install")
        assert not a.js(SHEET_PROBE_JS)["prompt"]
        a.page.click("#ins-ok")
    # 3) 첫 레슨을 끝내면 안드로이드에도 한 번 자동 안내(android 종류)
    with App("Pixel 7") as a:
        a.page.click("#go")
        a.page.wait_for_selector("#app[data-screen=tutorial] .screen.tutorial")
        a.page.click("#tut-skip")   # v0.3.3 튜토리얼 건너뛰기(설치 안내는 뜨지 않음: 아래 dismiss 없이)
        a.page.wait_for_selector("#app[data-screen=home] .screen.home")
        a.page.click("#continue")
        a.page.wait_for_selector(".screen.lesson")
        seen = []
        a.play("1-1", hook=lambda n, app: seen.append(app.js(SHEET_PROBE_JS)) if app.page.is_visible("#ins-ok") else None)
        a.page.wait_for_timeout(300)
        if a.page.is_visible("#ins-ok"):
            seen.append(a.js(SHEET_PROBE_JS))
        hits = [x for x in seen if x]
        assert hits and "android" in hits[0]["cls"], seen


def test_show_card():
    """판정 R30 (16장): 보기 전용 카드 { say, show, dialect }는 다른 데이터베이스 SQL을 이름표·「돌지 않아요」 안내와 함께 코드 상자로만 보인다.
    실행하지 않으므로 결과 표·실행 단추가 없다(실행기가 준비된 뒤에도). 가장 좁은 폰(iPhone 17e)·17에서 38칸 줄이 한 줄, 넘침 없음."""
    sd = _shot_dir()
    for dev in ["iPhone 17e", "iPhone 17"]:
        with App(dev) as a:
            a.start()
            want = next(c for c in a.lesson("1-1")["cards"] if c.get("show"))
            a.page.click("#continue")
            a.page.wait_for_selector(".card-view")
            a.page.click("#act")
            a.page.wait_for_selector(".card-view.show-card")
            a.page.wait_for_timeout(1500)   # 실행기가 깨어날 시간: 그래도 표가 생기면 안 됨
            r = a.js(SHOW_CARD_JS)
            print("    %s: %s" % (dev, {k: r[k] for k in ("dialect", "results", "buttons", "lines", "rendered", "px", "right", "vw")}))
            assert r["show"] and r["dialect"] == want["dialect"], r
            assert "돌지 않" in r["note"] and "실행 결과" not in r["exLabel"], r
            assert r["code"] == want["show"], r
            assert r["results"] == 0 and r["buttons"] == 0, "show card must not run: %s" % r
            assert r["lines"] == 3 and r["rendered"] == r["lines"], "show lines wrap at %s: %s" % (dev, r)
            assert r["left"] >= 0 and r["right"] <= r["vw"] and r["px"] >= 13, r
            m = measure(a, "show-card-%s" % slug(dev))
            assert not m["problems"] and not m["small"] and not m["errors"], m
            a.shot("show-card-%s.png" % slug(dev), full=True)
            shutil.copy(os.path.join(OUT, "show-card-%s.png" % slug(dev)), os.path.join(sd, "show-card-%s.png" % slug(dev)))
            # 「문제 풀기」로 넘어가면 평소 문제 화면
            a.page.click("#act")
            a.page.wait_for_selector("article.item")
            assert not a.errors, a.errors


# ---------------------------------------------------------------- 두억이의 가게 (v0.3 작업 7)

def _stall_shot_dir():
    d = os.path.join(ROOT, ".superpowers", "sdd", "2026-11-11-두억이와-SQL-v0.3", "shots")
    os.makedirs(d, exist_ok=True)
    return d


def _stall_seed(through_exam=True):
    """실제 1~3장 레슨을 끝낸 저장. through_exam=False면 3장 평가(3-5) 바로 앞까지"""
    done = ["%d-%d" % (c, i) for c in (1, 2, 3) for i in range(1, 6)]
    if not through_exam:
        done = done[:-1]
    return {"saveVer": 1, "xp": 300, "yeopjeon": 50, "completed_lessons": done,
            "current_lesson": "4-1" if through_exam else "3-5", "current_chapter": 4 if through_exam else 3,
            "grading_results": {k: {"perfect": True, "attempts": 1} for k in done}}


def _stall_intro_lines():
    out = subprocess.run(["node", "-e", "import('./data/lines.js').then(m => console.log(JSON.stringify(m.LINES.stall_intro.map(l => l.text))))"],
                         cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def _to_stall(a):
    """아래 탭 줄의 「가게」 칸으로 들어감(v0.3.2: 홈 카드 없음)"""
    a.page.click('.tabbar [data-go="stall"]')
    a.page.wait_for_selector("#app[data-screen=stall] .screen.stall")
    a.page.wait_for_timeout(150)


def _stall_tab(a):
    """가게 칸 상태: 잠김·점·aria"""
    return a.js("""() => { const b = document.querySelector('.tabbar [data-go="stall"]'); if (!b) return null;
      return { locked: b.classList.contains('locked'), dot: !!b.querySelector('.tab-dot'), lock: !!b.querySelector('.tab-lock'),
               disabled: b.getAttribute('aria-disabled'), label: b.getAttribute('aria-label'), text: b.innerText.trim(),
               tabs: [...document.querySelectorAll('.tabbar .tab')].map((t) => t.innerText.trim()) }; }""")


def _stall_measure(a, name, fails):
    a.page.wait_for_timeout(120)
    # 창이 아래에서 올라오는 0.22초 동안 재면 단추가 화면 밖으로 잡힌다(v0.3.3 전체 실행에서 타이밍에 따라 드러남) → 움직임이 끝난 뒤 잰다
    a.page.wait_for_function("() => document.getAnimations().every((x) => x.playState !== 'running' || x.effect?.getTiming().iterations === Infinity)")
    m = measure(a, name)
    for p in m["problems"]:
        fails.append("%s/%s: %s" % (a.device, name, p))
    if m["small"]:
        fails.append("%s/%s: small %s" % (a.device, name, m["small"]))
    return m


def test_stall_entrance():
    """v0.3.2: 입구는 아래 탭 줄의 「가게」 칸(홈 카드 없음). 잠김 → 알림만 / 3-5 통과 → 처음 열면 소개 대사, 두 번째는 없음"""
    sd = _stall_shot_dir()
    # 3장 평가 전: 자물쇠와 안내, 눌러도 안 열림
    with App("iPhone 17", save=_stall_seed(False), url=real_url()) as a:
        a.start()
        assert not a.page.query_selector(".stall-card"), "홈 가게 카드는 없앰"
        t = _stall_tab(a)
        assert t["locked"] and t["lock"] and t["disabled"] == "true", t
        a.page.click('.tabbar [data-go="stall"]', force=True)   # aria-disabled라 Playwright는 기다림: 사람처럼 그냥 누름
        a.page.wait_for_timeout(300)
        assert a.js("() => document.getElementById('app').dataset.screen") == "home"
        assert "가게는 3장 평가를 통과하면 열려요" in a.page.inner_text("#toasts")
        assert a.save().get("stall") is None
        assert not a.errors, a.errors
    # 3-5 통과: 열림, 처음 열면 소개 대사, 두 번째는 없음
    intro = _stall_intro_lines()
    with App("iPhone 17", save=_stall_seed(True), url=real_url()) as a:
        a.start()
        assert not _stall_tab(a)["locked"]
        _to_stall(a)
        assert not a.page.query_selector(".tabbar"), "가게 화면에는 탭 줄이 없음"
        said = a.page.inner_text(".stall-say")
        a.shot("stall-first-open.png", full=True)
        shutil.copy(os.path.join(OUT, "stall-first-open.png"), os.path.join(sd, "stall-first-open.png"))
        print("    intro: %s" % said)
        assert said in intro, (said, intro)
        s = a.save()["stall"]
        assert s["opened"] is True and s["day"] == 1 and s["money"] == 100, s
        assert "1일째" in a.page.inner_text(".stall-top")
        a.page.click("#stall-close")
        a.page.wait_for_selector(".screen.home")
        _to_stall(a)
        assert not a.page.query_selector(".stall-say")
        assert not a.errors, a.errors


SAW_REPLAY_JS = r"""() => { window.__sawReplay = false;
  new MutationObserver(() => { if (document.querySelector('.replay')) window.__sawReplay = true; })
    .observe(document.getElementById('app'), { childList: true, subtree: true }); }"""


def test_stall_day():
    sd = _stall_shot_dir()
    fails = []
    for dev in ["iPhone 17", "iPhone SE"]:
        with App(dev, save=_stall_seed(True), url=real_url()) as a:
            a.start()
            _to_stall(a)
            tag = slug(dev)
            _stall_measure(a, "stall-idle", fails)
            a.shot("stall-%s-idle.png" % tag, full=True)
            before = a.save()
            a.page.click("#open-day")
            a.page.wait_for_selector(".replay .replay-log li", timeout=30_000)
            a.page.wait_for_timeout(2600)   # 손님 몇 명이 오가게
            _stall_measure(a, "stall-replay", fails)
            a.page.wait_for_selector(".stall-svg .cust.in", timeout=10_000)
            a.page.wait_for_timeout(380)   # 걸어 들어오는 0.32초
            a.shot("stall-%s-replay.png" % tag)
            mid = a.save()["stall"]
            assert mid["day"] == 2, "saved before the replay ends: %s" % mid["day"]
            # 재생 중에는 결과를 미리 보이지 않음: 게시판은 아침의 의뢰(r01), 어제 장부 없음(첫날), 윗줄은 1일째
            assert "재고 채우기 칸이 열렸어" in a.page.inner_text(".req-line")
            assert not a.page.query_selector(".last") and not a.page.query_selector(".req-done")
            assert "1일째" in a.page.inner_text(".stall-top")
            assert a.page.get_attribute(".replay-log", "aria-live") is None
            a.page.click("#skip")
            a.page.wait_for_selector(".settle")
            settle = a.page.inner_text(".settle")
            assert a.page.get_attribute(".settle", "aria-live") == "polite"
            s = a.save()
            st = s["stall"]
            profit = st["last"]["summary"]["profit"]
            print("    %s: day %s, profit %s, xp %s→%s, settle %r" % (dev, st["day"], profit, before["xp"], s["xp"], " ".join(settle.split())[:160]))
            assert st["day"] == 2, st["day"]
            assert "2일째" in settle, settle
            assert ("%d냥" % abs(profit)) in settle, (profit, settle)
            assert "의뢰 완료! XP +5" in settle, settle
            assert s["xp"] - before["xp"] == 5, (before["xp"], s["xp"])
            assert "r01" in st["order"]["done"], st["order"]
            assert s["streak"]["todayXp"] >= 5, s["streak"]
            last = a.page.inner_text(".last")
            assert "재고 채우기" in last, last
            assert "2일째" in a.page.inner_text(".stall-top")
            _stall_measure(a, "stall-settle", fails)
            a.js("() => window.scrollTo(0, 0)")   # 붙박이 윗줄이 전체 캡처 중간에 찍히지 않게
            a.shot("stall-%s-settle.png" % tag, full=True)
            for n in ("idle", "settle"):
                shutil.copy(os.path.join(OUT, "stall-%s-%s.png" % (tag, n)), os.path.join(sd, "stall-%s-%s.png" % (tag, n)))
            shutil.copy(os.path.join(OUT, "stall-%s-replay.png" % tag), os.path.join(sd, "stall-%s-replay.png" % tag))
            # 칸 켜고 끄기(시작 칸 재고 채우기): 저장에 바로
            a.page.click('[data-slot="restock"]')
            assert a.save()["stall"]["slots"]["restock"]["on"] is False
            assert a.page.get_attribute('[data-slot="restock"]', "aria-checked") == "false"
            a.page.click('[data-slot="restock"]')
            assert a.save()["stall"]["slots"]["restock"]["on"] is True
            # 쓸 표 보기: 가게 장부 표 4개
            a.page.click("#stall-tables")
            a.page.wait_for_function("() => document.querySelectorAll('.tables-sheet .sql-result[data-filled]').length === 4", timeout=30_000)
            sheet = a.page.inner_text(".tables-sheet")
            assert "내 물건" in sheet and "인절미" in sheet and "단골 손님" in sheet, sheet[:300]
            _stall_measure(a, "stall-tables", fails)
            a.shot("stall-%s-tables.png" % tag)
            a.page.click(".modal .btn.primary")
            a.page.wait_for_selector(".modal", state="detached")
            assert not a.errors, a.errors
    # 움직임 줄이기: 재생 없이 정산 카드
    with App("iPhone 17", save=_stall_seed(True), url=real_url(), reduced=True) as a:
        a.start()
        _to_stall(a)
        a.js(SAW_REPLAY_JS)
        a.page.click("#open-day")
        a.page.wait_for_selector(".settle", timeout=30_000)
        saw = a.js("() => window.__sawReplay")
        print("    reduced motion: replay shown = %s" % saw)
        assert saw is False
        assert a.save()["stall"]["day"] == 2
        a.shot("stall-reduced-settle.png")
        assert not a.errors, a.errors
    assert not fails, "\n".join(fails)


def _stall_once(a, before_xp):
    """하루가 한 번만 지났는가: day 2, 첫 의뢰 하나, XP +5 한 번"""
    s = a.save()
    assert s["stall"]["day"] == 2, s["stall"]["day"]
    assert s["stall"]["order"]["done"] == ["r01"], s["stall"]["order"]
    assert s["xp"] == before_xp + 5, (before_xp, s["xp"])


def test_stall_double_open():
    # 두 번 빨리 누르기 → 하루는 한 번
    with App("iPhone 17", save=_stall_seed(True), url=real_url()) as a:
        a.start()
        _to_stall(a)
        xp0 = a.save()["xp"]
        a.js("() => { const b = document.querySelector('#open-day'); b.click(); b.click(); b.dispatchEvent(new MouseEvent('click', { bubbles: true })); }")
        a.page.wait_for_function("() => JSON.parse(localStorage.getItem('dueogi-sql-save')).stall.day >= 2", timeout=30_000)
        a.page.wait_for_selector(".replay, .settle")
        a.page.wait_for_timeout(800)
        _stall_once(a, xp0)
        if a.page.is_visible("#skip"):
            a.page.click("#skip")
        a.page.wait_for_selector(".settle")
        _stall_once(a, xp0)
        assert not a.errors, a.errors
    # 재생 중에 홈으로 나갔다 오기 → day 2 그대로, 오류 없음
    with App("iPhone 17", save=_stall_seed(True), url=real_url()) as a:
        a.start()
        _to_stall(a)
        xp0 = a.save()["xp"]
        a.page.click("#open-day")
        a.page.wait_for_selector(".replay .replay-log li", timeout=30_000)
        a.page.wait_for_timeout(500)
        a.page.click("#stall-close")
        a.page.wait_for_selector(".screen.home")
        a.page.wait_for_timeout(1500)
        _stall_once(a, xp0)
        _to_stall(a)
        a.page.wait_for_timeout(1500)
        _stall_once(a, xp0)
        assert "2일째" in a.page.inner_text(".stall-top")
        assert not a.page.query_selector(".replay")
        assert a.page.is_enabled("#open-day")
        assert not a.errors, a.errors
    # 계산 중(저장 전)에 나갔다 오기 → 저장은 한 번, 돌아온 화면은 끝난 뒤 새 상태로 + 의뢰 완료 알림
    with App("iPhone 17", save=_stall_seed(True), url=real_url()) as a:
        a.start()
        _to_stall(a)
        xp0 = a.save()["xp"]
        a.js("() => { document.querySelector('#open-day').click(); document.querySelector('#stall-close').click(); }")
        a.page.wait_for_selector(".screen.home")
        _to_stall(a)
        a.page.wait_for_function("() => JSON.parse(localStorage.getItem('dueogi-sql-save')).stall.day >= 2", timeout=30_000)
        a.page.wait_for_function("() => document.querySelector('.stall-top') && document.querySelector('.stall-top').innerText.includes('2일째')", timeout=10_000)
        a.page.wait_for_timeout(800)
        _stall_once(a, xp0)
        assert a.page.is_enabled("#open-day")
        assert "의뢰 완료! XP +5" in a.page.inner_text("#toasts")
        assert not a.errors, a.errors


TIMEOUT_TEXT = "오늘은 장부 셈이 너무 오래 걸려 칸들이 쉬었어요"


def test_stall_engine_fail():
    # 실행기를 못 받음(load): 하루가 지나지 않고, XP 그대로, 안내, 단추가 다시 켜짐
    with App("iPhone 17", save=_stall_seed(True), url=real_url()) as a:
        a.start()
        _to_stall(a)
        xp0 = a.save()["xp"]
        a.js("() => { window.__dueogi.ctx.sql.runLedger = async () => ({ results: [], error: 'load', timeout: false }); }")
        a.page.click("#open-day")
        a.page.wait_for_function("() => (document.getElementById('toasts') || {}).innerText && document.getElementById('toasts').innerText.includes('실행기 준비 중이에요')", timeout=10_000)
        a.page.wait_for_selector("#open-day:not([disabled])")
        s = a.save()
        print("    load: day %s, xp %s, toast %r" % (s["stall"]["day"], s["xp"], a.page.inner_text("#toasts")))
        assert s["stall"]["day"] == 1 and s["xp"] == xp0, (s["stall"]["day"], s["xp"])
        assert s["stall"]["order"]["done"] == []
        assert not a.page.query_selector(".replay, .settle")
        assert "1일째" in a.page.inner_text(".stall-top")
        a.errors = [e for e in a.errors if "장 열기 실패" not in e]
        assert not a.errors, a.errors
    # 묶음 전체 시간 초과: 하루는 지나고, 쉰 칸 줄은 하나(어느 칸 탓도 하지 않음)
    with App("iPhone 17", save=_stall_seed(True), url=real_url()) as a:
        a.start()
        _to_stall(a)
        xp0 = a.save()["xp"]
        a.js("() => { window.__dueogi.ctx.sql.runLedger = async () => ({ results: [], error: 'timeout', timeout: true }); }")
        a.page.click("#open-day")
        a.page.wait_for_selector(".replay-log li.rest", timeout=30_000)
        a.page.wait_for_timeout(1200)
        rest = a.js("() => [...document.querySelectorAll('.replay-log li.rest')].map((li) => li.textContent)")
        log = a.page.inner_text(".replay-log")
        print("    timeout: rest lines %s" % rest)
        assert rest == [TIMEOUT_TEXT], rest
        assert "재고 채우기" not in log, log
        a.page.click("#skip")
        a.page.wait_for_selector(".settle")
        s = a.save()
        assert s["stall"]["day"] == 2, s["stall"]["day"]
        assert s["xp"] == xp0 and s["stall"]["order"]["done"] == [], (s["xp"], s["stall"]["order"])   # 칸이 쉬어 첫 의뢰는 아직
        last = a.page.inner_text(".last")
        assert "장부 셈이 너무 오래 걸렸어요" in last and "ON" not in last, last
        assert not a.errors, a.errors

def _seed_through(last_ch, stall=None):
    """1~last_ch장 레슨(평가 포함)을 끝낸 저장. stall을 주면 가게 상태도"""
    done = ["%d-%d" % (c, i) for c in range(1, last_ch + 1) for i in range(1, 6)]
    s = {"saveVer": 1, "xp": 300, "yeopjeon": 50, "completed_lessons": done,
         "current_lesson": "%d-1" % (last_ch + 1), "current_chapter": last_ch + 1,
         "grading_results": {k: {"perfect": True, "attempts": 1} for k in done}}
    if stall is not None:
        s["stall"] = stall
    return s


def _to_editor(a, slot):
    a.page.click('[data-edit="%s"]' % slot)
    a.page.wait_for_selector(".screen.slot-editor")
    a.page.wait_for_timeout(120)


def _placed(a, part):
    """그 자리에 놓인 카드 글자들(숫자 카드는 값)"""
    return a.js("(p) => [...document.querySelectorAll(`.sp-part[data-part='${p}'] [data-k]`)].map((b) => b.dataset.text)", part)


def _save_label(a):
    return a.page.inner_text("#sp-save").strip()


def test_stall_slot_edit():
    sd = _stall_shot_dir()
    fails = []
    # 1) 3장까지 통과: 재고 채우기 고치기 → 숫자 카드 4 → 시험 실행 → 저장
    for dev in ["iPhone 17", "iPhone SE"]:
        tag = slug(dev)
        with App(dev, save=_stall_seed(True), url=real_url()) as a:
            a.start()
            _to_stall(a)
            _to_editor(a, "restock")
            assert _placed(a, "where") == ["stock", "<", "1"], _placed(a, "where")
            assert _save_label(a) == "그래도 저장", _save_label(a)
            # 잠긴 카드: AND는 흐리고 「4장을 끝내면 열려요」, 누를 수 없음(단추가 아님)
            and_lock = a.js("""() => { const c = [...document.querySelectorAll('.sp-picker .bcard.locked')].find((x) => x.dataset.text === 'AND');
                return c ? { tag: c.tagName, row: c.closest('.sp-lockrow').innerText, op: getComputedStyle(c).opacity } : null; }""")
            assert and_lock and and_lock["tag"] == "SPAN" and "4장을 끝내면 열려요" in and_lock["row"], and_lock
            assert float(and_lock["op"]) < 0.8, and_lock
            assert not a.page.query_selector("#sp-mode"), "전체 조립은 7장 뒤"
            _stall_measure(a, "slot-editor", fails)
            a.js("() => window.scrollTo(0, 0)")
            a.shot("slot-editor-%s-open.png" % tag, full=True)
            for _ in range(3):
                a.page.click(".sp-part[data-part='where'] .sp-bump[data-d='1']")
            assert _placed(a, "where") == ["stock", "<", "4"], _placed(a, "where")
            # 고를 때 조립 줄이 화면 밖이어도: 아래 줄에 지금 SQL 한 줄 + 알림
            assert a.page.inner_text(".sp-preview").strip().endswith("WHERE stock < 4"), a.page.inner_text(".sp-preview")
            assert "4" in a.page.inner_text(".sp-live"), a.page.inner_text(".sp-live")
            a.page.click("#sp-test")
            a.page.wait_for_selector(".sp-result .rtable", timeout=30_000)
            line = a.page.inner_text(".sp-accept")
            print("    %s: test line %r" % (dev, line))
            assert line.startswith("→") and "짚신을 채워요" in line, line
            assert "짚신" in a.page.inner_text(".sp-result .rtable")
            assert _save_label(a) == "저장", _save_label(a)
            _stall_measure(a, "slot-editor-tested", fails)
            a.page.wait_for_timeout(150)   # 편집기가 결과를 스스로 보이는 자리로 올림
            vis = a.js("() => { const r = document.querySelector('.sp-accept').getBoundingClientRect(), d = document.querySelector('.sp-dock').getBoundingClientRect(); return r.bottom <= d.top + 1 && r.top >= 0; }")
            assert vis, "풀이 줄이 저장 줄에 가림"
            a.shot("slot-editor-%s-tested.png" % tag)
            day0 = a.save()["stall"]["day"]
            a.page.click("#sp-save")
            a.page.wait_for_selector(".screen.stall")
            st = a.save()["stall"]
            assert st["day"] == day0, "저장은 하루를 넘기지 않음"
            assert st["slots"]["restock"]["parts"]["where"][2] == {"c": "num", "n": 4}, st["slots"]["restock"]
            sql = a.page.inner_text(".slot:has([data-edit='restock']) .slot-sql")
            assert sql.endswith("WHERE stock < 4"), sql
            # 고친 뒤 시험은 다시 「그래도 저장」, 빈자리는 막힘, 나갈 때 확인 → 버림
            _to_editor(a, "restock")
            a.page.click("#sp-test")
            a.page.wait_for_selector(".sp-result .rtable", timeout=30_000)
            assert _save_label(a) == "저장"
            a.page.click(".sp-part[data-part='where'] .sp-bump[data-d='-1']")
            assert _save_label(a) == "그래도 저장", _save_label(a)
            assert not a.page.query_selector(".sp-result .rtable"), "고치면 지난 시험 결과는 지움"
            for _ in range(3):
                a.page.click(".sp-part[data-part='where'] [data-k='0']")
            assert _placed(a, "where") == []
            assert a.page.is_disabled("#sp-save")
            assert "빈자리를 채워 주세요" in a.page.inner_text(".sp-dock")
            # 빈자리를 누르면 그 자리가 고르는 자리, 카드를 누르면 붙음
            a.page.click(".sp-part[data-part='where'] .sp-hole")
            a.page.click(".sp-picker button.bcard[data-text='price']")
            assert _placed(a, "where") == ["price"]
            assert "price 놓았어요" in a.page.inner_text(".sp-live"), a.page.inner_text(".sp-live")
            assert a.page.inner_text(".sp-preview").strip().endswith("WHERE price"), a.page.inner_text(".sp-preview")
            a.page.locator(".sp-picker .sp-group").last.scroll_into_view_if_needed()
            a.shot("slot-editor-%s-picking.png" % tag)
            _stall_measure(a, "slot-editor-edit", fails)
            a.page.click("#sp-close")
            a.page.wait_for_selector(".modal")
            assert "버리" in a.page.inner_text(".modal")
            a.page.click(".modal .btn.coral")
            a.page.wait_for_selector(".screen.stall")
            assert a.save()["stall"]["slots"]["restock"]["parts"]["where"][2] == {"c": "num", "n": 4}
            # 시험 실행 중에 고치면: 그 실행 결과는 버리고 「그래도 저장」 그대로
            _to_editor(a, "restock")
            a.js("""() => { const s = window.__dueogi.ctx.sql; const orig = s.runLedger.bind(s); window.__rl = orig;
                s.runLedger = (l, q) => new Promise((ok) => setTimeout(() => ok(orig(l, q)), 1500)); }""")
            a.page.click("#sp-test")
            a.page.wait_for_selector(".sp-result p.muted")
            a.page.click(".sp-part[data-part='where'] .sp-bump[data-d='1']")
            assert _save_label(a) == "그래도 저장", _save_label(a)
            a.page.wait_for_timeout(2500)
            assert not a.page.query_selector(".sp-result .rtable"), "고치기 전에 시작한 시험 결과가 보임"
            assert _save_label(a) == "그래도 저장", _save_label(a)
            a.js("() => { window.__dueogi.ctx.sql.runLedger = window.__rl; }")
            a.page.click("#sp-close")
            a.page.wait_for_selector(".modal")
            a.page.click(".modal .btn.coral")
            a.page.wait_for_selector(".screen.stall")
            # 바꾼 것 없이 나가면 묻지 않음
            _to_editor(a, "restock")
            a.page.click("#sp-close")
            a.page.wait_for_selector(".screen.stall")
            assert not a.page.query_selector(".modal")
            assert not a.errors, a.errors
            for n in ("open", "tested", "picking"):
                shutil.copy(os.path.join(OUT, "slot-editor-%s-%s.png" % (tag, n)), os.path.join(sd, "slot-editor-%s-%s.png" % (tag, n)))
    # 2) 7장까지 통과: 「전체 조립」으로 바꾸면 같은 SQL이 카드로, 틀로 돌아가기는 확인 뒤 저장한 틀
    restock = {"on": True, "mode": "frame", "parts": {"where": [{"c": "col_stock"}, {"c": "op_lt"}, {"c": "num", "n": 4}]}}
    with App("iPhone 17", save=_seed_through(7, {"v": 1, "seed": 7, "opened": True, "slots": {"restock": restock}}), url=real_url()) as a:
        a.start()
        _to_stall(a)
        _to_editor(a, "restock")
        a.page.click("#sp-mode")
        a.page.wait_for_selector(".sp-part[data-part='full']")
        full = " ".join(_placed(a, "full"))
        print("    full: %r" % full)
        assert full == "SELECT name FROM items WHERE stock < 4", full
        _stall_measure(a, "slot-editor-full", fails)
        a.js("() => window.scrollTo(0, 0)")
        a.shot("slot-editor-iphone-17-full.png", full=True)
        a.page.click(".sp-part[data-part='full'] [data-k='1']")      # name 빼기
        a.page.click(".sp-picker button.bcard[data-text='item_id']")  # 끝에 붙음
        a.page.click("#sp-mode")
        a.page.wait_for_selector(".modal")
        assert "전체 조립으로 고친 것은 사라져요" in a.page.inner_text(".modal")
        a.page.click(".modal .btn.coral")
        a.page.wait_for_selector(".sp-part[data-part='where']")
        assert _placed(a, "where") == ["stock", "<", "4"], _placed(a, "where")
        # 저장하지 않은 틀 고침도 전체 → 틀에서 그대로(바꾼 순간의 틀을 되살림)
        a.page.click(".sp-part[data-part='where'] [data-k='2']")
        assert _placed(a, "where") == ["stock", "<"]
        a.page.click("#sp-mode")
        a.page.wait_for_selector(".sp-part[data-part='full']")
        a.page.click("#sp-mode")
        a.page.wait_for_selector(".modal")
        a.page.click(".modal .btn.coral")
        a.page.wait_for_selector(".sp-part[data-part='where']")
        assert _placed(a, "where") == ["stock", "<"], _placed(a, "where")
        a.page.click(".sp-picker button.bcard[data-c='num']")
        for _ in range(3):
            a.page.click(".sp-part[data-part='where'] .sp-bump[data-d='1']")
        assert _placed(a, "where") == ["stock", "<", "4"], _placed(a, "where")
        # 전체 조립으로 저장
        a.page.click("#sp-mode")
        a.page.wait_for_selector(".sp-part[data-part='full']")
        a.page.click("#sp-test")
        a.page.wait_for_selector(".sp-result .rtable", timeout=30_000)
        a.page.click("#sp-save")
        a.page.wait_for_selector(".screen.stall")
        st = a.save()["stall"]["slots"]["restock"]
        assert st["mode"] == "full" and len(st["parts"]["full"]) == 8, st
        # 하루 보고(전체 조립 칸): SELECT COUNT(*) FROM items → 「→ 보고: 6」
        _to_editor(a, "report")
        assert not a.page.query_selector("#sp-mode"), "전체만 쓰는 칸은 바꾸기 없음"
        for t in ("SELECT", "COUNT(*)", "FROM", "items"):
            a.page.click(".sp-picker button.bcard[data-text='%s']" % t)
        a.page.click("#sp-test")
        a.page.wait_for_selector(".sp-result .rtable", timeout=30_000)
        line = a.page.inner_text(".sp-accept")
        assert line == "→ 보고: 6", line
        a.page.click("#sp-save")
        a.page.wait_for_selector(".screen.stall")
        assert "SELECT COUNT(*) FROM items" in a.page.inner_text(".slot:has([data-edit='report']) .slot-sql")
        # 오류 SQL: 레슨과 같은 한국어 안내, 「그래도 저장」
        _to_editor(a, "discount")
        for t in ("price", "<", "AND"):
            a.page.click(".sp-picker button.bcard[data-text='%s']" % t)
        a.page.click("#sp-test")
        a.page.wait_for_selector(".sp-result .err-panel", timeout=30_000)
        err = a.page.inner_text(".sp-result")
        print("    error: %r" % " ".join(err.split())[:120])
        assert _save_label(a) == "그래도 저장"
        _stall_measure(a, "slot-editor-error", fails)
        a.shot("slot-editor-iphone-17-error.png")
        for n in ("full", "error"):
            shutil.copy(os.path.join(OUT, "slot-editor-iphone-17-%s.png" % n), os.path.join(sd, "slot-editor-iphone-17-%s.png" % n))
        assert not a.errors, a.errors
    assert not fails, "\n".join(fails)


# ---------------------------------------------------------------- v0.3.2 개발자 모드 · 가게 칸 · 비우기

def _v032_shot_dir():
    d = os.path.join(ROOT, ".superpowers", "sdd", "v0.3.2", "shots")
    os.makedirs(d, exist_ok=True)
    return d


def _keep(a, name, d, full=False):
    """캡처를 tests/out/flow와 보고서 폴더에 함께"""
    a.shot(name, full=full)
    shutil.copy(os.path.join(OUT, name), os.path.join(d, name))


def _measure_ok(a, name, fails):
    a.page.wait_for_timeout(120)
    m = measure(a, name)
    for p in m["problems"]:
        fails.append("%s/%s: %s" % (a.device, name, p))
    if m["small"]:
        fails.append("%s/%s: small %s" % (a.device, name, m["small"]))
    return m


def _raw(a, key):
    return a.js("(k) => localStorage.getItem(k)", key)


def _go_tab(a, name):
    a.page.click('.tabbar [data-go="%s"]' % name)
    a.page.wait_for_selector("#app[data-screen=%s]" % name)
    a.page.wait_for_timeout(150)


BAND_JS = r"""() => { const b = document.getElementById('dev-banner'); if (!b) return null;
  const r = b.getBoundingClientRect(), cs = getComputedStyle(b);
  const h = document.querySelector('header.status, .lesson-top, .stall-top');
  const first = h ? (h.firstElementChild || h).getBoundingClientRect() : null;
  return { hidden: b.hidden, display: cs.display, pos: cs.position, top: r.top, bottom: r.bottom, h: r.height, text: b.innerText.trim(),
           bg: cs.backgroundImage.slice(0, 40), on: document.documentElement.classList.contains('dev-on'),
           contentTop: first ? first.top : null, events: cs.pointerEvents }; }"""


def test_dev_mode():
    """설정 맨 아래 개발자 모드: 켤 때 확인(그만두기 → 그대로), 켜면 띠·17-5·6-A3·가게 8장 카드 열림, 새로고침 유지,
    끄면(확인 없음) 학습 기록 저장·이어 하기 칸이 한 글자도 그대로(XP 40·5레슨)"""
    sd = _v032_shot_dir()
    done = ["1-%d" % i for i in range(1, 6)]
    seed = {"saveVer": 1, "xp": 40, "yeopjeon": 30, "completed_lessons": done, "current_lesson": "2-1", "current_chapter": 2,
            "grading_results": {k: {"perfect": True, "attempts": 1} for k in done}}
    fails = []
    with App("iPhone 17", save=seed, url=real_url()) as a:
        a.start()
        assert _stall_tab(a)["locked"], "학습 기록은 1장만: 가게 잠김"
        learner = _raw(a, SAVE_KEY)
        resume0 = _raw(a, RESUME_KEY)
        _go_tab(a, "settings")
        a.page.locator("#dev").scroll_into_view_if_needed()
        assert a.page.get_attribute("#dev", "aria-checked") == "false"
        last = a.js("() => { const ps = [...document.querySelectorAll('.screen.settings main > section')]; return ps[ps.length - 1].className; }")
        assert "devmode" in last, "개발자 모드는 설정 맨 아래 칸: %s" % last
        # 켜기 → 확인 창 → 그만두기: 그대로
        a.page.click("#dev")
        a.page.wait_for_selector(".modal")
        assert "개발자 모드를 켤까요?" in a.page.inner_text(".modal")
        a.page.click(".modal .btn.ghost")
        a.page.wait_for_selector(".modal", state="detached")
        assert a.page.get_attribute("#dev", "aria-checked") == "false"
        assert a.js(BAND_JS)["hidden"] is True
        assert _raw(a, "dueogi-sql.dev") is None
        # 켜기 → 확인
        a.page.click("#dev")
        a.page.wait_for_selector(".modal")
        _keep(a, "dev-confirm-iphone-17.png", sd)
        a.page.click(".modal .btn.primary")
        a.page.wait_for_selector(".screen.settings #dev[aria-checked=true]")
        assert "켜져 있어요 · 끄면 학습 기록으로 돌아가요" in a.page.inner_text("#dev-note")
        assert _raw(a, "dueogi-sql.dev") == "1"
        band = a.js(BAND_JS)
        print("    band: %s" % band)
        assert band["display"] != "none" and band["pos"] == "fixed" and band["top"] == 0 and band["h"] >= 21 and band["text"] == "개발자 모드", band
        assert band["events"] == "none" and band["on"], band
        dev_save = json.loads(_raw(a, SAVE_KEY + ".dev"))
        assert dev_save.get("dev_mode") is True and dev_save["xp"] == 0, dev_save
        a.page.locator("#dev").scroll_into_view_if_needed()
        _keep(a, "dev-settings-on-iphone-17.png", sd)
        _measure_ok(a, "dev-settings", fails)
        # 학습 길: 17-5·6-A3 열림, 눌러서 레슨이 열림
        _go_tab(a, "home")
        band = a.js(BAND_JS)
        assert band["contentTop"] is not None and band["contentTop"] >= band["bottom"] - 0.5, "상태 줄이 띠 밑에 가려짐: %s" % band
        _keep(a, "dev-home-iphone-17.png", sd)
        _measure_ok(a, "dev-home", fails)
        st = a.js("() => ({ a: window.__dueogi.ctx.lessonState('17-5'), b: window.__dueogi.ctx.lessonState('6-A3'), c: window.__dueogi.ctx.lessonState('1-1') })")
        assert st == {"a": "open", "b": "open", "c": "open"}, st
        assert "open" in a.page.get_attribute('.node[data-lesson="17-5"]', "class")
        assert "open" in a.page.get_attribute('.star-node[data-lesson="6-A3"]', "class")
        a.page.locator('.node[data-lesson="17-5"]').scroll_into_view_if_needed()
        a.page.click('.node[data-lesson="17-5"]')
        a.page.wait_for_selector(".screen.lesson")
        lt = a.js(BAND_JS)
        assert lt["contentTop"] >= lt["bottom"] - 0.5, "레슨 위 줄이 띠 밑에: %s" % lt
        _keep(a, "dev-lesson-17-5-iphone-17.png", sd)
        a.page.click("#quit")
        a.page.wait_for_timeout(300)
        if a.page.query_selector(".modal"):
            a.page.click(".modal .btn.ghost")
        a.page.wait_for_selector(".screen.home")
        a.page.locator('.star-node[data-lesson="6-A3"]').scroll_into_view_if_needed()
        a.page.click('.star-node[data-lesson="6-A3"]')
        a.page.wait_for_selector(".screen.lesson")
        a.page.click("#quit")
        a.page.wait_for_timeout(300)
        if a.page.query_selector(".modal"):
            a.page.click(".modal .btn.ghost")
        a.page.wait_for_selector(".screen.home")
        # 가게: 열림, 칸 6개 모두 열림, 8장(best) 칸 편집기의 카드 모두 열림
        assert not _stall_tab(a)["locked"]
        _to_stall(a)
        assert not a.page.query_selector(".slot.locked"), "칸이 잠김"
        assert len(a.page.query_selector_all(".slot")) == 6
        stp = a.js(BAND_JS)
        assert stp["contentTop"] >= stp["bottom"] - 0.5, "가게 위 줄이 띠 밑에: %s" % stp
        _keep(a, "dev-stall-iphone-17.png", sd)
        _measure_ok(a, "dev-stall", fails)
        _to_editor(a, "best")
        locked = a.js("() => document.querySelectorAll('.sp-picker .bcard.locked').length")
        has = a.js("() => ['GROUP BY', 'HAVING', 'SUM('].map((t) => !!document.querySelector(`.sp-picker button.bcard[data-text='${t}']`))")
        print("    dev editor(best): locked cards %s, GROUP BY/HAVING/SUM( buttons %s" % (locked, has))
        assert locked == 0 and all(has), (locked, has)
        a.page.click("#sp-close")
        a.page.wait_for_selector(".screen.stall")
        # 개발자 저장에서 하루 열기·칸 켜고 끄기(여러 번 저장)
        a.page.click("#open-day")
        a.page.wait_for_selector(".replay, .settle", timeout=30_000)
        if a.page.is_visible("#skip"):
            a.page.click("#skip")
        a.page.wait_for_selector(".settle")
        a.page.click('[data-slot="restock"]')
        a.page.click('[data-slot="restock"]')
        dev_save = json.loads(_raw(a, SAVE_KEY + ".dev"))
        assert dev_save["stall"]["day"] == 2, dev_save["stall"]["day"]
        assert _raw(a, SAVE_KEY) == learner, "켜 있는 동안 학습 기록 저장이 바뀜"
        # 새로고침해도 켜짐
        a.page.click("#stall-close")
        a.page.wait_for_selector(".screen.home")
        a.page.reload()
        a.page.wait_for_selector(".screen.splash #go", timeout=20_000)
        assert a.js(BAND_JS)["display"] != "none", "새로고침 뒤 띠가 사라짐"
        _keep(a, "dev-splash-iphone-17.png", sd)
        a.start()
        assert a.js("() => window.__dueogi.ctx.dev") is True
        assert a.save()["xp"] == 40, "a.save()는 학습 기록 칸"
        assert a.js("() => window.__dueogi.ctx.save.stall.day") == 2
        # 끄기: 확인 창 없이, 학습 기록 그대로
        _go_tab(a, "settings")
        a.page.locator("#dev").scroll_into_view_if_needed()
        a.page.click("#dev")
        a.page.wait_for_selector(".screen.settings #dev[aria-checked=false]")
        assert not a.page.query_selector(".modal"), "끌 때는 확인 창이 없음"
        assert not a.page.query_selector("#dev-note")
        assert a.js(BAND_JS)["display"] == "none"
        assert _raw(a, "dueogi-sql.dev") is None
        assert _raw(a, SAVE_KEY) == learner, "학습 기록 저장 원문이 바뀜"
        assert _raw(a, RESUME_KEY) == resume0, "이어 하기 칸이 바뀜"
        s = a.save()
        print("    off: learner xp %s, lessons %s" % (s["xp"], s["completed_lessons"]))
        assert s["xp"] == 40 and s["completed_lessons"] == done and "dev_mode" not in s
        _go_tab(a, "home")
        assert _stall_tab(a)["locked"]
        assert "locked" in a.page.get_attribute('.node[data-lesson="17-5"]', "class")
        assert not a.errors, a.errors
    # 아이폰 SE: 띠가 켜진 설정·홈 넘침 없음, 터치 44px
    with App("iPhone SE", save=seed, url=real_url()) as a:
        a.js("() => localStorage.setItem('dueogi-sql.dev', '1')")
        a.page.reload()
        a.page.wait_for_selector(".screen.splash #go", timeout=20_000)
        a.start()
        _keep(a, "dev-home-iphone-se.png", sd)
        _measure_ok(a, "dev-home", fails)
        _go_tab(a, "settings")
        a.page.locator("#dev").scroll_into_view_if_needed()
        _keep(a, "dev-settings-on-iphone-se.png", sd)
        _measure_ok(a, "dev-settings", fails)
        b = a.js(BAND_JS)
        assert b["contentTop"] >= b["bottom"] - 0.5, b
        assert not a.errors, a.errors
    assert not fails, "\n".join(fails)


def test_stall_tab():
    """아래 탭 줄 5칸(학습·가게·배지·의상실·설정). 3장 평가 전 잠김(알림만), 3-5를 실제로 통과하면 열리고 새 소식 점,
    가게 「<」는 들어온 화면으로, 홈 카드 없음, 넘침·터치"""
    sd = _v032_shot_dir()
    fails = []
    for dev in ["iPhone 17", "iPhone SE"]:
        tag = slug(dev)
        with App(dev, save=_stall_seed(False), url=real_url()) as a:
            a.start()
            t = _stall_tab(a)
            print("    %s locked tab: %s" % (dev, t))
            assert t["tabs"] == ["학습", "가게", "배지", "의상실", "설정"], t["tabs"]
            assert t["locked"] and t["lock"] and not t["dot"] and t["disabled"] == "true", t
            assert "잠김" in t["label"] and "3장 평가를 통과하면 열려요" in t["label"], t
            assert not a.page.query_selector(".stall-card") and "두억이의 가게" not in a.page.inner_text("main")
            _keep(a, "tab-locked-%s.png" % tag, sd)
            _measure_ok(a, "home-5tabs-locked", fails)
            # 잠긴 칸: 다른 화면에서 눌러도 알림만
            _go_tab(a, "badges")
            a.page.click('.tabbar [data-go="stall"]', force=True)   # aria-disabled라 Playwright는 기다림: 사람처럼 그냥 누름
            a.page.wait_for_timeout(300)
            assert a.js("() => document.getElementById('app').dataset.screen") == "badges"
            assert "가게는 3장 평가를 통과하면 열려요" in a.page.inner_text("#toasts")
            # 3-5를 실제로 통과 → 홈으로 → 열림 + 점
            _go_tab(a, "home")
            a.page.click("#continue")
            a.page.wait_for_selector(".screen.lesson")
            assert a.lesson("3-5")["isExam"] is True
            a.play("3-5")
            a.dismiss()
            a.page.click("#home")
            a.page.wait_for_selector(".screen.home")
            a.dismiss()
            t = _stall_tab(a)
            print("    %s after 3-5: %s" % (dev, t))
            assert not t["locked"] and t["disabled"] is None and t["dot"] and "새 소식" in (t["label"] or ""), t
            _keep(a, "tab-dot-%s.png" % tag, sd)
            _measure_ok(a, "home-5tabs-dot", fails)
            # 배지에서 들어가 「<」 → 배지로
            _go_tab(a, "badges")
            assert _stall_tab(a)["dot"]
            _to_stall(a)
            assert not a.page.query_selector(".tabbar")
            assert "배지로" in a.page.get_attribute("#stall-close", "aria-label")
            a.page.click("#stall-close")
            a.page.wait_for_selector("#app[data-screen=badges]")
            assert _stall_tab(a)["dot"], "(a) 아직 장을 한 번도 안 염"
            # 의상실·설정에서도 들어온 곳으로
            for origin in ("closet", "settings"):
                _go_tab(a, origin)
                _to_stall(a)
                a.page.click("#stall-close")
                a.page.wait_for_selector("#app[data-screen=%s]" % origin)
            # 하루를 열어 첫 의뢰 완료 → 다음 의뢰(r02)는 가게 안에서 봄 → 나와도 (c) 점 없음
            _go_tab(a, "home")
            _to_stall(a)
            a.page.click("#open-day")
            a.page.wait_for_selector(".replay, .settle", timeout=30_000)
            if a.page.is_visible("#skip"):
                a.page.click("#skip")
            a.page.wait_for_selector(".settle")
            st = a.save()["stall"]
            assert st["order"]["done"] == ["r01"] and st["seenOrder"] == "r02", (st["order"], st.get("seenOrder"))
            ups = [("sign", 150), ("newitems", 200), ("cart", 250), ("shelf", 300), ("regulars", 350)]   # data/stall.js UPGRADES
            want_buy = [u for u, p in ups if st["money"] >= p]
            assert st["seenBuy"] == want_buy, (st["money"], st["seenBuy"])
            a.page.click("#stall-close")
            a.page.wait_for_selector("#app[data-screen=home]")
            print("    %s after day 1: money %s, seenBuy %s, dot %s" % (dev, st["money"], st["seenBuy"], _stall_tab(a)["dot"]))
            assert _stall_tab(a)["dot"] is False, "가게 안에서 본 의뢰·성장은 점을 켜지 않음(사용자 결정 「새로 살 수 있게 됐을 때만」)"
            # (c) 가게 밖에서 의뢰가 끝나 다음 의뢰가 생김 → 점, (b) 돈이 성장 값 이상 → 점
            a.js("""() => { const c = window.__dueogi.ctx, st = structuredClone(c.save.stall);
              st.money = 10; st.order.done.push('r02'); st.order.idx = 2; c.commit({ ...c.save, stall: st }); c.show('home'); }""")
            assert _stall_tab(a)["dot"], "(c) r03이 새로 생김"
            _to_stall(a)
            a.page.click("#stall-close")
            a.page.wait_for_selector("#app[data-screen=home]")
            assert not _stall_tab(a)["dot"], "봤으면 점 없음"
            # (b) 아직 안 본 성장을 새로 살 수 있게 됨 → 점, 본 뒤 돈이 줄었다 같은 값으로 다시 → 점 없음, 다음 성장을 새로 살 수 있게 됨 → 점
            setm = """(m) => { const c = window.__dueogi.ctx; c.commit({ ...c.save, stall: { ...c.save.stall, money: m } }); c.show('home'); }"""
            unseen = lambda: [(u, p) for u, p in ups if u not in a.save()["stall"]["seenBuy"]]
            first = unseen()[0]
            a.js(setm, first[1])
            assert _stall_tab(a)["dot"], "(b) %s %d냥을 새로 살 수 있음" % first
            _to_stall(a)
            a.page.click("#stall-close")
            a.page.wait_for_selector("#app[data-screen=home]")
            assert not _stall_tab(a)["dot"], "본 성장은 점 없음"
            a.js(setm, 20)
            a.js(setm, first[1])
            assert not _stall_tab(a)["dot"], "돈이 줄었다 같은 성장 값으로 다시 올라도 점 없음"
            nxt = unseen()[0]
            a.js(setm, nxt[1])
            assert _stall_tab(a)["dot"], "(b) %s %d냥을 새로 살 수 있음" % nxt
            assert not a.errors, a.errors
    assert not fails, "\n".join(fails)


def _clear_state(a):
    return a.js("""() => { const b = document.querySelector('#sp-clear');
      return { disabled: b.disabled, aria: b.getAttribute('aria-disabled'), w: b.getBoundingClientRect().width, h: b.getBoundingClientRect().height }; }""")


def test_stall_slot_clear():
    """칸 편집기 「비우기」: 확인 창(처음 초점 그만두기) → 그만두기는 그대로 / 지우기 → 빈자리, 고정 낱말 남음, 저장 안 됨,
    5초 「되돌리기」로 정확히 되살림, 5초 지나면 사라짐, 다른 편집이면 사라짐, 카드가 없으면 흐림. 전체 조립 칸도"""
    sd = _v032_shot_dir()
    fails = []
    for dev in ["iPhone 17", "iPhone SE"]:
        tag = slug(dev)
        with App(dev, save=_stall_seed(True), url=real_url()) as a:
            a.start()
            _to_stall(a)
            saved0 = a.save()["stall"]["slots"]
            _to_editor(a, "restock")
            assert _placed(a, "where") == ["stock", "<", "1"]
            c = _clear_state(a)
            assert not c["disabled"] and c["aria"] is None and c["w"] >= 44 and c["h"] >= 44, c
            lab = a.page.get_attribute("#sp-clear", "aria-label")
            assert lab is None or "비우기" in lab, "보이는 글 「비우기」가 이름에 들어가야(fix 1-4): %r" % lab
            # 시험 실행 → 「저장」 상태에서 비우면 시험 결과도 지워짐
            a.page.click("#sp-test")
            a.page.wait_for_selector(".sp-result .rtable", timeout=30_000)
            assert _save_label(a) == "저장"
            # 그만두기
            a.page.click("#sp-clear")
            a.page.wait_for_selector(".modal")
            title = a.page.inner_text(".modal h2")
            focus = a.js("() => document.activeElement && document.activeElement.innerText.trim()")
            print("    %s confirm: %r, focus %r" % (dev, title, focus))
            assert title == "카드 3장을 모두 지울까요?", title
            assert focus == "그만두기", focus
            _keep(a, "clear-confirm-%s.png" % tag, sd)
            _measure_ok(a, "clear-confirm", fails)
            a.page.click(".modal .btn.ghost")
            a.page.wait_for_selector(".modal", state="detached")
            assert _placed(a, "where") == ["stock", "<", "1"]
            assert a.page.query_selector(".sp-result .rtable"), "그만두면 시험 결과도 그대로"
            # 지우기
            a.page.click("#sp-clear")
            a.page.wait_for_selector(".modal")
            a.page.click(".modal .btn.coral")
            a.page.wait_for_selector(".modal", state="detached")
            assert _placed(a, "where") == []
            fixed = a.page.inner_text(".sp-line .sp-fixed")
            assert "SELECT name FROM items WHERE" in fixed, fixed
            assert a.page.inner_text(".sp-preview").strip().endswith("WHERE [ ]"), a.page.inner_text(".sp-preview")
            assert not a.page.query_selector(".sp-result .rtable"), "비우면 시험 결과 지움"
            assert a.page.is_disabled("#sp-save") and "빈자리를 채워 주세요" in a.page.inner_text(".sp-dock")
            c = _clear_state(a)
            assert c["disabled"] and c["aria"] == "true", c
            assert a.save()["stall"]["slots"] == saved0, "저장 전에는 가게에 반영되지 않음"
            toast = a.page.inner_text("#toasts")
            assert "카드를 모두 지웠어요" in toast and "되돌리기" in toast, toast
            _keep(a, "clear-undo-toast-%s.png" % tag, sd)
            m = _measure_ok(a, "clear-undo-toast", fails)
            tb = a.js("() => { const r = document.querySelector('.toast-act').getBoundingClientRect(); return [r.width, r.height, r.left, r.right]; }")
            assert tb[0] >= 44 and tb[1] >= 44, tb
            # 되돌리기 → 정확히 같은 카드, 숫자 값까지
            a.page.click(".toast-act")
            assert _placed(a, "where") == ["stock", "<", "1"], _placed(a, "where")
            assert not a.page.query_selector(".toast-act")
            assert not _clear_state(a)["disabled"]
            assert _save_label(a) == "저장", "되돌리면 비우기 전 시험 결과도 그대로(fix 1-5)"
            assert a.page.query_selector(".sp-result .rtable"), "되돌리면 시험 결과 표도 그대로"
            # 숫자를 바꾼 뒤 비우기 → 다른 편집을 하면 되돌리기 사라짐
            a.page.click(".sp-part[data-part='where'] .sp-bump[data-d='1']")
            a.page.click("#sp-clear")
            a.page.wait_for_selector(".modal")
            a.page.click(".modal .btn.coral")
            a.page.wait_for_selector(".modal", state="detached")
            assert a.page.query_selector(".toast-act")
            a.page.click(".sp-picker button.bcard[data-text='price']")
            assert not a.page.query_selector(".toast-act"), "다른 편집 뒤에는 되돌리기 없음"
            assert _placed(a, "where") == ["price"]
            # 알림에 초점이 있는 동안은 5초가 지나도 안 사라짐(fix 1-4), 초점이 떠나면 남은 시간 뒤 사라짐
            a.page.click("#sp-clear")
            a.page.wait_for_selector(".modal")
            a.page.click(".modal .btn.coral")
            a.page.wait_for_selector(".toast-act")
            a.js("() => document.querySelector('.toast-act').focus()")
            a.page.wait_for_timeout(5800)
            assert a.page.query_selector(".toast-act"), "초점이 있는 동안 알림이 사라짐"
            a.js("() => document.querySelector('#sp-test').focus()")
            a.page.wait_for_timeout(5300)
            assert not a.page.query_selector(".toast-act"), "초점이 떠난 뒤 사라지지 않음"
            a.page.click(".sp-picker button.bcard[data-text='price']")
            # 다시 비우고 5초 넘게 기다리면 알림이 사라지고 빈 채로
            a.page.click("#sp-clear")
            a.page.wait_for_selector(".modal")
            a.page.click(".modal .btn.coral")
            a.page.wait_for_selector(".toast-act")
            a.page.wait_for_timeout(5300)
            assert not a.page.query_selector(".toast-act"), "5초 뒤 사라짐"
            assert _placed(a, "where") == []
            # 나가면 묻고 버림 → 저장된 칸 그대로
            a.page.click("#sp-close")
            a.page.wait_for_selector(".modal")
            a.page.click(".modal .btn.coral")
            a.page.wait_for_selector(".screen.stall")
            assert a.save()["stall"]["slots"] == saved0
            assert not a.errors, a.errors
    # 전체 조립 칸(7장 통과): full 한 자리만 비움, 저장하면 빈 칸은 막힘
    with App("iPhone 17", save=_seed_through(7, {"v": 1, "seed": 7, "opened": True}), url=real_url()) as a:
        a.start()
        _to_stall(a)
        _to_editor(a, "report")
        assert _clear_state(a)["disabled"], "빈 칸이면 흐림"
        for t in ("SELECT", "COUNT(*)", "FROM", "items"):
            a.page.click(".sp-picker button.bcard[data-text='%s']" % t)
        a.page.click("#sp-clear")
        a.page.wait_for_selector(".modal")
        assert a.page.inner_text(".modal h2") == "카드 4장을 모두 지울까요?"
        a.page.click(".modal .btn.coral")
        a.page.wait_for_selector(".modal", state="detached")
        assert _placed(a, "full") == []
        a.page.click(".toast-act")
        assert " ".join(_placed(a, "full")) == "SELECT COUNT(*) FROM items"
        assert not a.errors, a.errors
    assert not fails, "\n".join(fails)


def test_dev_install_hint_and_flight():
    """fix round 1: ① 개발자 모드에서 첫 레슨을 끝내도 학습자의 한 번뿐인 「홈 화면에 추가」 안내를 쓰지 않음(대조: 끈 채면 뜸)
    ② 가게 하루 계산 중에 개발자 모드를 바꾸면 그 결과를 버림(학습 기록 가게가 그대로) ③ 개발자 모드 가져오기 확인 창 문구"""
    with App("iPhone 17") as a:
        a.js("() => localStorage.setItem('dueogi-sql.dev', '1')")
        a.page.reload()
        a.page.wait_for_selector(".screen.splash #go", timeout=20_000)
        a.start()
        a.page.click("#continue")
        a.play("1-1")
        a.page.wait_for_timeout(800)
        shown = a.page.is_visible("#ins-ok")
        if not shown:
            a.page.click("#home")
            a.page.wait_for_selector(".screen.home")
            a.page.wait_for_timeout(400)
            shown = a.page.is_visible("#ins-ok")
        hint = a.js("() => localStorage.getItem('dueogi-sql-install-hint')")
        print("    dev first lesson: install sheet %s, hint key %r" % (shown, hint))
        assert not shown and hint is None, (shown, hint)
        assert not a.errors, a.errors
    with App("iPhone 17") as a:   # 대조: 학습 기록이면 안내가 뜨고 칸이 남음
        a.start()
        a.page.click("#continue")
        a.play("1-1")
        a.page.wait_for_selector("#ins-ok", timeout=5000)
        assert a.js("() => localStorage.getItem('dueogi-sql-install-hint')") == "1"
        a.dismiss()
    # ② 학습 기록: 3장까지 통과, 가게 1일째(열어 봄). 개발자 모드 가게도 1일째에서 하루 계산 중에 끔
    seed = _seed_through(3, {"v": 1, "seed": 5, "opened": True})
    with App("iPhone 17", save=seed, url=real_url()) as a:
        a.js("() => localStorage.setItem('dueogi-sql.dev', '1')")
        a.page.reload()
        a.page.wait_for_selector(".screen.splash #go", timeout=20_000)
        a.start()
        _to_stall(a)
        learner0 = _raw(a, SAVE_KEY)
        a.js("""() => { const s = window.__dueogi.ctx.sql; const orig = s.runLedger.bind(s);
            s.runLedger = (l, q) => new Promise((ok) => setTimeout(() => ok(orig(l, q)), 1500)); }""")
        a.page.click("#open-day")
        a.page.wait_for_timeout(200)
        a.js("() => { window.__dueogi.ctx.setDev(false); window.__dueogi.ctx.show('home'); }")
        a.page.wait_for_timeout(4000)
        s = a.save()
        print("    flight: learner stall day %s, xp %s" % (s["stall"]["day"], s["xp"]))
        assert s["stall"]["day"] == 1 and s["xp"] == seed["xp"], (s["stall"]["day"], s["xp"])
        assert _raw(a, SAVE_KEY) == learner0, "개발자 모드의 하루가 학습 기록에 들어감"
        assert json.loads(_raw(a, SAVE_KEY + ".dev"))["stall"]["day"] == 1, "버린 하루는 개발자 저장에도 안 들어감"
        # ③ 개발자 모드 가져오기 확인 창
        a.js("() => window.__dueogi.ctx.setDev(true)")
        _go_tab(a, "settings")
        a.page.set_input_files("#import", files=[{"name": "dueogi-sql-save.json", "mimeType": "application/json",
                                                  "buffer": json.dumps({"saveVer": 1, "xp": 9, "yeopjeon": 1, "completed_lessons": []}).encode()}])
        a.page.wait_for_selector(".modal-back")
        body = a.page.inner_text(".modal-back")
        assert "개발자 모드 기록만 바뀌어요" in body, body
        a.page.click(".modal .btn.ghost")
        assert not a.errors, a.errors


# ---------------------------------------------------------------- v0.3.3 다시 들어오기 점검

REENTER_N = 10


def _v033_shot_dir():
    d = os.path.join(ROOT, ".superpowers", "sdd", "v0.3.3", "shots")
    os.makedirs(d, exist_ok=True)
    return d


def _modal_pick(a, i):
    """떠 있는 확인 창의 i번째 단추를 누르고 창이 닫힐 때까지"""
    a.page.click('.modal-back .modal button[data-i="%d"]' % i)
    a.page.wait_for_selector(".modal-back", state="detached")


def _toasts(a, needle):
    return a.js("(t) => [...document.querySelectorAll('#toasts .toast')].filter((x) => x.innerText.includes(t)).length", needle)


def _reentry_seed():
    s = _stall_seed(True)
    s["yeopjeon"] = 500
    s["tutorial"] = "done"
    return s


def test_reentry_screens():
    """v0.3.3: 탭 화면(학습·배지·의상실·설정)·설치 안내·레슨·매일 도전을 10번씩 드나든 뒤 한 번 누르면 한 번만 일어나고 저장도 한 번"""
    with App("iPhone 17", save=_reentry_seed(), url=real_url()) as a:
        a.start()
        # 탭 화면 10바퀴
        for _ in range(REENTER_N):
            for t in ("badges", "closet", "settings", "home"):
                _go_tab(a, t)
        # 의상실: 기록 보호권 한 번 사기 → 엽전 -200 한 번, 보호권 1
        _go_tab(a, "closet")
        y0 = a.save()["yeopjeon"]
        a.page.click("#freeze")
        a.page.wait_for_timeout(300)
        s = a.save()
        assert s["freezes"] == 1 and s["yeopjeon"] == y0 - 200, (s["freezes"], y0, s["yeopjeon"])
        assert _toasts(a, "기록 보호권을 샀어요") == 1
        # 설정: 소리 스위치 한 번 → 한 번만 바뀜
        _go_tab(a, "settings")
        assert a.save()["settings"]["sound"] is True
        a.page.click("#snd")
        a.page.wait_for_timeout(200)
        assert a.save()["settings"]["sound"] is False
        assert a.page.get_attribute("#snd", "aria-checked") == "false"
        # 설치 안내 10번 열고 닫기 → 한 번 더 열면 창 하나
        for _ in range(REENTER_N):
            a.page.click("#install")
            a.page.wait_for_selector(".modal.install")
            a.page.click("#ins-ok")
            a.page.wait_for_selector(".modal.install", state="detached")
        a.page.click("#install")
        a.page.wait_for_selector(".modal.install")
        assert a.js("() => document.querySelectorAll('.modal.install').length") == 1
        a.page.keyboard.press("Escape")
        a.page.wait_for_selector(".modal.install", state="detached")
        # 레슨: 들어갔다 「그만두기」 10번(확인 창 「계속 풀기」도 섞어) → 「다음 카드」 한 번 = 한 장만 넘어감
        _go_tab(a, "home")
        lid = a.js("() => window.__dueogi.ctx.currentLessonId()")
        cards = a.lesson(lid)["cards"]
        norm = lambda v: " ".join(str(v or "").split())
        for k in range(REENTER_N):
            a.page.click("#continue")
            a.page.wait_for_selector(".screen.lesson .card-view")
            a.page.click("#quit")
            a.page.wait_for_selector(".modal-back")
            if k % 3 == 0:   # 「계속 풀기」로 닫았다가 다시 「그만두기」
                _modal_pick(a, 0)
                a.page.click("#quit")
                a.page.wait_for_selector(".modal-back")
            _modal_pick(a, 1)
            a.page.wait_for_selector(".screen.home")
        a.page.click("#continue")
        a.page.wait_for_selector(".screen.lesson .card-view")
        assert norm(a.page.inner_text(".card-view .bubble")) == norm(cards[0]["say"])
        a.page.click("#act")
        a.page.wait_for_timeout(300)
        assert norm(a.page.inner_text(".card-view .bubble")) == norm(cards[1]["say"]), "one tap must move exactly one card"
        a.page.click("#quit")
        _modal_pick(a, 1)
        a.page.wait_for_selector(".screen.home")
        # 매일 도전: 10번 드나든 뒤 한 문제 → 저장의 푼 문제 하나
        for _ in range(REENTER_N):
            a.page.click("#daily")
            a.page.wait_for_selector("article.item", timeout=ENGINE_READY_MS)
            a.page.click("#quit")
            _modal_pick(a, 1)
            a.page.wait_for_selector(".screen.home")
        assert a.save()["daily"]["done"] == [], a.save()["daily"]
        a.page.click("#daily")
        _daily_answer_one(a, {})
        a.page.wait_for_timeout(300)
        d = a.save()["daily"]
        assert d["done"] == [0], d
        assert not a.errors, a.errors


EDITOR_RUNS_JS = r"""() => { const sql = window.__dueogi.ctx.sql; if (sql.__counted) return;
  const orig = sql.runLedger.bind(sql); sql.__counted = true; window.__ledgerRuns = 0;
  sql.runLedger = (...x) => { window.__ledgerRuns++; return orig(...x); }; }"""


def _editor_once(a, before_slot):
    """칸 편집기에서 「시험 실행」 한 번 → 장부 실행 한 번, 「저장」 한 번 → 알림 하나·저장 한 번"""
    a.js(EDITOR_RUNS_JS)
    a.js("() => { window.__ledgerRuns = 0; }")
    a.page.click("#sp-test")
    a.page.wait_for_selector(".sp-result .rtable, .sp-result .err-panel", timeout=ENGINE_READY_MS)
    a.page.wait_for_timeout(400)
    runs = a.js("() => window.__ledgerRuns")
    assert runs == 1, "one 시험 실행 tap ran the ledger %d times" % runs
    n0 = len(_placed(a, "where"))
    a.page.click(".sp-picker [data-c]:not([disabled])")
    a.page.wait_for_timeout(200)
    assert len(_placed(a, "where")) == n0 + 1, "one card tap must place one card"
    a.page.click("#sp-save")
    a.page.wait_for_selector(".screen.stall")
    a.page.wait_for_timeout(300)
    saved = a.save()["stall"]["slots"]["restock"]["parts"]["where"]
    assert len(saved) == len(before_slot["parts"]["where"]) + 1, (before_slot, saved)
    assert _toasts(a, "칸을 저장했어요") == 1, a.page.inner_text("#toasts")


def test_reentry_stall():
    """v0.3.3: 가게·칸 편집기 10번씩 드나든 뒤 한 번 누르면 한 번만(하루 한 번, 시험 실행 한 번, 저장 한 번).
    칸 편집기가 열린 채 다른 화면으로 바뀐 뒤(지금 UI에는 길이 없지만 막아 둠) 다시 와도 같음"""
    with App("iPhone 17", save=_reentry_seed(), url=real_url()) as a:
        a.start()
        for _ in range(REENTER_N):
            _to_stall(a)
            a.page.click("#stall-close")
            a.page.wait_for_selector(".screen.home")
        _to_stall(a)
        # 칸 편집기 10번 열고 닫기
        for _ in range(REENTER_N):
            _to_editor(a, "restock")
            a.page.click("#sp-close")
            a.page.wait_for_selector(".screen.stall")
        a.wait_engine()
        _to_editor(a, "restock")
        _editor_once(a, a.save()["stall"]["slots"]["restock"])
        # 하루 한 번
        xp0 = a.save()["xp"]
        a.page.click("#open-day")
        a.page.wait_for_selector(".replay, .settle", timeout=30_000)
        if a.page.is_visible("#skip"):
            a.page.click("#skip")
        a.page.wait_for_selector(".settle")
        a.page.wait_for_timeout(300)
        s = a.save()
        assert s["stall"]["day"] == 2, s["stall"]["day"]
        assert s["xp"] - xp0 in (0, 5), (xp0, s["xp"])   # 첫 의뢰는 칸 SQL에 따라(아래 두 번째 판에서 정확히 셈)
        assert not a.errors, a.errors
    # 칸 편집기가 열린 채 화면이 바뀜(예: 앞으로 생길 다른 길) → 가게로 다시 와서 편집기를 열면 옛 편집기는 눌림을 받지 않는다
    with App("iPhone 17", save=_reentry_seed(), url=real_url()) as a:
        a.start()
        _to_stall(a)
        a.wait_engine()
        for _ in range(3):
            _to_editor(a, "restock")
            a.js("() => window.__dueogi.ctx.show('home')")
            a.page.wait_for_selector(".screen.home")
            _to_stall(a)
        _to_editor(a, "restock")
        _editor_once(a, a.save()["stall"]["slots"]["restock"])
        assert not a.errors, a.errors


# ---------------------------------------------------------------- v0.3.3 보안 점검

XSS = '<img src=x onerror="window.__xss=(window.__xss||0)+1"><b class="xss-b">B</b>'
XSS_CHECK_JS = r"""() => ({ xss: window.__xss === undefined ? null : window.__xss,
  imgs: document.querySelectorAll('img[src="x"], img[src$="/x"]').length, b: document.querySelectorAll('b.xss-b').length,
  onerror: document.querySelectorAll('[onerror]').length })"""


def _xss_ok(a, where):
    r = a.js(XSS_CHECK_JS)
    assert r == {"xss": None, "imgs": 0, "b": 0, "onerror": 0}, "%s: %s" % (where, r)


def _xss_save():
    """문자열 칸마다 HTML이 든 저장(손으로 고친 저장·가져온 저장 흉내). 끝낸 레슨 id는 가져오기 검사를 통과하는 것만"""
    s = _seed_through(8)
    s.update({
        "yeopjeon": 500, "tutorial": "done",
        "current_lesson": XSS, "review_queue": [XSS, "select"], "weak_concepts": {XSS: 3},
        "outfit": XSS, "outfits": ["basic", XSS], "badges": [XSS],
        "last_active_at": XSS, "submission_logs": [{"lesson": XSS, "pass": XSS}],
        "quests": {"date": today(), "ids": [XSS], "progress": {XSS: 1}, "done": [XSS], "chest": False},
        "settings": {"sound": False, "dailyGoal": 20, "name": XSS},
        "streak": {"days": 2, "best": 3, "lastGoalDate": XSS, "todayDate": XSS, "todayXp": 0},
        "seen_updates": {XSS: XSS},
        "daily": {"date": XSS, "picks": [{"kind": XSS}], "done": [XSS], "streak": 1, "best": 1, "last_done_date": XSS},
        "stall": {"v": 1, "seed": 7, "day": 3, "money": 120, "opened": True, "upgrades": [XSS],
                  "items": [{"item_id": 1, "price": 12, "stock": 5}, {"item_id": XSS, "price": XSS, "stock": XSS}],
                  "slots": {"restock": {"on": True, "mode": "frame", "parts": {"where": [{"c": XSS}]}}},
                  "orders": [{"order_id": XSS, "customer_id": XSS, "day": 2, "items": [{"item_id": XSS, "qty": XSS}]}],
                  "order": {"idx": 0, "done": [XSS], "progress": {XSS: XSS}},
                  "log": [{"day": XSS, "profit": XSS}],
                  "last": {"summary": {"day": XSS, "customers": XSS, "sold": XSS, "missed": XSS, "revenue": XSS, "bought": XSS,
                                       "fees": XSS, "profit": XSS, "trend": XSS, "missBy": {"price": XSS, "shelf": XSS}},
                           "slots": {"restock": {"ids": [XSS, 1], "n": XSS}}, "rested": {"restock": XSS}},
                  "seenOrder": XSS, "seenBuy": [XSS]},
    })
    return s


def test_xss_save_fields():
    """v0.3.3 보안: 저장의 글자 칸(이름·지금 레슨·퀘스트·가게 장부 등)에 HTML을 넣어도 요소가 생기지 않고 스크립트가 돌지 않음.
    localStorage에 바로 넣은 판과 설정 「저장 가져오기」로 들인 판 둘 다"""
    with App("iPhone 17", save=_xss_save(), url=real_url()) as a:
        _xss_ok(a, "splash")
        a.start()
        _xss_ok(a, "home")
        for t in ("badges", "closet", "settings", "home"):
            _go_tab(a, t)
            _xss_ok(a, t)
        _to_stall(a)
        _xss_ok(a, "stall")
        assert "어제 장부" in a.page.inner_text(".stall-body")
        _to_editor(a, "restock")
        _xss_ok(a, "slot editor")
        a.page.click("#sp-close")
        a.page.wait_for_selector(".screen.stall")
        a.page.click("#stall-tables")
        a.page.wait_for_selector(".tables-sheet")
        a.page.wait_for_timeout(500)
        _xss_ok(a, "ledger tables")
        a.page.keyboard.press("Escape")
        assert not a.errors, a.errors
    # 가져오기: 같은 글자 칸을 든 파일 → 확인 창 → 바꾸기 → 홈·가게
    imp = _xss_save()
    with App("iPhone 17", save=_reentry_seed(), url=real_url()) as a:
        a.start()
        _go_tab(a, "settings")
        a.page.set_input_files("#import", files=[{"name": "dueogi-sql-save.json", "mimeType": "application/json",
                                                  "buffer": json.dumps(imp).encode()}])
        a.page.wait_for_selector(".modal-back")
        _xss_ok(a, "import confirm")
        _modal_pick(a, 1)
        a.page.wait_for_selector(".screen.home")
        a.page.wait_for_timeout(300)
        _xss_ok(a, "home after import")
        assert a.save()["settings"]["name"] == XSS, "name is kept as text (shown escaped)"
        _go_tab(a, "settings")
        assert a.page.input_value("#name") == XSS
        _to_stall(a)
        _xss_ok(a, "stall after import")
        assert not a.errors, a.errors


def test_xss_query_results():
    """v0.3.3 보안: SQL 결과 칸·열 이름·sql.js 오류 글이 HTML이어도 글자로만 보임(조립 문제 「실행」·「제출」, 칸 편집기 시험 실행, 장 열기)"""
    bad = {"columns": [XSS, "name"], "rows": [[XSS, XSS], [1, None]], "truncated": False}
    with App("iPhone 17") as a:
        a.start()
        a.page.click("#continue")
        _to_build(a, "1-1")
        a.wait_engine()
        a.tap_card(a.bank_texts()[0])
        # 학습자 질의가 HTML 글자를 돌려준 셈(예: SELECT '<img …>')
        # 다음 「실행」·「제출」의 첫 질의(학습자 SQL)만 r을 돌려줌. 정답 SQL(기대 결과)은 진짜 실행기로
        bad_next = "(r) => { const s = window.__dueogi.ctx.sql; if (!s.__orig) s.__orig = s.run.bind(s); window.__bad = r; " \
                   "s.run = async (q) => { const x = window.__bad; window.__bad = null; return x || s.__orig(q); }; }"
        a.js(bad_next, bad)
        a.build_press("run")
        assert "onerror" in a.page.inner_text("#console")
        _xss_ok(a, "build run result")
        a.js(bad_next, bad)
        a.build_press("submit")
        _xss_ok(a, "build submit compare")
        # sql.js 오류 글에 HTML(이름 자리 → 설명 문장 안에도 들어감)
        err = {"columns": [], "rows": [], "error": "no such column: " + XSS, "truncated": False}
        a.js(bad_next, err)
        a.build_press("run")
        assert "no such column" in a.page.inner_text("#console")
        _xss_ok(a, "build error")
        a.js(bad_next, err)
        a.build_press("submit")
        _xss_ok(a, "build submit error")
        assert not a.errors, a.errors
    with App("iPhone 17", save=_reentry_seed(), url=real_url()) as a:
        a.start()
        _to_stall(a)
        a.wait_engine()
        _to_editor(a, "restock")
        a.js("(r) => { window.__dueogi.ctx.sql.runLedger = async (l, q) => ({ results: q.map(() => r) }); }", bad)
        a.page.click("#sp-test")
        a.page.wait_for_selector(".sp-result .rtable")
        _xss_ok(a, "slot test table")
        a.js("(e) => { window.__dueogi.ctx.sql.runLedger = async (l, q) => ({ results: q.map(() => ({ columns: [], rows: [], error: e })) }); }",
             "near \"" + XSS + "\": syntax error")
        a.page.click("#sp-test")
        a.page.wait_for_selector(".sp-result .err-panel")
        _xss_ok(a, "slot test error")
        a.page.click("#sp-close")
        if a.page.query_selector(".modal-back"):
            _modal_pick(a, 1)
        a.page.wait_for_selector(".screen.stall")
        # 장 열기: 칸 질의가 HTML 글자를 돌려줌
        a.js("(r) => { window.__dueogi.ctx.sql.runLedger = async (l, q) => ({ results: q.map(() => r) }); }",
             {"columns": ["item_id", "name", "value"], "rows": [[1, XSS, XSS], [XSS, XSS, XSS]], "truncated": False})
        a.page.click("#open-day")
        a.page.wait_for_selector(".replay, .settle", timeout=30_000)
        _xss_ok(a, "stall replay")
        if a.page.is_visible("#skip"):
            a.page.click("#skip")
        a.page.wait_for_selector(".settle")
        _xss_ok(a, "stall settle")
        assert not a.errors, a.errors


CSP_LISTEN_JS = r"""(() => { window.__csp = [];
  document.addEventListener('securitypolicyviolation', (e) => {
    window.__csp.push({ dir: e.effectiveDirective || e.violatedDirective, uri: e.blockedURI, sample: e.sample || '', line: e.lineNumber });
  }); })();"""
BARS_JS = r"""() => [...document.querySelectorAll('.bar[role=progressbar]')].filter((b) => b.offsetParent).map((b) => {
  const s = b.firstElementChild, max = +b.getAttribute('aria-valuemax'), now = +b.getAttribute('aria-valuenow');
  const want = max > 0 ? Math.min(1, now / max) : 0;
  const got = s.getBoundingClientRect().width / b.clientWidth;
  return { cls: b.className, want: Math.round(want * 100), got: Math.round(got * 100) }; })"""
LAYOUT_JS = r"""() => { const n = document.querySelector('.path .node-wrap'), p = document.querySelector('.path');
  if (!n || !p) return null; const cs = getComputedStyle(n);
  return { pos: cs.position, left: n.style.left, top: n.style.top, pw: p.style.width, ph: p.style.height }; }"""


class _Watch:
    """CSP 위반(securitypolicyviolation)과 앱 밖 주소로 나간 요청을 모은다"""

    def __init__(self, a):
        self.a = a
        self.origin = a.page.url.split("/", 3)[:3]
        self.foreign = []
        self.requests = 0
        self.paths = []
        a.context.on("request", self._on)

    def _on(self, req):
        self.requests += 1
        u = req.url
        self.paths.append(u.split("?")[0].split("/", 3)[-1] if "//" in u else u[:20])
        if u.startswith(("data:", "blob:")):
            return
        if u.split("/", 3)[:3] != self.origin:
            self.foreign.append(u)

    def violations(self):
        return self.a.js("() => window.__csp || null")


def _csp_app(device="iPhone 17", **kw):
    """CSP 위반 듣기를 건 뒤 처음부터 다시 연 앱(요청도 문서·작업자·wasm부터 셈). 돌려줌 (app, watch)"""
    a = App(device, **kw)
    a.page.add_init_script(CSP_LISTEN_JS)
    w = _Watch(a)
    a.page.reload()
    a.page.wait_for_selector(".screen.splash #go", timeout=20_000)
    return a, w


def _bars_ok(a, where):
    bars = a.js(BARS_JS)
    bad = [b for b in bars if abs(b["want"] - b["got"]) > 2]
    assert not bad, "%s: bars %s" % (where, bad)
    return bars


def test_csp_and_no_foreign_requests():
    """v0.3.3 보안: 배포판(엄격한 CSP 메타)으로 새 저장 첫 레슨 1-1 끝까지 + 가게 하루 + 칸 시험 실행 → CSP 위반 0, 앱 밖 주소 요청 0.
    style 속성 대신 넣은 막대·학습 길 자리(data-lay-*)가 실제로 그려짐"""
    a, w = _csp_app(url=real_url())
    with a:
        csp = a.js("() => document.querySelector('meta[http-equiv=\"Content-Security-Policy\"]')?.content || null")
        assert csp and "script-src" in csp, "CSP meta missing in the deployed index.html: %r" % csp
        a.start()
        _bars_ok(a, "home")
        lay = a.js(LAYOUT_JS)
        assert lay and lay["pos"] == "absolute" and lay["left"].endswith("px") and lay["pw"].endswith("px"), lay
        a.page.click("#continue")
        a.play("1-1")
        a.dismiss()
        a.page.click("#home")
        a.page.wait_for_selector(".screen.home")
        a.dismiss()
        _bars_ok(a, "home after 1-1")
        assert "1-1" in a.save()["completed_lessons"]
        v = w.violations()
        print("    first lesson: %d requests (%s), foreign %s, violations %s" % (w.requests, ", ".join(sorted(set(w.paths))), w.foreign, v))
        assert any(p.endswith("worker.js") for p in w.paths) and any(p.endswith("sql-wasm.wasm") for p in w.paths), w.paths
        assert v == [], v
        assert w.foreign == [], w.foreign
        assert not a.errors, a.errors
        # 정책이 실제로 막는가: 누군가 HTML을 그대로 넣었다고 치면 on… 속성·style 속성은 돌지 않고 위반으로 잡힘
        a.js("""() => { const d = document.createElement('div');
          d.innerHTML = '<img src="data:," onerror="window.__xss=1"><span id="csp-st" style="color: rgb(1, 2, 3)">x</span>';
          document.body.appendChild(d); }""")
        a.page.wait_for_timeout(300)
        got = a.js("() => ({ xss: window.__xss || null, color: getComputedStyle(document.getElementById('csp-st')).color, v: window.__csp.map((x) => x.dir) })")
        print("    injected handler/style: %s" % got)
        assert got["xss"] is None and got["color"] != "rgb(1, 2, 3)", got
        assert "script-src-attr" in got["v"] and "style-src-attr" in got["v"], got
        a.errors = [e for e in a.errors if "Content Security Policy" not in e]
    a, w = _csp_app(save=_reentry_seed(), url=real_url())
    with a:
        a.start()
        _to_stall(a)
        a.wait_engine()
        _to_editor(a, "restock")
        a.page.click("#sp-test")
        a.page.wait_for_selector(".sp-result .rtable, .sp-result .err-panel", timeout=ENGINE_READY_MS)
        a.page.click("#sp-close")
        a.page.wait_for_selector(".screen.stall")
        a.page.click("#open-day")
        a.page.wait_for_selector(".replay .replay-log li", timeout=30_000)
        a.page.wait_for_timeout(1600)
        a.page.click("#skip")
        a.page.wait_for_selector(".settle")
        a.page.click("#stall-tables")
        a.page.wait_for_function("() => document.querySelectorAll('.tables-sheet .sql-result[data-filled]').length === 4", timeout=30_000)
        a.page.keyboard.press("Escape")
        a.page.click("#stall-close")
        a.page.wait_for_selector(".screen.home")
        _go_tab(a, "settings")
        a.page.click("#install")
        a.page.wait_for_selector(".modal.install")
        a.page.keyboard.press("Escape")
        v = w.violations()
        print("    stall day + slot test: %d requests, foreign %s, violations %s" % (w.requests, w.foreign, v))
        assert v == [], v
        assert w.foreign == [], w.foreign
        assert not a.errors, a.errors


# ---------------------------------------------------------------- v0.3.3 첫 사용 튜토리얼

TUT_CARD1 = "안녕! 나는 두억이, 도깨비 장터의 장부지기야."


def _tut_open(a):
    """「시작하기」 → 튜토리얼 첫 카드"""
    a.page.click("#go")
    a.page.wait_for_selector("#app[data-screen=tutorial] .screen.tutorial", timeout=10_000)


def _tut_to_last(a, shots=None, fails=None):
    """카드 1~3을 넘겨 카드 4(직접 해 보기)까지. shots: 이름 앞붙이(캡처·측정)"""
    for k in range(3):
        a.page.wait_for_selector(".tut-dots span:nth-child(%d).on" % (k + 1))
        if shots:
            _measure_ok(a, "tutorial-%d" % (k + 1), fails)
            _keep(a, "%s-%d.png" % (shots, k + 1), _v033_shot_dir())
        a.page.click("#tut-next")
    a.page.wait_for_selector(".tut-card.last #tut-bank")


def _tut_bank(a):
    return a.js("() => [...document.querySelectorAll('#tut-bank button.bcard')].map((b) => b.dataset.text)")


def _tut_line(a):
    return a.js("() => [...document.querySelectorAll('#tut-line button.bcard .bc-text')].map((b) => b.textContent)")


def _tut_tap(a, text):
    h = a.page.evaluate_handle("(t) => [...document.querySelectorAll('#tut-bank button.bcard')].find((b) => b.dataset.text === t) || null", text)
    assert h.as_element(), "card %r not in %s" % (text, _tut_bank(a))
    h.as_element().click()


def _tut_run(a):
    a.wait_engine()
    a.page.wait_for_selector("#tut-run:not([disabled])")
    a.page.click("#tut-run")
    a.page.wait_for_function("() => { const b = document.getElementById('tut-run'); return !b || b.hidden || !b.disabled; }")
    a.page.wait_for_timeout(150)


def _progress_of(save):
    keep = dict(save)
    for k in ("tutorial", "last_active_at", "submission_logs"):
        keep.pop(k, None)
    return keep


def test_tutorial_flow():
    """새 저장 → 시작하기 → 카드 4장(인사·작은 표·카드 예·직접 해 보기) → 틀린 차례 두 번(안내) → 「정답 보기」 →
    「실행」 → 진짜 결과 표 8행 「잘했어요!」 → 「홈으로」 → tutorial "done", XP·엽전·진도·퀘스트는 그대로. 다시 열면 바로 홈"""
    with App("iPhone 17") as a:
        before = _progress_of(a.js("() => window.__dueogi.ctx.save"))
        _tut_open(a)
        assert a.save() is None or a.save().get("tutorial") is None
        assert TUT_CARD1 in a.page.inner_text(".tut-card .bubble")
        assert a.page.is_visible("#tut-skip")
        a.page.click("#tut-next")
        assert "장부는 표예요" in a.page.inner_text(".tut-card .bubble")
        assert a.js("() => document.querySelectorAll('.tut-table tbody tr').length") == 3
        assert "도깨비 국밥집" in a.page.inner_text(".tut-table")
        a.page.click("#tut-next")
        assert "타자는 필요 없어요" in a.page.inner_text(".tut-card .bubble")
        assert a.js("() => [...document.querySelectorAll('.tut-demo .bc-text')].map((e) => e.textContent)") == ["SELECT", "*", "FROM", "shops"]
        a.page.click("#tut-next")
        a.page.wait_for_selector("#tut-bank button.bcard")
        bank = _tut_bank(a)
        assert sorted(bank) == sorted(["SELECT", "*", "FROM", "shops"]) and bank != ["SELECT", "*", "FROM", "shops"], bank
        assert a.page.is_hidden("#tut-answer")
        # 1) 두 장만 → 「카드 4장을 모두 놓아 봐요」
        _tut_tap(a, bank[0])
        _tut_tap(a, bank[1])
        assert _tut_line(a) == bank[:2]
        _tut_run(a)
        assert "카드 4장을 모두 놓아 봐요" in a.page.inner_text("#tut-out")
        assert a.page.is_hidden("#tut-answer")
        # 2) 섞인 차례 그대로 4장 → 「SELECT로 시작해요」 안내만, 이제 「정답 보기」
        _tut_tap(a, bank[2])
        _tut_tap(a, bank[3])
        assert _tut_line(a) == bank
        _tut_run(a)
        out = a.page.inner_text("#tut-out")
        print("    wrong order %s → %r" % (bank, " ".join(out.split())[:160]))
        # 첫 오류가 「조회만 할 수 있어요」 같은 엉뚱한 설명이 되지 않게: 차례가 틀린 것뿐이면 친절한 안내만(v0.3.3 검토)
        assert "SELECT로 시작해요" in out and not a.page.query_selector("#tut-out .err-orig") and "조회만" not in out, out
        assert a.page.is_visible("#tut-answer")
        # 놓은 카드를 누르면 빠짐
        a.page.click("#tut-line button.bcard")
        assert len(_tut_line(a)) == 3
        a.page.click("#tut-answer")
        assert _tut_line(a) == ["SELECT", "*", "FROM", "shops"]
        _tut_run(a)
        a.page.wait_for_selector("#tut-out .rtable")
        rows = a.js("() => document.querySelectorAll('#tut-out .rtable tbody tr').length")
        text = a.page.inner_text("#tut-out")
        print("    pass: %d rows, %r" % (rows, text.split("\n")[0]))
        assert rows == 8 and "잘했어요!" in text, (rows, text[:200])
        assert a.page.is_visible("#tut-lesson") and a.page.is_visible("#tut-home")
        assert a.page.is_hidden("#tut-run") and a.page.is_hidden("#tut-answer")
        a.page.click("#tut-home")
        a.page.wait_for_selector(".screen.home")
        s = a.save()
        assert s["tutorial"] == "done", s["tutorial"]
        assert s["xp"] == 0 and s["yeopjeon"] == 0 and s["completed_lessons"] == [] and s["stats"]["lessons"] == 0, s
        after = _progress_of(s)
        assert after["quests"] == before["quests"] and after["badges"] == before["badges"] and after["streak"] == before["streak"], (before, after)
        a.page.reload()
        a.page.wait_for_selector(".screen.splash #go")
        a.page.click("#go")
        a.page.wait_for_selector("#app[data-screen=home] .screen.home")
        assert not a.errors, a.errors


def test_tutorial_to_lesson_and_skip():
    """성공 뒤 「첫 레슨 시작」 → 1-1. 「건너뛰기」는 카드 1에서도 카드 4에서도 → "skipped"·홈"""
    with App("iPhone 17") as a:
        _tut_open(a)
        _tut_to_last(a)
        for t in ["SELECT", "*", "FROM", "shops"]:
            _tut_tap(a, t)
        _tut_run(a)
        a.page.wait_for_selector("#tut-out .rtable")
        a.page.click("#tut-lesson")
        a.page.wait_for_selector(".screen.lesson")
        assert a.page.inner_text(".lesson-tag").strip() == "1-1"
        assert a.save()["tutorial"] == "done"
        assert not a.errors, a.errors
    with App("iPhone 17") as a:
        _tut_open(a)
        a.page.click("#tut-skip")
        a.page.wait_for_selector(".screen.home")
        assert a.save()["tutorial"] == "skipped"
    with App("iPhone 17") as a:
        _tut_open(a)
        _tut_to_last(a)
        _tut_tap(a, _tut_bank(a)[0])
        a.page.click("#tut-skip")
        a.page.wait_for_selector(".screen.home")
        s = a.save()
        assert s["tutorial"] == "skipped" and s["xp"] == 0, s
        assert not a.errors, a.errors


def test_tutorial_old_save_and_dev_go_home():
    """기록 있는 옛 저장(tutorial 칸 없음) → 바로 홈, 정리 뒤 "done". 개발자 모드 저장 → 바로 홈"""
    with App("iPhone 17", save={"saveVer": 1, "xp": 30, "yeopjeon": 5, "completed_lessons": ["1-1"]}) as a:
        a.page.click("#go")
        a.page.wait_for_selector("#app[data-screen=home] .screen.home")
        assert not a.page.query_selector(".screen.tutorial")
        assert a.save()["tutorial"] == "done", a.save().get("tutorial")
    with App("iPhone 17") as a:
        a.js("() => window.__dueogi.ctx.setDev(true)")
        a.page.click("#go")
        a.page.wait_for_selector("#app[data-screen=home] .screen.home")
        assert not a.page.query_selector(".screen.tutorial")
        assert not a.errors, a.errors


def test_tutorial_replay_from_settings():
    """설정 「사용법 다시 보기」 → 같은 카드(「닫기」) → 성공 뒤 「홈으로」만 → 홈, tutorial·XP·엽전 그대로"""
    with App("iPhone 17", save={"saveVer": 1, "xp": 40, "yeopjeon": 12, "completed_lessons": ["1-1", "1-2"], "tutorial": "skipped"}) as a:
        a.start()
        _go_tab(a, "settings")
        before = a.save()
        assert "사용법 다시 보기" in a.page.inner_text(".tut-again")
        a.page.click("#tut-replay")
        a.page.wait_for_selector("#app[data-screen=tutorial] .screen.tutorial")
        assert a.page.inner_text("#tut-skip").strip() == "닫기"
        _tut_to_last(a)
        for t in ["SELECT", "*", "FROM", "shops"]:
            _tut_tap(a, t)
        _tut_run(a)
        a.page.wait_for_selector("#tut-out .rtable")
        assert not a.page.query_selector("#tut-lesson"), "replay has no 첫 레슨 button"
        a.page.click("#tut-home")
        a.page.wait_for_selector(".screen.home")
        after = a.save()
        assert after["tutorial"] == "skipped" and after["xp"] == 40 and after["yeopjeon"] == 12, after
        assert _progress_of(after) == _progress_of(before), "replay must not touch the save"
        # 「닫기」로 나가도 그대로
        _go_tab(a, "settings")
        a.page.click("#tut-replay")
        a.page.wait_for_selector(".screen.tutorial")
        a.page.click("#tut-skip")
        a.page.wait_for_selector(".screen.home")
        assert a.save()["tutorial"] == "skipped"
        assert not a.errors, a.errors


def test_tutorial_screens():
    """아이폰 17·SE: 카드 4장(+ 결과 표)·설정 「사용법 다시 보기」 줄 — 가로 넘침 0, 화면 밖 단추 0, 터치 44px 이상. 캡처는 v0.3.3/shots.
    움직임 줄이기: 카드 넘김 애니메이션 없음"""
    fails = []
    for dev in ["iPhone 17", "iPhone SE"]:
        tag = slug(dev)
        with App(dev) as a:
            _tut_open(a)
            _tut_to_last(a, shots="tutorial-%s" % tag, fails=fails)
            _measure_ok(a, "tutorial-4", fails)
            _keep(a, "tutorial-%s-4.png" % tag, _v033_shot_dir(), full=True)
            bank = _tut_bank(a)
            for t in bank:
                _tut_tap(a, t)
            _tut_run(a)
            _measure_ok(a, "tutorial-4-wrong", fails)
            _keep(a, "tutorial-%s-4-wrong.png" % tag, _v033_shot_dir(), full=True)
            _tut_run(a)   # 두 번째 틀린 실행 → 「정답 보기」
            a.page.click("#tut-answer")
            _tut_run(a)
            a.page.wait_for_selector("#tut-out .rtable")
            _measure_ok(a, "tutorial-4-pass", fails)
            _keep(a, "tutorial-%s-4-pass.png" % tag, _v033_shot_dir(), full=True)
            a.page.click("#tut-home")
            a.page.wait_for_selector(".screen.home")
            _go_tab(a, "settings")
            a.page.eval_on_selector(".tut-again", "e => e.scrollIntoView({ block: 'center' })")
            _measure_ok(a, "settings-tutorial-row", fails)
            _keep(a, "settings-%s-tutorial-row.png" % tag, _v033_shot_dir())
            assert not a.errors, a.errors
    with App("iPhone 17", reduced=True) as a:
        _tut_open(a)
        anim = a.js("() => getComputedStyle(document.querySelector('.tut-card')).animationName")
        print("    reduced motion: .tut-card animation %r" % anim)
        assert anim == "none", anim
    assert not fails, "\n".join(fails)


def test_reentry_tutorial():
    """v0.3.3: 「사용법 다시 보기」를 10번 열고 닫은 뒤(카드 4까지 갔다가 나가기 섞어) 카드 한 번 = 한 장, 「실행」 한 번 = 한 번"""
    with App("iPhone 17", save=_reentry_seed(), url=real_url()) as a:
        a.start()
        _go_tab(a, "settings")
        for k in range(REENTER_N):
            a.page.click("#tut-replay")
            a.page.wait_for_selector(".screen.tutorial")
            if k % 2:
                _tut_to_last(a)
                _tut_tap(a, _tut_bank(a)[0])
            a.page.click("#tut-skip")
            a.page.wait_for_selector(".screen.home")
            _go_tab(a, "settings")
        a.page.click("#tut-replay")
        _tut_to_last(a)
        a.js(r"""() => { const s = window.__dueogi.ctx.sql; const o = s.run.bind(s); window.__runs = 0;
          s.run = (...x) => { window.__runs++; return o(...x); }; }""")
        _tut_tap(a, "SELECT")
        assert _tut_line(a) == ["SELECT"], _tut_line(a)
        for t in ["*", "FROM", "shops"]:
            _tut_tap(a, t)
        _tut_run(a)
        a.page.wait_for_selector("#tut-out .rtable")
        assert a.js("() => window.__runs") == 1
        assert a.js("() => document.querySelectorAll('#tut-out .rtable').length") == 1
        assert a.save()["tutorial"] == "done" and a.save()["xp"] == 300
        assert not a.errors, a.errors


# ---------------------------------------------------------------- v0.3.4 화면 설정 「밤의 장터」

THEME_KEY = "dueogi-sql.theme"
THEME_STATE_JS = """() => ({ theme: document.documentElement.dataset.theme || null, scheme: document.documentElement.style.colorScheme || null,
  meta: document.querySelector('meta[name="theme-color"]').getAttribute('content'),
  bg: getComputedStyle(document.body).backgroundColor })"""
THEME_PICKS_JS = """() => [...document.querySelectorAll('[data-theme-pick]')].map((b) => [b.dataset.themePick, b.getAttribute('aria-checked'), b.tabIndex])"""


def _rel_lum(css):
    v = [int(x) / 255 for x in re.findall(r"\d+", css)[:3]]
    f = [(c / 12.92) if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in v]
    return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]


def _theme_init(v):
    return "try { if (!sessionStorage.getItem('theme-seeded')) { localStorage.setItem(%s, %s); sessionStorage.setItem('theme-seeded', '1'); } } catch (e) {}" % (
        json.dumps(THEME_KEY), json.dumps(v))


def test_theme_no_flash():
    """v0.3.4: 「어둡게」로 저장된 기기에서 열면, 문서를 읽는 중 <body>가 생기는 순간(앱 스크립트가 돌기 전)과 첫 그림
    (첫 requestAnimationFrame)에 이미 <html data-theme=dark>이고 body 바탕이 어두움(상대 밝기 < 0.2), theme-color도 어두운 종이색.
    머리 스크립트가 스타일보다 먼저 돌기 때문(앱 스크립트의 applyTheme을 기다리지 않음)"""
    init = _theme_init("dark") + (
        "window.__first = null; window.__parse = null;"
        "const snap = () => { const b = document.body; return { theme: document.documentElement.dataset.theme || null,"
        " bg: b ? getComputedStyle(b).backgroundColor : null, app: !!window.__dueogi,"
        " meta: (document.querySelector('meta[name=\"theme-color\"]') || {}).content || null }; };"
        "new MutationObserver((ms, ob) => { if (document.body && !window.__parse) { window.__parse = snap(); ob.disconnect(); } })"
        ".observe(document, { childList: true, subtree: true });"
        "requestAnimationFrame(() => { window.__first = snap(); });")
    with App("iPhone 17", init_js=init) as a:
        parse, first = a.js("() => window.__parse"), a.js("() => window.__first")
        print("    at <body> parse: %s | first frame: %s" % (parse, first))
        for when, x in (("parse", parse), ("first frame", first)):
            assert x and x["theme"] == "dark", (when, x)
            assert x["bg"] and _rel_lum(x["bg"]) < 0.2, (when, x)
            assert x["meta"] == "#141C2B", (when, x)
        assert parse["app"] is False, "parse-time snapshot must be taken before the app script ran: %s" % parse
        st = a.js(THEME_STATE_JS)
        assert st["theme"] == "dark" and st["scheme"] == "dark" and st["meta"] == "#141C2B" and st["bg"] == "rgb(20, 28, 43)", st
        assert not a.errors, a.errors


def test_theme_follows_system():
    """v0.3.4: 설정이 없으면(시스템 따라가기) 휴대폰 어두운 모드를 켜고 끄는 대로 켜진 채 따라감. 「밝게」로 고정하면 어두운 모드여도 밝게"""
    with App("iPhone 17", color_scheme="dark", save={"saveVer": 1, "tutorial": "done", "completed_lessons": ["1-1"]}) as a:
        assert a.js(THEME_STATE_JS)["theme"] == "dark", "system dark at open"
        a.start()
        a.page.emulate_media(color_scheme="light")
        a.page.wait_for_function("() => document.documentElement.dataset.theme === 'light'", timeout=3000)
        st = a.js(THEME_STATE_JS)
        assert st == {"theme": "light", "scheme": "light", "meta": "#FBF6EA", "bg": "rgb(251, 246, 234)"}, st
        a.page.emulate_media(color_scheme="dark")
        a.page.wait_for_function("() => document.documentElement.dataset.theme === 'dark'", timeout=3000)
        assert a.js(THEME_STATE_JS)["meta"] == "#141C2B"
        assert a.js("(k) => localStorage.getItem(k)", THEME_KEY) is None, "following the system writes nothing"
        _go_tab(a, "settings")
        assert a.js(THEME_PICKS_JS)[0] == ["system", "true", 0]
        a.page.click('[data-theme-pick="light"]')
        assert a.js(THEME_STATE_JS)["theme"] == "light"
        a.page.emulate_media(color_scheme="light")
        a.page.emulate_media(color_scheme="dark")
        a.page.wait_for_timeout(300)
        assert a.js(THEME_STATE_JS)["theme"] == "light", "fixed light must not follow the system"
        a.page.reload()
        a.page.wait_for_selector(".screen.splash #go")
        assert a.js(THEME_STATE_JS)["theme"] == "light", "fixed light survives reload in a dark system"
        assert not a.errors, a.errors


def test_theme_setting_persists():
    """v0.3.4: 설정 「화면」 세 단추(라디오 묶음) — 누르면 바로 바뀌고 aria-checked·Tab 자리가 맞음, 화살표 키로 옮김, 알림 없음.
    새로 고침·개발자 모드 켜고 끄기·저장 가져오기 뒤에도 그대로. 학습 기록 저장(saveVer 그대로)에는 화면 설정이 없음"""
    seed = {"saveVer": 1, "xp": 40, "yeopjeon": 3, "tutorial": "done", "completed_lessons": ["1-1"]}
    with App("iPhone 17", save=seed) as a:
        a.start()
        _go_tab(a, "settings")
        grp = a.js("""() => { const g = document.getElementById('theme-seg'); const sec = g.closest('section');
          const secs = [...document.querySelectorAll('.screen.settings main > section')];
          return { role: g.getAttribute('role'), label: document.getElementById(g.getAttribute('aria-labelledby')).innerText,
                   desc: sec.innerText, idx: secs.indexOf(sec), next: secs[secs.indexOf(sec) + 1].className,
                   prev: secs[secs.indexOf(sec) - 1].innerText.includes('부를 이름'),
                   roles: [...g.querySelectorAll('button')].map((b) => b.getAttribute('role')) }; }""")
        print("    group: %s" % {k: grp[k] for k in ("role", "label", "next", "prev", "roles")})
        assert grp["role"] == "radiogroup" and grp["label"] == "화면" and grp["roles"] == ["radio"] * 3, grp
        assert "밤에는 어두운 화면이 눈이 편해요" in grp["desc"] and "시스템 따라가기" in grp["desc"], grp
        assert grp["prev"] and "tut-again" in grp["next"], "화면 묶음은 이름 줄 다음, 사용법 다시 보기 앞: %s" % grp
        assert a.js(THEME_PICKS_JS) == [["system", "true", 0], ["light", "false", -1], ["dark", "false", -1]]
        a.page.locator("#theme-seg").scroll_into_view_if_needed()
        a.page.click('[data-theme-pick="dark"]')
        assert a.js(THEME_STATE_JS)["theme"] == "dark", "applies at once"
        assert a.js(THEME_PICKS_JS) == [["system", "false", -1], ["light", "false", -1], ["dark", "true", 0]]
        assert not a.page.query_selector("#toasts .toast"), "no toast for a theme pick"
        assert a.js("(k) => localStorage.getItem(k)", THEME_KEY) == "dark"
        m = measure(a, "settings-theme")
        assert not m["problems"] and not m["small"], m
        # 화살표 키: 어둡게 → (오른쪽) 시스템 따라가기 → (왼쪽) 어둡게 → 밝게
        a.page.focus('[data-theme-pick="dark"]')
        a.page.keyboard.press("ArrowRight")
        assert a.js(THEME_PICKS_JS)[0] == ["system", "true", 0] and a.js("() => document.activeElement.dataset.themePick") == "system"
        a.page.keyboard.press("ArrowLeft")
        a.page.keyboard.press("ArrowLeft")
        assert a.js("() => document.activeElement.dataset.themePick") == "light" and a.js(THEME_STATE_JS)["theme"] == "light"
        a.page.click('[data-theme-pick="dark"]')
        # 새로 고침
        a.page.reload()
        a.page.wait_for_selector(".screen.splash #go")
        assert a.js(THEME_STATE_JS)["theme"] == "dark"
        a.start()
        _go_tab(a, "settings")
        assert a.js(THEME_PICKS_JS)[2] == ["dark", "true", 0]
        # 개발자 모드 켜기(확인) → 끄기
        a.page.locator("#dev").scroll_into_view_if_needed()
        a.page.click("#dev")
        a.page.wait_for_selector(".modal")
        a.page.click(".modal .btn.primary")
        a.page.wait_for_selector(".screen.settings #dev[aria-checked=true]")
        assert a.js(THEME_STATE_JS)["theme"] == "dark" and a.js(THEME_PICKS_JS)[2][1] == "true", "dev on keeps the theme"
        a.page.locator("#dev").scroll_into_view_if_needed()
        a.page.click("#dev")
        a.page.wait_for_selector(".screen.settings #dev[aria-checked=false]")
        assert a.js(THEME_STATE_JS)["theme"] == "dark" and a.js(THEME_PICKS_JS)[2][1] == "true", "dev off keeps the theme"
        # 저장 가져오기
        mine = dict(a.save(), xp=99, yeopjeon=12)
        a.page.set_input_files("#import", files=[{"name": "dueogi-sql-save.json", "mimeType": "application/json",
                                                  "buffer": json.dumps(mine).encode()}])
        a.page.wait_for_selector(".modal-back")
        a.page.click(".modal .btn.primary")
        a.page.wait_for_selector(".screen.home")
        assert a.save()["xp"] == 99
        assert a.js(THEME_STATE_JS)["theme"] == "dark", "import keeps the theme"
        assert a.js("(k) => localStorage.getItem(k)", THEME_KEY) == "dark"
        raw = a.js("(k) => localStorage.getItem(k)", SAVE_KEY)
        assert "theme" not in json.loads(raw) and "dueogi-sql.theme" not in raw and json.loads(raw)["saveVer"] == seed["saveVer"], raw[:200]
        assert not a.errors, a.errors


def test_theme_dark_csp():
    """v0.3.4: 배포판(엄격한 CSP 메타, 인라인 스크립트 지문 3개)을 「어둡게」로 열어 첫 레슨 1-1 끝까지 + 가게 하루·칸 시험 실행 →
    CSP 위반 0, 앱 밖 주소 요청 0. 머리 스크립트가 CSP에 막히면 위반으로 잡힘(첫 그림 전 data-theme는 test_theme_no_flash가 봄)"""
    a, w = _csp_app(url=real_url(), init_js=_theme_init("dark"))
    with a:
        assert a.js(THEME_STATE_JS)["theme"] == "dark"
        a.start()
        a.page.click("#continue")
        a.play("1-1")
        a.dismiss()
        a.page.click("#home")
        a.page.wait_for_selector(".screen.home")
        a.dismiss()
        assert a.js(THEME_STATE_JS)["theme"] == "dark"
        v = w.violations()
        print("    dark first lesson: %d requests, foreign %s, violations %s" % (w.requests, w.foreign, v))
        assert v == [] and w.foreign == [], (v, w.foreign)
        assert not a.errors, a.errors
    a, w = _csp_app(save=_reentry_seed(), url=real_url(), init_js=_theme_init("dark"))
    with a:
        a.start()
        _to_stall(a)
        a.wait_engine()
        _to_editor(a, "restock")
        a.page.click("#sp-test")
        a.page.wait_for_selector(".sp-result .rtable, .sp-result .err-panel", timeout=ENGINE_READY_MS)
        a.page.click("#sp-close")
        a.page.wait_for_selector(".screen.stall")
        a.page.click("#open-day")
        a.page.wait_for_selector(".replay .replay-log li", timeout=30_000)
        a.page.wait_for_timeout(1200)
        a.page.click("#skip")
        a.page.wait_for_selector(".settle")
        a.page.click("#stall-close")
        a.page.wait_for_selector(".screen.home")
        _go_tab(a, "settings")
        a.page.click('[data-theme-pick="light"]')
        a.page.click('[data-theme-pick="dark"]')
        st = a.js(THEME_STATE_JS)
        v = w.violations()
        print("    dark stall day: %d requests, foreign %s, violations %s, state %s" % (w.requests, w.foreign, v, st))
        assert st["theme"] == "dark" and st["scheme"] == "dark", st
        assert v == [] and w.foreign == [], (v, w.foreign)
        assert not a.errors, a.errors



# ---------------------------------------------------------------- v0.5 분석 보고서 공방

def _ws_seed(last_ch, **extra):
    s = _seed_through(last_ch)
    s["tutorial"] = "done"
    s["settings"] = {"sound": False, "dailyGoal": 20, "name": ""}
    s.update(extra)
    return s


def _ws_card(a):
    return a.js(r"""() => { const c = document.querySelector('.workshop-card'); if (!c) return null;
      return { locked: c.classList.contains('locked'), text: c.innerText.replace(/\s+/g, ' ').trim(),
               dot: !!c.querySelector('.ws-dot'), go: !!c.querySelector('#workshop') }; }""")


def _to_workshop(a):
    a.page.click("#workshop")
    a.page.wait_for_selector("#app[data-screen=workshop] .screen.workshop")


def _open_report(a, rid):
    a.page.click('.screen.workshop [data-report="%s"]' % rid)
    a.page.wait_for_selector("#app[data-screen=report] .report-paper", timeout=20_000)


def _reports(a):
    return a.js("() => window.__dueogi.ctx.loadReports()")


def _ws(a):
    return (a.save() or {}).get("workshop") or {}


def _submit_section(a):
    """조립 줄의 카드로 「제출」 → 결론 고르기가 뜰 때까지(통과 뒤 0.6초에 종이를 다시 그림)"""
    a.wait_engine()
    a.page.wait_for_selector("#submit:not([disabled])")
    a.page.click("#submit")
    a.page.wait_for_selector(".rp-conclude, #console .err-panel", timeout=20_000)
    assert a.page.query_selector(".rp-conclude"), "build not accepted: " + a.page.inner_text("#console")


def _pick(a, text):
    h = a.page.evaluate_handle("(t) => [...document.querySelectorAll('.rp-opt')].find((b) => b.innerText.trim() === t) || null", text)
    assert h.as_element(), "option %r not on screen" % text
    h.as_element().click()


def _solve_section(a, sec, wrong_first=False):
    a.place(sec["build"]["cards"])
    _submit_section(a)
    c = sec["conclude"]
    if wrong_first:
        _pick(a, next(o for i, o in enumerate(c["options"]) if i != c["answer"]))
        a.page.wait_for_selector(".rp-opt.wrong")
        assert "표를 다시 봐요" in a.page.inner_text("#rp-feedback")
    _pick(a, c["options"][c["answer"]])


def _toast_count(a, needle):
    return a.js("(n) => [...document.querySelectorAll('#toasts .toast')].filter((t) => t.innerText.includes(n)).length", needle)


def _bar_widths(a, k):
    """k절 막대의 채움 너비(트랙 대비 %)"""
    return a.js("""(k) => [...document.querySelectorAll(`.rp-sec[data-k="${k}"] .bar-row`)].map((r) => {
      const t = r.querySelector('.bar-track').getBoundingClientRect().width - 3, f = r.querySelector('.bar-fill').getBoundingClientRect().width;
      return Math.round(f / t * 100); })""", k)


def test_workshop_locked():
    """5장 평가 전: 홈 카드는 잠김 안내만(단추 없음), 공방 목록은 모두 잠김, 보고서는 열리지 않음"""
    with App("iPhone 17", save=_ws_seed(4), url=real_url()) as a:
        a.start()
        c = _ws_card(a)
        assert c and c["locked"] and not c["go"] and not c["dot"], c
        assert "5장을 끝내면 첫 보고서 의뢰가 와요" in c["text"], c
        a.js("() => window.__dueogi.ctx.show('workshop')")
        a.page.wait_for_selector(".screen.workshop")
        assert a.page.query_selector_all(".ws-item.locked").__len__() == 5
        assert not a.page.query_selector("[data-report]")
        a.js("() => window.__dueogi.ctx.show('report', { id: 'R1' })")
        a.page.wait_for_selector(".screen.workshop")
        assert "5장을 끝내면 열려요" in a.page.inner_text("#toasts")
        assert a.save().get("workshop") is None
        assert not a.page.query_selector(".tabbar"), "공방 화면에는 탭 줄이 없음"
        assert not a.errors, a.errors


def test_report_r1_full():
    """R1 처음부터 끝까지: 홈 카드 점 → 공방 → 조립 → 표 → 결론 오답 한 번 → 정답 → 막대 → … → 완성 창 → 책장 → 다시 보기"""
    with App("iPhone 17", save=_ws_seed(5), url=real_url()) as a:
        a.start()
        c = _ws_card(a)
        assert c and not c["locked"] and c["dot"] and "의뢰 1편 · 완성 0편" in c["text"], c
        xp0 = a.save()["xp"]
        _to_workshop(a)
        assert a.page.query_selector('.ws-item.open [data-report="R1"]')
        rep = next(r for r in _reports(a) if r["id"] == "R1")
        _open_report(a, "R1")
        for k, sec in enumerate(rep["sections"]):
            _solve_section(a, sec, wrong_first=(k == 0))
            if k < len(rep["sections"]) - 1:
                a.page.wait_for_selector(".rp-sec[data-k='%d'] .rp-conc" % k)
                a.page.wait_for_selector("#rp-build .bbank")
            if k == 0:
                assert a.page.query_selector(".rp-sec[data-k='0'] .rtable"), "1절 표가 종이에"
            if k == 1:
                a.page.wait_for_selector(".rp-sec[data-k='1'] .bar-row")
                w = _bar_widths(a, 1)
                assert len(w) == 5 and w[-1] >= 98 and all(x <= w[-1] for x in w), w
        a.page.wait_for_selector(".modal.report-done", timeout=10_000)
        done_text = a.page.inner_text(".modal.report-done")
        assert "XP +20" in done_text and "첫 보고서" in done_text and rep["finale"][:10] in done_text, done_text
        s = a.save()
        assert s["xp"] - xp0 == 35, (xp0, s["xp"])
        assert "first_report" in s["badges"]
        assert "R1" in s["workshop"]["done"] and "R1" not in s["workshop"]["open"], s["workshop"]
        a.page.wait_for_timeout(GUARD_WAIT)
        a.page.click(".modal.report-done .btn.primary")
        a.page.wait_for_selector(".screen.workshop .ws-shelf .ws-item.done")
        # 다시 보기: 질의를 다시 돌려 같은 보고서(읽기만)
        a.page.click('.ws-shelf [data-report="R1"]')
        a.page.wait_for_selector(".screen.report.read-only .rp-finale")
        a.page.wait_for_selector(".rp-sec[data-k='2'] .bar-row")
        assert len(a.page.query_selector_all(".rp-sec")) == 3
        assert len(a.page.query_selector_all(".rp-conc")) == 3
        assert not a.page.query_selector("#rp-build") and not a.page.query_selector(".rp-conclude")
        assert a.save()["xp"] - xp0 == 35, "다시 보기는 XP 없음"
        a.page.click("#rp-back")
        a.page.wait_for_selector(".screen.workshop")
        a.page.click("#ws-close")
        a.page.wait_for_selector(".screen.home")
        c = _ws_card(a)
        assert not c["dot"] and "완성 1편" in c["text"], c
        assert not a.errors, a.errors


def test_report_resume():
    """절 도중에 놓은 카드가 새로 고침 뒤에도 남고, 결론 차례도 남는다"""
    with App("iPhone 17", save=_ws_seed(5), url=real_url()) as a:
        a.start()
        rep = next(r for r in _reports(a) if r["id"] == "R1")
        cards = rep["sections"][0]["build"]["cards"]
        _to_workshop(a)
        _open_report(a, "R1")
        a.page.wait_for_selector("#rp-build .bbank")
        for t in cards[:3]:
            a.tap_card(t)
        assert a.line_texts() == cards[:3]
        a.page.reload()
        a.page.wait_for_selector(".screen.splash #go")
        a.start()
        assert _ws_card(a)["go"]
        _to_workshop(a)
        assert a.page.query_selector('.ws-item.doing [data-report="R1"]'), "진행 중으로 보임"
        _open_report(a, "R1")
        a.page.wait_for_selector("#rp-build .bbank")
        assert a.line_texts() == cards[:3], a.line_texts()
        a.place(cards)
        _submit_section(a)
        a.page.reload()
        a.page.wait_for_selector(".screen.splash #go")
        a.start()
        _to_workshop(a)
        _open_report(a, "R1")
        a.page.wait_for_selector(".rp-conclude")
        assert a.page.query_selector(".rp-sec[data-k='0'] .rp-result"), "통과한 절 결과가 종이에 남음"
        assert not a.errors, a.errors


def test_report_double_tap():
    """「실행」·「제출」·결론을 빠르게 두 번 눌러도 XP는 한 번(절 5)"""
    with App("iPhone 17", save=_ws_seed(5), url=real_url()) as a:
        a.start()
        rep = next(r for r in _reports(a) if r["id"] == "R1")
        sec = rep["sections"][0]
        xp0 = a.save()["xp"]
        _to_workshop(a)
        _open_report(a, "R1")
        a.place(sec["build"]["cards"])
        a.wait_engine()
        a.page.wait_for_selector("#run:not([disabled])")
        a.page.dblclick("#run")
        a.page.wait_for_selector("#console .rtable", timeout=20_000)
        a.page.wait_for_selector("#submit:not([disabled])")
        a.page.dblclick("#submit")
        a.page.wait_for_selector(".rp-conclude", timeout=20_000)
        right = sec["conclude"]["options"][sec["conclude"]["answer"]]
        # 같은 단추를 한 JS 호출 안에서 두 번 누름(Playwright dblclick은 두 번째 누름이 다시 그린 뒤에 떨어져 진짜 두 번 누르기가 아님)
        n = a.js("""(t) => { const b = [...document.querySelectorAll('.rp-opt')].find((x) => x.innerText.trim() === t);
          if (!b) return 0; b.click(); b.click(); return 2; }""", right)
        assert n == 2, "right option not on screen"
        a.page.wait_for_selector("#rp-build .bbank")
        a.page.wait_for_timeout(400)
        s = a.save()
        assert s["xp"] - xp0 == 5, (xp0, s["xp"])
        assert s["workshop"]["open"]["R1"]["step"] == 1, s["workshop"]
        assert _toast_count(a, "1절 완성") == 1, "double tap on the conclusion must finish the section once: %r" % a.page.inner_text("#toasts")
        assert not a.errors, a.errors


def test_reentry_workshop():
    """공방·보고서를 10번 드나든 뒤 한 번 누르면 한 번만: 결론 알림 한 번, XP 한 번, 저장 한 번(v0.3.3 규칙)"""
    with App("iPhone 17", save=_ws_seed(5), url=real_url()) as a:
        a.start()
        rep = next(r for r in _reports(a) if r["id"] == "R1")
        for _ in range(REENTER_N):
            _to_workshop(a)
            a.page.click("#ws-close")
            a.page.wait_for_selector(".screen.home")
        _to_workshop(a)
        for _ in range(REENTER_N):
            _open_report(a, "R1")
            a.page.wait_for_selector("#rp-build .bbank")
            a.page.click("#rp-back")
            a.page.wait_for_selector(".screen.workshop")
        # 10번 드나든 뒤 실행기 구독이 남지 않음(떠날 때 조립 화면을 뗌)
        n_listen = a.js("() => window.__dueogi.ctx.sql._listeners.size")
        assert n_listen == 0, "engine listeners left after leaving the report 10 times: %r" % n_listen
        # 「제출」을 누르자마자 떠남: 늦게 끝난 채점이 공방 화면 위에 종이를 그리거나 저장(built)을 바꾸지 않음
        _open_report(a, "R1")
        a.place(rep["sections"][0]["build"]["cards"])
        a.wait_engine()
        a.page.wait_for_selector("#submit:not([disabled])")
        a.js("() => { document.querySelector('#submit').click(); document.querySelector('#rp-back').click(); }")
        a.page.wait_for_timeout(1500)
        assert a.page.query_selector(".screen.workshop"), "workshop screen must stay"
        assert not a.page.query_selector(".report-paper"), "late grading drew the report paper over the workshop"
        assert not (_ws(a).get("open", {}).get("R1", {}) or {}).get("built"), "late grading saved built: true after leaving"
        _open_report(a, "R1")
        xp0 = a.save()["xp"]
        a.js("""() => { window.__writes = 0; const k = 'dueogi-sql-save', o = Storage.prototype.setItem;
          Storage.prototype.setItem = function (key, v) { if (key === k && v.includes('"done":{"R1"') === false && v.includes('"step":1')) window.__writes++; return o.call(this, key, v); }; }""")
        _solve_section(a, rep["sections"][0])
        a.page.wait_for_selector("#rp-build .bbank")
        a.page.wait_for_timeout(500)
        assert _toast_count(a, "1절 완성") == 1, a.page.inner_text("#toasts")
        assert a.save()["xp"] - xp0 == 5
        assert a.js("() => window.__writes") == 1, a.js("() => window.__writes")
        assert not a.errors, a.errors


def test_report_load_errors():
    """보고서 파일 받기 실패: 404(새 판) → 「새로 고치기」, 요청 실패 → 「다시 시도」, 다시 되면 「다시 시도」로 펼쳐짐"""
    with App("iPhone 17", save=_ws_seed(5), url=real_url()) as a:
        a.start()
        mode = {"m": "404"}

        def route(r):
            if mode["m"] == "404":
                r.fulfill(status=404, body="not found")
            elif mode["m"] == "abort":
                r.abort()
            else:
                r.continue_()
        a.context.route("**/reports-*.json", route)
        _to_workshop(a)
        a.page.click('.screen.workshop [data-report="R1"]')
        a.page.wait_for_selector(".report-wait[data-state=error][data-kind=stale]", timeout=15_000)
        assert "새로 고치기" in a.page.inner_text("#rp-retry")
        a.page.click("#rp-home")
        a.page.wait_for_selector(".screen.workshop")
        # 앞의 실패는 기억하지 않음 → 이번엔 네트워크 실패
        mode["m"] = "abort"
        a.page.click('.screen.workshop [data-report="R1"]')
        a.page.wait_for_selector(".report-wait[data-state=error][data-kind=offline]", timeout=15_000)
        assert "다시 시도" in a.page.inner_text("#rp-retry")
        mode["m"] = "ok"
        a.page.click("#rp-retry")
        a.page.wait_for_selector(".report-paper", timeout=15_000)
        a.page.wait_for_selector("#rp-build .bbank")
        assert not [e for e in a.errors if e.startswith("pageerror")], a.errors


def test_workshop_dev_all_open():
    """개발자 모드: 새 저장이어도 보고서 다섯 편이 모두 열림(R5도 펼쳐짐). 학습 기록 칸은 그대로"""
    with App("iPhone 17", save=_ws_seed(0), url=real_url(), init_js="try{localStorage.setItem('dueogi-sql.dev','1')}catch(e){}") as a:
        a.start()
        c = _ws_card(a)
        assert c and not c["locked"] and "의뢰 5편" in c["text"], c
        _to_workshop(a)
        assert len(a.page.query_selector_all(".ws-item.open")) == 5
        _open_report(a, "R5")
        a.page.wait_for_selector("#rp-build .bbank")
        assert "한약수" in a.page.inner_text(".rp-client")
        assert a.js("() => window.__dueogi.ctx.dev") is True
        assert not a.errors, a.errors


def test_workshop_dark_csp():
    """어둡게 + 배포 CSP: 공방 → R1 1절 조립·결론 → 2절 막대가 그려짐 → 위반 0, 앱 밖 요청 0"""
    a, w = _csp_app(save=_ws_seed(5), url=real_url(), init_js=_theme_init("dark"))
    with a:
        a.start()
        assert a.js(THEME_STATE_JS)["theme"] == "dark"
        rep = next(r for r in _reports(a) if r["id"] == "R1")
        _to_workshop(a)
        _open_report(a, "R1")
        _solve_section(a, rep["sections"][0])
        a.page.wait_for_selector("#rp-build .bbank")
        _solve_section(a, rep["sections"][1])
        a.page.wait_for_selector(".rp-sec[data-k='1'] .bar-row")
        w1 = _bar_widths(a, 1)
        assert max(w1) >= 98 and min(w1) > 0, w1
        v = w.violations()
        print("    dark workshop: %d requests, foreign %s, violations %s, bars %s" % (w.requests, w.foreign, v, w1))
        assert v == [] and w.foreign == [], (v, w.foreign)
        assert not a.errors, a.errors


def _ws_shot_dir():
    d = os.path.join(ROOT, ".superpowers", "sdd", "v0.5", "shots")
    os.makedirs(d, exist_ok=True)
    return d


def test_workshop_shots():
    """아이폰 17·SE, 밝게·어둡게: 홈 카드, 공방 목록, 막대 절, 결론, 완성 창, 책장. 화면마다 넘침·작은 단추 없음"""
    d = _ws_shot_dir()
    fails = []
    for device in ("iPhone 17", "iPhone SE (3rd gen)"):
        for theme in ("light", "dark"):
            tag = "%s-%s" % (slug(device).replace("-(3rd-gen)", ""), theme)
            with App(device, save=_ws_seed(5), url=real_url(), init_js=_theme_init(theme)) as a:
                a.start()
                rep = next(r for r in _reports(a) if r["id"] == "R1")
                a.page.evaluate("() => document.querySelector('.workshop-card').scrollIntoView({ block: 'center' })")
                a.page.screenshot(path=os.path.join(d, "%s-home-card.png" % tag))
                _measure_ok(a, "home-card", fails)
                _to_workshop(a)
                a.page.screenshot(path=os.path.join(d, "%s-list.png" % tag))
                _measure_ok(a, "workshop", fails)
                _open_report(a, "R1")
                a.page.wait_for_selector("#rp-build .bbank")
                _measure_ok(a, "report-build", fails)
                _solve_section(a, rep["sections"][0])
                a.page.wait_for_selector("#rp-build .bbank")
                a.place(rep["sections"][1]["build"]["cards"])
                _submit_section(a)
                a.page.wait_for_selector(".rp-sec[data-k='1'] .bar-row")
                a.page.evaluate("() => document.querySelector('.rp-sec[data-k=\"1\"]').scrollIntoView({ block: 'start' })")
                a.page.wait_for_timeout(200)
                a.page.screenshot(path=os.path.join(d, "%s-bars.png" % tag))
                a.page.evaluate("() => document.querySelector('.rp-conclude').scrollIntoView({ block: 'center' })")
                a.page.screenshot(path=os.path.join(d, "%s-conclude.png" % tag))
                _measure_ok(a, "report-conclude", fails)
                c = rep["sections"][1]["conclude"]
                _pick(a, c["options"][c["answer"]])
                a.page.wait_for_selector("#rp-build .bbank")
                _solve_section(a, rep["sections"][2])
                a.page.wait_for_selector(".modal.report-done")
                a.page.wait_for_timeout(300)
                a.page.screenshot(path=os.path.join(d, "%s-done.png" % tag))
                _measure_ok(a, "report-done", fails)
                a.page.wait_for_timeout(GUARD_WAIT)
                a.page.click(".modal.report-done .btn.primary")
                a.page.wait_for_selector(".ws-shelf .ws-item.done")
                a.page.wait_for_timeout(200)
                a.page.screenshot(path=os.path.join(d, "%s-shelf.png" % tag))
                _measure_ok(a, "workshop-shelf", fails)
                assert not a.errors, a.errors
    print("    shots: %s" % d)
    assert not fails, fails


def _select(argv):
    """인자: 시험 이름(test_…) 또는 --only 이름(test_<이름> 또는 test_<이름>_… 모두). 없으면 전부"""
    names = [n for n, f in globals().items() if n.startswith("test_") and callable(f)]
    if not argv:
        return names
    want, exact = [], []
    it = iter(argv)
    for x in it:
        if x == "--only":
            want.append(next(it, ""))
        elif x.startswith("--only="):
            want.append(x.split("=", 1)[1])
        else:
            exact.append(x)
    picked = [n for n in names if n in exact or any(n == "test_" + w or n.startswith("test_" + w + "_") for w in want)]
    if not picked:
        raise SystemExit("flow.py: no test matches %s (have: %s)" % (argv, ", ".join(names)))
    return picked


def _lesson_arg(argv):
    """--lesson 1-3 또는 --lesson=1-3 의 값(없거나 비면 "")"""
    for i, x in enumerate(argv):
        if x.startswith("--lesson="):
            return x.split("=", 1)[1].strip()
        if x == "--lesson":
            return argv[i + 1].strip() if i + 1 < len(argv) else ""
    return ""


def main():
    if "--lesson" in sys.argv[1:] or any(x.startswith("--lesson=") for x in sys.argv[1:]):
        lid = _lesson_arg(sys.argv[1:])
        if not lesson_id_ok(lid):
            raise SystemExit("flow.py: --lesson needs a lesson id like 1-3 or 1-A1")
        t0 = time.time()
        shots, fails = walk_lesson(lid)
        print("walk %s: %d screens (%.0fs) -> %s" % (lid, len(shots), time.time() - t0, OUT))
        for x in shots:
            print("  " + x)
        for x in fails:
            print("PROBLEM " + x)
        print("PASS walk %s" % lid if not fails else "FAIL walk %s (%d problems)" % (lid, len(fails)))
        return 1 if fails else 0
    tests = [(n, globals()[n]) for n in _select(sys.argv[1:])]
    t0 = time.time()
    env()
    print("build: " + _env["build"].replace("\n", " | "))
    fails = skips = 0
    for name, f in tests:
        t = time.time()
        try:
            f()
            print("PASS %s (%.0fs)" % (name, time.time() - t))
        except SkipTest as e:
            skips += 1
            print("SKIP %s - %s" % (name, e))
        except Exception as e:  # noqa: BLE001
            fails += 1
            print("FAIL %s (%.0fs) - %s: %s" % (name, time.time() - t, type(e).__name__, str(e)[:3000]))
    print("%d passed, %d failed, %d skipped (%.0fs). screenshots: %s" % (len(tests) - fails - skips, fails, skips, time.time() - t0, OUT))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
