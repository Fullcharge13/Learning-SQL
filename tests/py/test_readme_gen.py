"""README 생성기(tools/readme_gen.py, 작업 17): SQL 앱 내용으로 만들고, 만든 파일이 생성 결과와 같은지(--check 어긋남 0).

2026-11-30 README 정리(리아 저장소와 같은 모양): README.md는 소개용으로 짧게(80줄 이하), 영어 README.en.md,
큰 표는 docs/curriculum.md · docs/play.md · docs/develop.md로. 다섯 파일 모두 같은 생성기가 만든다.

    python3 -m pytest tests/py -q
"""
import copy
import functools
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import readme_gen  # noqa: E402

DOCS = ("docs/curriculum.md", "docs/play.md", "docs/develop.md")
KO_FILES = ("README.md",) + DOCS
ALL_FILES = ("README.md", "README.en.md") + DOCS


@functools.lru_cache(maxsize=1)
def _data():
    return readme_gen.load_data()


@functools.lru_cache(maxsize=1)
def _built():
    """build는 {경로: 글} 묶음과 개수를 돌려준다"""
    return readme_gen.build(copy.deepcopy(_data()))


def _files(d=None):
    if d is None:
        return _built()[0]
    return readme_gen.build(d)[0]


def _ko(files=None):
    """한국어 네 파일을 이어 붙인 글(어느 파일로 옮겼든 사실이 남았는지 볼 때)"""
    files = files or _files()
    return "\n".join(files[p] for p in KO_FILES)


def _section(text, heading):
    """「## 제목」 절 본문(다음 ## 전까지)"""
    assert heading in text, heading
    return text.split(heading, 1)[1].split("\n## ")[0]


def _app_version():
    with open(os.path.join(ROOT, "src", "app.js"), encoding="utf-8") as f:
        return re.search(r'export const VERSION = "([^"]+)"', f.read()).group(1)


# ---------------------------------------------------------------- --check

def test_check_reports_zero_differences():
    """저장소의 다섯 파일이 데이터에서 다시 만든 것과 글자 하나까지 같음"""
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "readme_gen.py"), "--check"],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "어긋남 0" in r.stdout
    for p in ALL_FILES:
        assert p in r.stdout, p


def _write_all(root, files):
    for p, text in files.items():
        path = root / p
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def test_check_covers_every_generated_file(tmp_path, monkeypatch):
    """--check는 다섯 파일 각각을 본다: 다 같으면 통과, 하나만 어긋나도(또는 없어도) 실패"""
    files = _files()
    # 생성기는 실제 저장소의 소스(app.js 등)를 읽으므로 ROOT만 바꾸면 안 되고, 비교 대상 경로만 tmp로 돌린다
    monkeypatch.setattr(readme_gen, "OUT_ROOT", str(tmp_path))
    _write_all(tmp_path, files)
    monkeypatch.setattr(sys, "argv", ["readme_gen.py", "--check"])
    monkeypatch.setattr(readme_gen, "load_data", _data)
    readme_gen.main()   # 다 같으면 종료하지 않음
    for p in ALL_FILES:
        _write_all(tmp_path, files)
        (tmp_path / p).write_text(files[p].replace("SQL", "Python", 1), encoding="utf-8")
        try:
            readme_gen.main()
        except SystemExit as e:
            assert e.code == 1, p
        else:
            raise AssertionError("--check must fail when %s is stale" % p)
    _write_all(tmp_path, files)
    os.remove(tmp_path / "docs" / "play.md")
    try:
        readme_gen.main()
    except SystemExit as e:
        assert e.code == 1
    else:
        raise AssertionError("--check must fail when docs/play.md is missing")


# ---------------------------------------------------------------- 파일 모양

def test_files_are_two_readmes_and_three_docs():
    assert set(_files()) == set(ALL_FILES)


def test_readmes_are_short():
    files = _files()
    for p in ("README.md", "README.en.md"):
        n = files[p].count("\n")
        assert n <= 80, "%s %d줄" % (p, n)


def test_readmes_link_each_other():
    files = _files()
    assert "**한국어** | [English](README.en.md)" in files["README.md"].split("\n## ", 1)[0]
    assert "[한국어](README.md) | **English**" in files["README.en.md"].split("\n## ", 1)[0]


def test_readme_sections_in_order():
    ko = _files()["README.md"]
    want = ["## 한눈에 보기", "## 배우는 것", "## 배운 걸로 놀기", "## 시작하기", "## 개발자용", "## 출처와 독창성"]
    assert re.findall(r"^## .+$", ko, re.M) == want
    en = _files()["README.en.md"]
    assert re.findall(r"^## .+$", en, re.M) == ["## At a glance", "## What you'll learn", "## Play with what you learned",
                                                 "## Getting started", "## For developers", "## Credits"]


def _slug(heading):
    """GitHub 머리말 앵커: 소문자, 글자·숫자·공백·하이픈·밑줄만 남기고 공백은 하이픈"""
    h = heading.strip().lower()
    h = re.sub(r"[^\w\- ]", "", h)
    return h.replace(" ", "-")


def test_readme_links_point_to_docs_and_anchors_that_exist():
    files = _files()
    for p in ("README.md", "README.en.md"):
        links = re.findall(r"\]\((docs/[a-z]+\.md)(?:#([^)]*))?\)", files[p])
        assert {x for x, _ in links} == set(DOCS), (p, links)
        for doc, anchor in links:
            if anchor:
                slugs = {_slug(h) for h in re.findall(r"^#{1,3} (.+)$", files[doc], re.M)}
                assert anchor in slugs, (p, doc, anchor)


def test_docs_have_title_and_back_link_and_relative_images():
    files = _files()
    for p in DOCS:
        t = files[p]
        assert t.startswith("<!-- 이 파일은 tools/readme_gen.py가"), p
        assert "\n# " in t and "[← README로 돌아가기](../README.md)" in t, p
        assert 'src="docs/img/' not in t, p
        for src in re.findall(r'<img src="([^"]+)"', t):
            assert os.path.exists(os.path.join(ROOT, "docs", src)), (p, src)


def test_readme_has_no_big_tables():
    files = _files()
    for p in ("README.md", "README.en.md"):
        assert "| 1-1 |" not in files[p] and "| `shops` (" not in files[p], p
        assert "## 알려진 한계" not in files[p] and "## 폴더 구조" not in files[p], p


def test_readme_intro_has_no_other_brand_name():
    files = _files()
    for p in ("README.md", "README.en.md"):
        first = files[p].split("\n## ", 1)[0]
        assert "듀오링고" not in first and "Duolingo" not in first, p


# ---------------------------------------------------------------- 카드뉴스

def test_readme_cards_exist_and_are_wide_layout():
    files = _files()
    for p, prefix in (("README.md", "card-"), ("README.en.md", "card-en-")):
        imgs = re.findall(r'<img src="(docs/img/[^"]+)"[^>]*width="([^"]+)"', files[p])
        assert [s for s, _ in imgs] == ["docs/img/%s0%d.png" % (prefix, i) for i in range(1, 6)], (p, imgs)
        assert [wd for _, wd in imgs] == ["100%", "49%", "49%", "49%", "49%"], p
        for s, _ in imgs:
            assert os.path.exists(os.path.join(ROOT, s)), s


def test_card_numbers_come_from_data():
    """카드 2~4장의 숫자(그림과 alt 글)는 데이터에서 센 값이다"""
    d = _data()
    c = readme_gen.card_numbers(d)
    lessons = sum(len(ch["lessons"]) for ch in d["chapters"])
    adv = sum(len(ch["advanced"]) for ch in d["chapters"])
    items = sum(len(l["items"]) for ch in d["chapters"] for l in ch["lessons"] + ch["advanced"])
    assert c == {"chapters": len(d["chapters"]), "lessons_all": lessons + adv, "advanced": adv, "items": items,
                 "requests": len(d["stall"]["REQUESTS"]), "upgrades": len(d["stall"]["UPGRADES"]),
                 "slots": len(d["stall"]["SLOTS"]), "reports": len(d["workshop"]["REPORTS"]),
                 "badges": len(d["BADGES"]), "outfits": len(d["OUTFITS"]), "app_url": readme_gen.APP_URL}
    ko = _files()["README.md"]
    assert "%d장 · 레슨 %d(심화 %d 포함) · 문제 {:,}".format(items) % (c["chapters"], lessons + adv, adv) in ko
    assert "의뢰 %d · 성장 %d · 칸 %d" % (c["requests"], c["upgrades"], c["slots"]) in ko
    assert "보고서 %d · 배지 %d · 의상 %d" % (c["reports"], c["badges"], c["outfits"]) in ko


def test_card_numbers_follow_data_changes():
    d = copy.deepcopy(_data())
    d["stall"]["REQUESTS"].pop()
    d["BADGES"].pop()
    ko = _files(d)["README.md"]
    assert "의뢰 %d ·" % (len(d["stall"]["REQUESTS"])) in ko and "배지 %d ·" % len(d["BADGES"]) in ko


# ---------------------------------------------------------------- 영어 README

def test_english_readme_has_no_hangul():
    en = _files()["README.en.md"]
    body = "\n".join(l for l in en.split("\n") if "[한국어](README.md)" not in l)   # 언어 전환 줄만 예외
    assert not re.search(r"[가-힣]", body), re.findall(r".{0,20}[가-힣]+.{0,20}", body)[:5]


def test_english_readme_says_app_is_korean_only():
    en = _files()["README.en.md"]
    head = en.split("\n## ", 1)[0]
    assert "Korean only" in head or "Korean-only" in head
    assert en.count("(in Korean)") >= 3


def test_english_readme_counts_and_chapter_titles():
    d = _data()
    files, n = _built()
    en = files["README.en.md"]
    assert "# Dueogi & SQL! %s\n" % n["version"] in en
    assert "{} chapters · {} lessons · {} bonus lessons · {:,} questions".format(
        len(d["chapters"]), n["lessons"], n["advanced"], n["items"]) in en
    assert "%d stall requests" % len(d["stall"]["REQUESTS"]) in en and "%d analysis reports" % len(d["workshop"]["REPORTS"]) in en
    assert "%d badges" % n["badges"] in en and "%d outfits" % n["outfits"] in en
    for ch in d["chapters"]:
        cid = ch["chapter"]["id"]
        assert "Ch %d %s" % (cid, readme_gen.CHAPTER_EN[cid]) in en, cid


def test_english_chapter_titles_cover_every_chapter():
    """장을 더하면 영어 제목도 넣어야 한다(빠지면 생성기가 멈춤)"""
    d = copy.deepcopy(_data())
    assert set(readme_gen.CHAPTER_EN) == {ch["chapter"]["id"] for ch in d["chapters"]}
    extra = copy.deepcopy(d["chapters"][-1])
    extra["chapter"]["id"] = 99
    d["chapters"].append(extra)
    try:
        readme_gen.build(d)
    except SystemExit as e:
        assert "99" in str(e)
    else:
        raise AssertionError("missing English title must stop the generator")


# ---------------------------------------------------------------- 옮긴 내용이 빠지지 않음

# 정리 전 README(v0.5, 504줄)의 절·표 머리. 개수가 든 제목은 앞부분만 본다. 어느 한국어 파일에든 있어야 한다.
OLD_HEADINGS = [
    "## 실행 방법", "## 폴더 구조", "## 연습 데이터: 도깨비 장터", "## 레슨 ", "## 게임 장치", "### 일일 퀘스트 (",
    "### 배지 ", "### 두억이 의상 ", "## 두억이의 가게", "### 자동화 칸 ", "### 카드 ", "### 의뢰 ", "### 성장 ",
    "## 분석 보고서 공방", "### 보고서 ", "## 두억이\n", "## 고증 출처", "## 출처와 독창성", "## 알려진 한계",
]
OLD_TABLE_HEADS = [
    "| 하고 싶은 일 | 명령 | 설명 |", "| 명령 | 확인하는 것 |", "| 표 (뜻) | 열 (뜻) | 행 |",
    "| 레슨 | 제목 | 학습 목표 | 카드 조립 문제 | 핵심 개념 | 문제 |", "| 퀘스트 | 목표 | 보상(엽전) |",
    "| 배지 | 얻는 조건 |", "| 의상 | 얻는 법 | 의상실 설명 |", "| 칸 | 열리는 장 | 하는 일 |", "| 열리는 장 | 카드 수 | 카드 |",
    "| 번호 | 보내는 사람 | 열리는 장 | 목표 |", "| 성장 | 값 | 하는 일 |", "| 열리는 장 | 보고서 | 의뢰인 | 절(보여 주기) |",
    "| 항목 | 사전 | 주소 | 확인한 날 |",
]
OLD_FACTS = [
    "dueogi-sql-save", "Web Worker", "`SELECT` 또는 `WITH`로 시작하는 문장 하나만 실행해요(조회 전용)",
    "듀오링고의 학습 방식(연속 기록, 짧은 레슨, 퀘스트)만 참고했고", "저장소 설정에서 GitHub Pages를 켜면 이 주소로 열려요",
    "이 저장소는 앱의 **소스 코드**예요", "매일 도전 문제 틀 ", "표정 12가지", "docs/device-checklist.md",
    "docs/img/screen-card.png", "docs/img/screen-build.png", "docs/img/screen-done.png", "docs/img/dueogi-sheet.png",
    "docs/img/icon-180.png", "docs/img/icon-maskable-512.png", "licenses.txt", "Web Audio",
    "개발 과정과 결정 기록은 `LOG.md`",
]


def test_old_readme_sections_survive_somewhere():
    ko = _ko()
    # docs의 그림 경로는 img/…로 바뀌므로 README 기준 경로로 되돌려 찾는다
    ko_norm = ko + "\n" + "\n".join(_files()[p].replace('src="img/', 'src="docs/img/') for p in DOCS)
    for h in OLD_HEADINGS:
        assert ("\n" + h) in ko_norm, h
    for t in OLD_TABLE_HEADS:
        assert t in ko_norm, t
    for f in OLD_FACTS:
        assert f in ko_norm, f


def test_every_lesson_and_request_is_in_docs():
    d = _data()
    files = _files()
    cur, play = files["docs/curriculum.md"], files["docs/play.md"]
    for ch in d["chapters"]:
        for l in ch["lessons"] + ch.get("advanced", []):
            assert re.search(r"^\| %s \| " % re.escape(l["id"]), cur, re.M), l["id"]
    for r in d["stall"]["REQUESTS"]:
        assert re.search(r"^\| %d \| " % int(r["id"][1:]), play, re.M), r["id"]
    for b in d["BADGES"]:
        assert "| %s |" % readme_gen.cell(b["name"]) in play, b["id"]


# ---------------------------------------------------------------- 숫자·내용 (전부 데이터에서)

def test_counts_match_data():
    """README의 수는 레슨 데이터에서 직접 센 것과 같다(문제·심화를 더해도 숫자를 고칠 필요 없음).
    고정 숫자는 구조 규칙(17장, 장마다 본 과정 5레슨, 심화는 장마다 0 또는 3)만 본다."""
    d = _data()
    files, n = _built()
    readme, cur = files["README.md"], files["docs/curriculum.md"]
    chapters = d["chapters"]
    main = [l for ch in chapters for l in ch["lessons"]]
    adv = [l for ch in chapters for l in ch.get("advanced", [])]
    items = sum(len(l["items"]) for l in main + adv)
    builds = sum(1 for l in main + adv for i in l["items"] if i["type"] == "build")
    assert len(chapters) == 17 and len(main) == 85
    assert all(len(ch["lessons"]) == 5 for ch in chapters)
    assert all(len(ch.get("advanced", [])) in (0, 3) for ch in chapters)
    assert items > len(main) * 10  # 레슨마다 문제 10개 이상
    # 바닥(floor): 레슨·문제가 조용히 줄면 잡는다(v0.2 마무리: 본 과정 1112 · 심화 224 · 레슨 85 · 심화 18). 늘면 이 숫자를 올린다
    main_items = sum(len(l["items"]) for l in main)
    adv_items = sum(len(l["items"]) for l in adv)
    assert main_items >= 1112, main_items
    assert adv_items >= 224, adv_items
    assert len(main) >= 85 and len(adv) >= 18, (len(main), len(adv))
    version = _app_version()
    assert (n["lessons"], n["advanced"], n["items"], n["builds"], n["version"]) == (len(main), len(adv), items, builds, version)
    assert "# 두억이와 SQL! %s\n" % version in readme
    adv_part = "심화 레슨 %d개 · " % len(adv) if adv else ""
    assert "17장 · 레슨 %d개 · %s문제 %d개(그중 카드 조립 %d개)" % (len(main), adv_part, items, builds) in readme
    assert ("## 레슨 %d개" % len(main) + (" + 심화 %d개" % len(adv) if adv else "") + "\n") in cur
    for l in adv:
        assert re.search(r"^\| %s \| " % re.escape(l["id"]), cur, re.M), l["id"]
    play = files["docs/play.md"]
    assert "배지 %d개" % len(d["BADGES"]) in readme and "두억이 의상 %d벌" % len(d["OUTFITS"]) in readme
    assert "### 배지 %d개" % len(d["BADGES"]) in play and "### 두억이 의상 %d벌" % len(d["OUTFITS"]) in play
    # 장마다 표 하나, 레슨마다 줄 하나
    for ch in d["chapters"]:
        assert "### %d장. %s" % (ch["chapter"]["id"], ch["chapter"]["title"]) in cur
        assert "%d장 %s" % (ch["chapter"]["id"], ch["chapter"]["title"]) in readme
        for l in ch["lessons"]:
            assert re.search(r"^\| %s \| " % re.escape(l["id"]), cur, re.M), l["id"]


def test_build_items_listed_and_exams_marked():
    d = _data()
    cur = _files()["docs/curriculum.md"]
    first_build = next(i for i in d["chapters"][0]["lessons"][0]["items"] if i["type"] == "build")
    assert first_build["q"] in cur
    assert "카드 조립" in cur and "직접 작성" not in _ko()
    assert cur.count("**(장 평가)**") == 17


def test_market_table_and_currency():
    dev = _files()["docs/develop.md"]
    for t in ("shops", "items", "customers", "orders", "order_items"):
        assert "| `%s` (" % t in dev, t
    assert "| `shops` (가게) |" in dev and re.search(r"\| `items` \(물건\) \| .* \| 40 \|", dev)
    assert "엽전" in _ko()
    for text in _files().values():
        for old in ("바이트", "## 리아 교수", "리아 교수 의상", "Pyodide", "pytest tests/py -q` | 채점기", "runner.py", "CodeMirror"):
            assert old not in text, old


def test_reference_repos_and_scope():
    text = _files()["README.md"]
    assert "cybergeekgyan/SQL-for-Data-Scientists" in text and "주제 목차만 참고" in text and "열지 않았어요" in text
    assert "krishnaik06/The-Grand-Complete-Data-Science-Materials" in text and "GPL-2" in text and "복사하지 않았어요" in text
    assert "문제 유형" in text or "**유형**" in text
    assert "Fullcharge13/Learning-Python" in text
    assert "docs/lore-sources.md" in text and "창작 캐릭터" in text and "sql.js" in text and "MIT" in text
    en = _files()["README.en.md"]
    assert "cybergeekgyan/SQL-for-Data-Scientists" in en and "krishnaik06/The-Grand-Complete-Data-Science-Materials" in en
    assert "GPL-2" in en and "Fullcharge13/Learning-Python" in en and "docs/lore-sources.md" in en


def test_lore_sources_section():
    d = _data()
    play = _files()["docs/play.md"]
    assert "## 고증 출처" in play
    assert d["lore"], "lore rows parsed from docs/lore-sources.md"
    for x in d["lore"]:
        assert x["url"].startswith("https://encykorea.aks.ac.kr/") and x["date"] == "2026-11-06", x
        assert "| %s | %s | %s | %s |" % (x["item"], x["dict"], x["url"], x["date"]) in play
    assert any("두억시니" in x["item"] for x in d["lore"])
    assert "docs/lore-sources.md" in _files()["docs/develop.md"]


def test_readme_images_exist():
    files = _files()
    for p in ("README.md", "README.en.md"):
        for src in re.findall(r'<img src="([^"]+)"', files[p]):
            assert os.path.exists(os.path.join(ROOT, src)), src


NEXT_VERSION_LINE = "나머지 장의 심화는 다음 판에 넣어요"


def test_next_version_sentence_only_when_some_chapter_lacks_advanced():
    """모든 장에 심화가 생기면 「나머지 장은 다음 판」 문장을 지운다"""
    d = copy.deepcopy(_data())
    chapters = d["chapters"]
    assert any(not ch.get("advanced") for ch in chapters), "지금은 13장부터 심화가 없음"
    cur = _files(copy.deepcopy(d))["docs/curriculum.md"]
    assert NEXT_VERSION_LINE in cur
    donor = next(ch["advanced"] for ch in chapters if ch.get("advanced"))
    for ch in chapters:
        if not ch.get("advanced"):
            ch["advanced"] = copy.deepcopy(donor)
    cur = _files(d)["docs/curriculum.md"]
    assert NEXT_VERSION_LINE not in cur and "다음 판" not in cur.split("**심화**")[1].split("\n\n")[0]


def test_stall_section_comes_from_data():
    """v0.3 「두억이의 가게」 절: 칸·카드·의뢰·성장이 data/stall.js에서 나오고, 숫자(의뢰 15·성장 5)도 데이터를 센 값이다"""
    d = _data()
    files, n = _built()
    st = d["stall"]
    assert len(st["REQUESTS"]) == 15 and len(st["UPGRADES"]) == 5 and len(st["SLOTS"]) == 6
    sect = _section(files["docs/play.md"], "## 두억이의 가게")
    assert "의뢰 %d개" % len(st["REQUESTS"]) in sect and "성장 %d가지" % len(st["UPGRADES"]) in sect
    assert "자동화 칸 %d개" % len(st["SLOTS"]) in sect
    for s in st["SLOTS"]:
        assert "| %s | %d장 | %s |" % (s["name"], s["chapter"], s["desc"]) in sect, s["id"]
    for ch in sorted({c["chapter"] for c in st["CARDS"]}):
        cards = [c for c in st["CARDS"] if c["chapter"] == ch]
        assert re.search(r"^\| %d장 \| %d장 \|" % (ch, len(cards)), sect, re.M), ch
    for r in st["REQUESTS"]:
        assert re.search(r"^\| %d \| %s \| %d장 \|" % (int(r["id"][1:]), re.escape(r["from"]), r["need"]), sect, re.M), r["id"]
    for u in st["UPGRADES"]:
        assert "| %s | %d냥 | %s |" % (u["name"], u["price"], u["desc"]) in sect, u["id"]
    assert n["stall_requests"] == 15 and n["stall_upgrades"] == 5
    # README 「배운 걸로 놀기」 표의 가게 줄도 같은 숫자
    row = next(l for l in files["README.md"].splitlines() if "docs/play.md#두억이의-가게" in l)
    assert "의뢰 %d개" % len(st["REQUESTS"]) in row and "성장 %d가지" % len(st["UPGRADES"]) in row


def test_stall_section_follows_data_changes():
    """데이터에서 성장 하나를 빼면 숫자와 표가 따라 바뀐다(글자를 박아 둔 숫자가 아님)"""
    d = copy.deepcopy(_data())
    gone = d["stall"]["UPGRADES"].pop()
    d["stall"]["REQUESTS"].pop()
    files = _files(d)
    sect = _section(files["docs/play.md"], "## 두억이의 가게")
    assert "성장 4가지" in sect and "의뢰 14개" in sect and gone["name"] not in sect
    assert "의뢰 14개" in files["README.md"] and "14 stall requests" in files["README.en.md"]


def test_stall_version_and_commands():
    """판 표시와 가게 시험 명령"""
    files = _files()
    dev = files["docs/develop.md"]
    assert "node tests/sim/stall.js" in dev and "node tests/stall_requests.js" in dev
    assert _app_version() == "v0.5.1" and "# 두억이와 SQL! v0.5.1\n" in files["README.md"]


def test_workshop_section():
    """v0.5: 「분석 보고서 공방」 절과 보고서 표가 data/reports.js에서 나오고, 보고서를 하나 빼면 표도 따라 바뀐다"""
    files, n = _built()
    sect = _section(files["docs/play.md"], "## 분석 보고서 공방")
    assert "### 보고서 5편" in sect and "장터 안내 책자" in sect and "계절 주문 보고서" in sect
    assert "XP 5" in sect and "XP 20" in sect and "첫 보고서" in sect and "보고서 장인" in sect
    assert "| `node tests/reports.js` |" in files["docs/develop.md"] and n["badges"] == 18
    d = copy.deepcopy(_data())
    gone = d["workshop"]["REPORTS"].pop()
    s2 = _section(_files(d)["docs/play.md"], "## 분석 보고서 공방")
    assert "### 보고서 4편" in s2 and gone["title"] not in s2


def test_theme_line():
    """v0.3.4: 화면 설정(시스템 따라가기·밝게·어둡게) 한 줄과 대비 시험 명령"""
    files = _files()
    assert "- **화면**(v0.3.4): 설정 「화면」에서 시스템 따라가기·밝게·어둡게" in files["docs/play.md"]
    assert "python3 tests/contrast.py --theme dark --strict --skip-art-text" in files["docs/develop.md"]


def test_v04_advanced_and_deep_badge_line():
    """v0.4: 심화 36(1~12장)과 「깊이 파는 사람」 기준 18 → 36 줄"""
    cur = _files()["docs/curriculum.md"]
    assert "## 레슨 85개 + 심화 36개" in cur
    assert "지금은 1·2·3·4·5·6·7·8·9·10·11·12장에 있어요" in cur
    assert "「깊이 파는 사람」 배지는 지금 있는 심화 36개를 모두 끝내면 받아요" in cur


def test_develop_doc_lists_card_and_readme_tools():
    dev = _files()["docs/develop.md"]
    assert "python3 tools/readme_cards.py" in dev
    assert "README.en.md" in dev and "docs/curriculum.md" in dev and "docs/play.md" in dev
