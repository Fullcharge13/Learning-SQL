#!/usr/bin/env python3
"""README 첫머리 가로 카드뉴스 5장(한국어·영어, 1620×1000)을 만든다 (2026-11-30 README 정리).

    python3 tools/readme_cards.py            # 화면 캡처 → 카드 10장(docs/img/card-0N.png, card-en-0N.png)
    python3 tools/readme_cards.py --cards    # 캡처는 그대로 두고 카드만 다시 그림(문구·배치 고칠 때)

순서
1. 화면 캡처: tests/flow.py의 도구(실제 레슨으로 빌드한 dist, 아이폰 17 화면, 같은 저장 씨앗)로 앱을 열어
   홈·카드 조립·가게·보고서·배지 화면을 찍는다 → tests/out/cards/shots/ (저장소에 넣지 않음)
2. 카드 그리기: 카드마다 HTML(크림 바탕·남색 글자·청록 강조, 색은 src/style.css의 값)을 Playwright로 1620×1000으로 찍는다.
   두억이 그림은 src/dueogi.js의 dueogiSVG로 그 자리에서 그린다(이미지 파일 없음).
3. 숫자(장·레슨·문제·의뢰·성장·칸·보고서·배지·의상)는 tools/readme_gen.py의 card_numbers(데이터에서 셈)에서 온다.
4. 450KB를 넘는 카드는 색 수를 줄여(PIL quantize) 다시 저장한다.

앱 화면 속 글자는 한국어 그대로다(앱이 아직 한국어만 있음). 영어 카드는 바깥 문구만 영어다.
다른 회사의 캐릭터·로고는 그리지 않는다(아이폰·안드로이드도 글자로만 적음).
"""
import base64
import html
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tests"))
import readme_gen  # noqa: E402

OUT = os.path.join(ROOT, "tests", "out", "cards")
SHOTS = os.path.join(OUT, "shots")
IMG = os.path.join(ROOT, "docs", "img")
W, H = 1620, 1000
MAX_BYTES = 450 * 1024

# src/style.css :root 값(밝게)
C = {"paper": "#FBF6EA", "paper2": "#F2E9D5", "card": "#FFFDF8", "line": "#E2D6BD", "ink": "#22304A", "ink2": "#555F72",
     "teal": "#1F9E93", "teal_ink": "#12756D", "teal_deep": "#0B5953", "sun": "#FFD43B", "sun_soft": "#FFF3C4",
     "coral": "#E4664F", "navy": "#1F2B3D"}


# ---------------------------------------------------------------- 1. 화면 캡처

def take_shots():
    import flow   # tests/flow.py: 빌드·서버·App·저장 씨앗을 그대로 쓴다
    os.makedirs(SHOTS, exist_ok=True)
    url = flow.real_url()
    dev = "iPhone 17"

    def rich(last_ch, **extra):
        s = flow._ws_seed(last_ch)
        s.update({"xp": 1240, "yeopjeon": 260,
                  "streak": {"days": 12, "best": 12, "lastGoalDate": flow.today(1), "todayDate": None, "todayXp": 0},
                  "badges": ["first_query", "book_reader", "count_dokkaebi", "streak7", "fixer", "hintfree10", "reviewer", "advanced1"],
                  "outfits": ["basic", "merchant", "seonbi", "detective"], "outfit": "merchant"})
        s.update(extra)
        return s

    def snap(a, name):
        a.page.wait_for_timeout(300)
        # 잠깐 뜨는 알림(「1절 완성! XP +5」 등)이 제목을 가리지 않게 숨긴다
        a.js("() => { const t = document.getElementById('toasts'); if (t) t.style.visibility = 'hidden'; }")
        a.page.screenshot(path=os.path.join(SHOTS, name))
        print("  shot", name)

    # 홈(학습 길): 6장까지 끝낸 학습자
    with flow.App(dev, save=rich(6), url=url) as a:
        a.start()
        snap(a, "home.png")
        a.page.click('.tabbar [data-go="badges"]')
        a.page.wait_for_selector("#app[data-screen=badges]")
        snap(a, "badges.png")
        a.page.click('.tabbar [data-go="closet"]')
        a.page.wait_for_selector("#app[data-screen=closet]")
        snap(a, "closet.png")

    # 카드 조립: 3-1 레슨의 조립 문제, 정답 카드를 놓고 「실행」 → 결과 표
    lid = "3-1"
    with flow.App(dev, save=flow._seed_before(lid), url=url) as a:
        a.start()
        a.page.click("#continue")
        a.page.wait_for_selector(".screen.lesson")
        items = flow._to_build(a, lid)
        it = items[a.which_item(items)]
        a.wait_engine()
        a.place(it["cards"])
        a.build_press("run")
        a.page.wait_for_selector("#console .sql-result, #console table", timeout=20_000)
        # 「내가 만든 SQL」 줄이 위 진행 막대 바로 아래에 오게(조립한 카드와 결과 표가 함께 보이게)
        # 잘린 줄 없이 깨끗한 가장자리에서 시작: 고정된 위 막대(.lesson-top) 바로 아래에 왼쪽은 「카드 조립」 꼬리표·문제 글,
        # 오른쪽은 힌트 줄이 오게 스크롤한다(오른쪽은 그 아래 실행 결과 표가 함께 보임)
        top_at = ("(sel) => { const bar = document.querySelector('.lesson-top').getBoundingClientRect().bottom;"
                  " const e = document.querySelector(sel); window.scrollTo(0, e.getBoundingClientRect().top + scrollY - bar - 14); }")
        a.page.evaluate(top_at, ".item.build .build-tag")
        snap(a, "build.png")
        # 결과 표 아래가 페이지 끝이라 그대로는 힌트 줄을 맨 위까지 올릴 수 없다 → 캡처 동안만 아래에 빈 여백을 붙인다
        a.page.evaluate("() => { document.querySelector('.item.build').style.paddingBottom = '600px'; }")
        a.page.evaluate(top_at, ".item.build .help-row")
        snap(a, "build-run.png")

    # 가게: 3장까지 끝낸 저장 → 장 열기 재생(손님이 오가는 모습), 그리고 칸 목록
    with flow.App(dev, save=flow._stall_seed(True), url=url) as a:
        a.start()
        flow._to_stall(a)
        snap(a, "stall-idle.png")
        a.page.click("#open-day")
        a.page.wait_for_selector(".replay .replay-log li", timeout=30_000)
        a.page.wait_for_timeout(2600)
        a.page.wait_for_selector(".stall-svg .cust.in", timeout=10_000)
        a.page.wait_for_timeout(380)
        snap(a, "stall-replay.png")

    # 보고서 공방: R1 둘째 절(막대) — flow.test_workshop_shots와 같은 길
    with flow.App(dev, save=flow._ws_seed(5), url=url) as a:
        a.start()
        rep = next(r for r in flow._reports(a) if r["id"] == "R1")
        flow._to_workshop(a)
        snap(a, "workshop.png")
        flow._open_report(a, "R1")
        a.page.wait_for_selector("#rp-build .bbank")
        flow._solve_section(a, rep["sections"][0])
        a.page.wait_for_selector("#rp-build .bbank")
        a.place(rep["sections"][1]["build"]["cards"])
        flow._submit_section(a)
        a.page.wait_for_selector(".rp-sec[data-k='1'] .bar-row")
        a.page.evaluate("() => document.querySelector('.rp-sec[data-k=\"1\"]').scrollIntoView({ block: 'start' })")
        snap(a, "report-bars.png")


# ---------------------------------------------------------------- 2. 카드 그리기

def dueogi_svg(face, outfit, size):
    js = ("import(process.argv[1]).then((m) => process.stdout.write(m.dueogiSVG(JSON.parse(process.argv[2]))))")
    r = subprocess.run(["node", "--input-type=module", "-e", js, "file://" + os.path.join(ROOT, "src", "dueogi.js"),
                        json.dumps({"face": face, "outfit": outfit, "size": size})], capture_output=True, text=True, check=True, cwd=ROOT)
    return r.stdout


def shot_uri(name):
    with open(os.path.join(SHOTS, name), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: %(W)dpx; height: %(H)dpx; overflow: hidden; }
body { font-family: "Noto Sans CJK KR", "Noto Sans KR", sans-serif; color: %(ink)s; word-break: keep-all;
  background-color: %(paper)s;
  background-image: linear-gradient(rgba(34,48,74,.045) 1px, transparent 1px), linear-gradient(90deg, rgba(34,48,74,.045) 1px, transparent 1px);
  background-size: 32px 32px; position: relative; }
body.teal { background: %(teal_ink)s; color: #fff; }
.brand { position: absolute; left: 90px; top: 56px; font-size: 34px; font-weight: 900; letter-spacing: -.5px; }
.brand b { color: %(sun)s; }
.pg { position: absolute; right: 90px; top: 58px; font: 500 30px "DejaVu Sans Mono", monospace; color: %(ink2)s; letter-spacing: 2px; }
body.teal .pg { color: rgba(255,255,255,.8); }
.left { position: absolute; left: 90px; top: 170px; width: %(lw)dpx; }
.kick { font-size: 34px; font-weight: 700; color: %(teal_ink)s; margin-bottom: 26px; }
body.teal .kick { color: %(sun)s; }
h1 { font-size: 84px; line-height: 1.08; font-weight: 900; letter-spacing: -2px; margin-bottom: 30px; }
.sub { font-size: 31px; line-height: 1.6; color: %(ink2)s; }
body.teal .sub { color: rgba(255,255,255,.9); }
.tiles { position: absolute; left: 90px; bottom: 150px; display: flex; gap: 16px; }
.tile { background: %(navy)s; color: #fff; border-radius: 28px; padding: 24px 26px 22px; width: %(tw)dpx; }
.tile .n { color: %(sun)s; font-size: 56px; font-weight: 900; line-height: 1.05; letter-spacing: -1px; }
.tile .l { font-size: 25px; font-weight: 700; margin-top: 8px; }
.tile .l2 { font-size: 20px; font-weight: 500; color: rgba(255,255,255,.75); margin-top: 2px; }
.pill { position: absolute; left: 90px; bottom: 80px; background: %(sun)s; color: %(ink)s; font-size: 34px; font-weight: 900;
  padding: 16px 30px; border-radius: 40px; }
.phone { position: absolute; border: 13px solid %(navy)s; border-radius: 54px; overflow: hidden; background: %(paper)s;
  box-shadow: 0 30px 60px rgba(31,43,61,.18); }
.phone img { display: block; width: 100%%; }
.chip { position: absolute; background: %(sun)s; color: %(ink)s; font-size: 30px; font-weight: 900; padding: 10px 26px; border-radius: 32px;
  z-index: 2; white-space: nowrap; }
.dg { position: absolute; }
.dg svg { display: block; }
.url { background: %(sun)s; color: %(ink)s; border-radius: 26px; padding: 26px 32px; font: 700 34px/1.45 "DejaVu Sans Mono", monospace;
  width: 640px; margin: 28px 0 24px; }
.how b { display: block; font-size: 30px; margin-bottom: 8px; }
.how p { font-size: 26px; line-height: 1.5; color: rgba(255,255,255,.92); }
.panel { position: absolute; right: 110px; top: 190px; width: 480px; height: 620px; background: %(paper)s; border-radius: 40px; }
.foot { position: absolute; left: 90px; right: 90px; bottom: 50px; border-top: 2px solid rgba(255,255,255,.3); padding-top: 26px;
  font-size: 28px; font-weight: 700; }
.note { position: absolute; font-size: 20px; color: %(ink2)s; }
"""


def phone(name, x, y, w, chip=None, note=None):
    h = round(w * 2043 / 1206)   # 캡처 비율(아이폰 17 화면 402×681)
    out = f'<div class="phone" style="left:{x}px;top:{y}px;width:{w + 26}px;height:{h + 26}px"><img src="{shot_uri(name)}"></div>'
    if chip:
        out += f'<div class="chip" style="left:{x + 30}px;top:{y - 56}px">{html.escape(chip)}</div>'
    if note:
        out += f'<div class="note" style="left:{x}px;top:{y + h + 40}px;width:{w + 26}px;text-align:center">{html.escape(note)}</div>'
    return out


def tiles(items, tw):
    return '<div class="tiles">' + "".join(
        f'<div class="tile" style="width:{tw}px"><div class="n">{html.escape(n)}</div><div class="l">{html.escape(l).replace(chr(10), '</div><div class="l2">')}</div></div>'
        for n, l in items) + "</div>"


def page(i, body, lang, teal=False, lw=760, tw=240):
    brand = "Dueogi &amp; SQL<b>!</b>" if lang == "en" else "두억이와 SQL<b>!</b>"
    css = CSS % dict(C, W=W, H=H, lw=lw, tw=tw)
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><style>{css}</style></head>'
            f'<body class="{"teal" if teal else ""}"><div class="brand">{brand}</div><div class="pg">0{i} / 05</div>{body}</body></html>')


def left(kick, h1, sub):
    return f'<div class="left"><div class="kick">{kick}</div><h1>{h1}</h1><div class="sub">{sub}</div></div>'


def cards(d, lang):
    c = readme_gen.card_numbers(d)
    stall_ch = d["stall"]["consts"]["UNLOCK_CHAPTER"]
    ws_ch = min(r["need"] for r in d["workshop"]["REPORTS"])
    url = c["app_url"].replace("https://", "").rstrip("/")
    host, path = url.split("/", 1)
    en = lang == "en"
    ko_note = "App screens are in Korean" if en else None
    out = []

    # 1. 하루 10분
    body = (left("One short lesson a day" if en else "하루 한 레슨, 짧고 가볍게",
                 "10 minutes<br>a day, SQL<br>on your phone" if en else "하루 10분,<br>폰으로 배우는<br>SQL",
                 "Nothing to install. From your first<br>SELECT to real market analysis" if en
                 else "설치 없이 휴대폰 브라우저에서<br>첫 SELECT부터 장터 분석까지")
            + f'<div class="dg" style="left:800px;top:400px">{dueogi_svg("cheer", "basic", 340)}</div>'
            + phone("home.png", 1150, 150, 360, note=ko_note)
            + f'<div class="pill">{"Free · No sign-up" if en else "무료 · 회원가입 없음"}</div>')
    out.append(page(1, body, lang, lw=700))

    # 2. 카드로 조립, 진짜로 실행
    t = ([(str(c["chapters"]), "chapters"), (str(c["lessons_all"]), f"lessons\nincl. {c['advanced']} bonus"), (f"{c['items']:,}", "questions")]
         if en else [(f"{c['chapters']}장", "커리큘럼"), (str(c["lessons_all"]), f"레슨\n심화 {c['advanced']} 포함"),
                     (f"{c['items']:,}", "문제")])
    body = (left(f"{c['chapters']}-chapter course · card building" if en else f"{c['chapters']}장 커리큘럼 · 카드 조립",
                 "Build SQL<br>from cards" if en else "타자 없이<br>카드로 SQL 조립",
                 "No typing. SQLite on your phone runs<br>each query for real and grades the table" if en
                 else "조립한 SQL은 휴대폰 안의 SQLite가<br>진짜로 실행하고 결과 표로 채점해요")
            + tiles(t, 210)
            + phone("build.png", 790, 190, 330, chip="Tap cards" if en else "카드로 조립")
            + phone("build-run.png", 1180, 190, 330, chip="Run it for real" if en else "진짜로 실행")
            + (f'<div class="note" style="left:790px;top:795px;width:746px;text-align:center">{ko_note}</div>' if en else ""))
    out.append(page(2, body, lang, lw=660))

    # 3. 두억이의 가게
    t = ([(str(c["requests"]), "requests"), (str(c["upgrades"]), "upgrades"), (str(c["slots"]), "automation slots")]
         if en else [(str(c["requests"]), "의뢰"), (str(c["upgrades"]), "성장"), (str(c["slots"]), "자동화 칸")])
    body = (left(f"Play #1 · from chapter {stall_ch}" if en else f"배운 걸로 놀기 ① · {stall_ch}장부터",
                 "Run Dueogi's<br>stall with SQL" if en else "SQL로 굴리는<br>두억이의 가게",
                 "Tell each slot which goods to look for,<br>then open the stall and watch a day go by" if en
                 else "자동화 칸에 「어떤 물건을 찾을지」 정해 두면<br>장 열기 한 번에 하루가 지나가요")
            + tiles(t, 240) + phone("stall-replay.png", 1120, 190, 380, chip="Open for the day" if en else "장 열기", note=ko_note))
    out.append(page(3, body, lang))

    # 4. 분석 보고서 공방 + 배지·의상
    t = ([(str(c["reports"]), "reports"), (str(c["badges"]), "badges"), (str(c["outfits"]), "outfits")]
         if en else [(str(c["reports"]), "보고서"), (str(c["badges"]), "배지"), (str(c["outfits"]), "두억이 의상")])
    body = (left(f"Play #2 · from chapter {ws_ch}" if en else f"배운 걸로 놀기 ② · {ws_ch}장부터",
                 "Write reports,<br>earn badges" if en else "보고서를 쓰고<br>배지를 모아요",
                 "Fill shopkeepers' requests with<br>query results: tables and bar charts" if en
                 else "가게 주인의 의뢰를 SQL 결과로 채워<br>표·막대그래프 보고서를 완성해요")
            + tiles(t, 210)
            + phone("report-bars.png", 790, 190, 330, chip="Report Workshop" if en else "분석 보고서 공방")
            + phone("closet.png", 1180, 190, 330, chip="Dueogi's closet" if en else "두억이 의상실")
            + (f'<div class="note" style="left:790px;top:795px;width:746px;text-align:center">{ko_note}</div>' if en else ""))
    out.append(page(4, body, lang, lw=660))

    # 5. 지금 바로 시작
    how = ([("Keep it like an app", ["iPhone: Safari → Share → “Add to Home Screen”",
                                     "Android: Chrome menu (⋮) → “Add to Home screen”", "Works offline once opened"])]
           if en else [("홈 화면에 앱처럼 두기", ["아이폰: 사파리 → 공유 → 「홈 화면에 추가」",
                                            "안드로이드: 크롬 메뉴(⋮) → 「홈 화면에 추가」", "한 번 열면 오프라인에서도 돼요"])])
    how_html = "".join(f'<div class="how"><b>{html.escape(b)}</b>' + "".join(f"<p>{html.escape(x)}</p>" for x in ps) + "</div>"
                       for b, ps in how)
    body = (f'<div class="left" style="width:860px;top:150px"><div class="kick">{"Start now" if en else "지금 바로"}</div>'
            f'<h1 style="font-size:76px">{"Your first query<br>starts with SELECT" if en else "오늘 첫 줄,<br>SELECT부터 시작해요"}</h1>'
            f'<div class="sub">{"Free · No sign-up · App in Korean" if en else "무료 · 회원가입 없음"}</div>'
            f'<div class="url">{html.escape(host)}/<br>{html.escape(path)}</div>{how_html}</div>'
            f'<div class="panel"></div><div class="dg" style="right:150px;top:215px">{dueogi_svg("proud", "basic", 400)}</div>'
            f'<div class="foot">{"5–10 minutes a day with Dueogi, from SELECT to market analysis" if en else "두억이와 하루 5~10분, 첫 SELECT부터 장터 분석까지"}</div>')
    out.append(page(5, body, lang, teal=True))
    return out


def render(d):
    os.makedirs(OUT, exist_ok=True)
    made = []
    if "flow" in sys.modules:   # 캡처 단계에서 띄운 Chromium을 그대로 쓴다(Playwright는 한 번만 시작할 수 있음)
        b = sys.modules["flow"].env()["browser"]
        own = None
    else:
        from playwright.sync_api import sync_playwright
        own = sync_playwright().start()
        b = own.chromium.launch()
    try:
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for lang in ("ko", "en"):
            for i, doc in enumerate(cards(d, lang), 1):
                src = os.path.join(OUT, f"card-{lang}-{i}.html")
                with open(src, "w", encoding="utf-8") as f:
                    f.write(doc)
                pg.goto("file://" + src)
                pg.wait_for_timeout(200)
                name = f"card-0{i}.png" if lang == "ko" else f"card-en-0{i}.png"
                dst = os.path.join(IMG, name)
                pg.screenshot(path=dst)
                shrink(dst)
                made.append((name, os.path.getsize(dst)))
        pg.close()
    finally:
        if own:
            b.close()
            own.stop()
    for name, size in made:
        print(f"  {name}  {size // 1024}KB")


def shrink(path):
    """450KB를 넘으면 색 수를 줄여 다시 저장(256색 → 넘으면 그대로 둠)"""
    from PIL import Image
    if os.path.getsize(path) <= MAX_BYTES:
        return
    im = Image.open(path).convert("RGB")
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)


def main():
    args = sys.argv[1:]
    if any(a not in ("--cards",) for a in args):
        sys.exit("사용법: python3 tools/readme_cards.py [--cards]")
    if "--cards" not in args or not os.path.isdir(SHOTS):
        take_shots()
    render(readme_gen.load_data())


if __name__ == "__main__":
    main()
