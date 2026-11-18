#!/usr/bin/env python3
"""배포 빌드: src/를 HTML 한 장(dist/index.html)으로 합친다 (계획 작업 10).

    python3 build.py                                   # 배포용 → dist/
    python3 build.py --update-docs-icons               # docs/img/ 아이콘 복사본도 갱신
    python3 build.py --build-id 2026-10-29a            # 빌드 표시를 넣음(내용 지문·저장본 이름이 바뀜)

쓰기 전에 out 폴더에서 빌드가 만드는 것(index.html, manifest.webmanifest, sw.js, icons/)만 지운다.

    python3 build.py --lessons-dir 다른/폴더              # 장 파일을 다른 폴더에서(시험용, 기본 data/lessons)

결과물 (out 폴더):
  index.html              CSS·앱·레슨 목록이 들어간 한 장. 외부 <script src> 없음
  lessons/chN-<지문>.json  장 하나의 레슨 전체(v0.3 작업 1). 지문 = 파일 내용 sha256 앞 8자
  reports-<지문>.json      분석 보고서 공방의 보고서 전체(v0.5, data/reports.js에서 절의 check 함수를 뺀 것)
                          장 파일에 ADVANCED(심화 레슨, v0.7)가 있으면 함께 넣고, 목록에는 그 stub을 장의 advanced 칸에
                          매일 도전 틀 TEMPLATES(v0.9)도 있으면 함께 넣고, 목록에는 장의 templates 칸에 id·개념만
  manifest.webmanifest    홈 화면 앱 설명
  sw.js                   서비스 작업자(판 번호·내용 지문을 채움)
  icons/*.png             두억이 얼굴 아이콘(tools/icon.py)
  worker.js               SQL 작업자(src/worker.js 묶음, 모듈 작업자). sql.js의 JS 부분(browser 갈래)까지 묶여 있다
  sql-wasm.wasm           sql.js 1.15.2의 SQLite(node_modules/sql.js/dist 그대로). 작업자가 받아 쓴다
  licenses.txt            묶어 넣은 꾸러미(sql.js)의 라이선스 전문 + SQLite 퍼블릭 도메인 안내

합치는 방법
- src/app.js → esbuild로 묶고 줄임(IIFE). src/lessondev.js(개발판의 data/lessons import)는 빈 모듈로 바꿔 끼워
  레슨 내용이 index.html에 들어가지 않는다. 대신 레슨 목록(window.DUEOGI_LESSON_INDEX)과 장 파일 이름표
  (window.DUEOGI_CHAPTER_FILES)를 넣고, 앱은 레슨을 열 때 장 파일을 받는다. sw.js는 설치 때 장 파일을 모두 미리 받는다.
- 보고서(v0.5)도 같다: src/reportdev.js(개발판의 data/reports.js import)를 빈 모듈로 바꾸고, 파일 이름만
  window.DUEOGI_REPORTS_FILE로 넣는다. sw.js는 REPORT_FILES를 설치 때 미리 받고 저장본 먼저로 준다.
- 장터 데이터 data/market.sql은 앱 묶음에 글자로 들어간다(loader .sql=text). 작업자 src/worker.js는 따로 묶어
  worker.js로 둔다. sql.js(UMD)도 esbuild가 이 묶음 안에 넣는다(작업 16): 실행 중 글자를 받아 new Function으로 돌리지
  않으므로 엄격한 CSP(unsafe-eval 없음)와 하위 경로(/Learning-SQL/)·서비스 작업자 저장본에서 같은 파일 하나로 돈다.
  check_worker가 묶음에 new Function·eval·importScripts가 없는지 본다. sql-wasm.wasm만 그대로 복사한다.
- sw.js: 게임 저장본(dueogi-game-<판>-<지문>)에 index.html·worker.js·장 파일 등, 실행기 저장본
  (dueogi-engine-<sql.js 판>)에 sql-wasm.wasm. 크기 상한: 첫 HTML 650KB(설계 §10).
"""
import argparse
import base64
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
MAX_RAW = 650 * 1024  # 설계 §10: 첫 HTML 650KB 이하
TARGET = ["es2022", "safari16"]

# esbuild를 JS API로 부른다(한 번에 세 묶음을 글자로 받기 위해).
NODE_BUNDLE = r"""
const [esbuildPath, argsJson] = process.argv.slice(1);
const esbuild = (await import(esbuildPath)).default;
const a = JSON.parse(argsJson);
const common = { bundle: true, minify: true, write: false, metafile: true, target: a.target, legalComments: "none", logLevel: "warning", charset: "utf8" };
// 배포판에는 개발용 레슨·보고서 import(src/lessondev.js·src/reportdev.js)를 빈 모듈로 (내용은 따로 받는 파일로 나감)
const STUBS = { lessondev: "export async function loadDevChapters() { return []; }",
  reportdev: "export async function loadDevReports() { return { REPORTS: [] }; }" };
const noDevLessons = { name: "dueogi-no-dev-lessons", setup(b) {
  b.onResolve({ filter: /(^|\/)(lessondev|reportdev)\.js$/ }, (args) => ({ path: args.path.match(/(lessondev|reportdev)\.js$/)[1], namespace: "dueogi-stub" }));
  b.onLoad({ filter: /.*/, namespace: "dueogi-stub" }, (args) => ({ contents: STUBS[args.path], loader: "js" }));
} };
const app = await esbuild.build({ ...common, entryPoints: [a.app], format: "iife", plugins: [noDevLessons],
  loader: { ".sql": "text" }, define: { "import.meta.url": "location.href" } });
// SQL 작업자: 모듈 작업자(new Worker(url, { type: "module" }))라서 esm으로
// sql.js는 package.json exports의 "browser" 갈래(dist/sql-wasm-browser.js, node 전용 require 없음)로 묶인다
const worker = await esbuild.build({ ...common, entryPoints: [a.worker], format: "esm", platform: "browser" });
const css = await esbuild.build({ ...common, entryPoints: [a.css], loader: { ".css": "css" } });
const inputs = [...Object.keys(app.metafile.inputs), ...Object.keys(css.metafile.inputs), ...Object.keys(worker.metafile.inputs)];
process.stdout.write(JSON.stringify({ app: app.outputFiles[0].text, css: css.outputFiles[0].text, worker: worker.outputFiles[0].text, inputs }));
"""

# 장 파일 나누기: data/lessons/chN.js → 레슨 목록 + lessons/chN-<지문>.json (목록·이름은 src/lessondata.js가 만듦)
NODE_LESSONS = r"""
const [dir, libUrl] = process.argv.slice(1);
const fs = await import("node:fs"); const path = await import("node:path");
const url = await import("node:url"); const crypto = await import("node:crypto");
const lib = await import(libUrl);
const names = fs.readdirSync(dir).filter((f) => /^ch[1-9]\d*\.js$/.test(f));
const mods = [];
for (const f of names) {
  const m = await import(url.pathToFileURL(path.join(dir, f)).href);
  const n = Number(f.slice(2, -3));
  const id = m.CHAPTER ? m.CHAPTER.id : (m.LESSONS && m.LESSONS[0] && m.LESSONS[0].chapter);
  if (id !== n) throw new Error(`${f}: chapter id ${id} does not match file name`);
  // 심화 레슨(v0.7): export const ADVANCED = [{ id: "N-A1", chapter: N, isAdvanced: true, ... }]. 없어도 됨
  const adv = m.ADVANCED === undefined ? [] : m.ADVANCED;
  if (!Array.isArray(adv)) throw new Error(`${f}: ADVANCED must be an array`);
  const seen = new Set(m.LESSONS.map((l) => l.id));
  for (const l of adv) {
    const lid = l && l.id;
    if (!new RegExp(`^${n}-A[1-9]$`).test(String(lid))) throw new Error(`${f}: ADVANCED lesson id ${lid} must look like ${n}-A1`);
    if (l.isAdvanced !== undefined && l.isAdvanced !== true) throw new Error(`${f}: ADVANCED lesson ${lid} has isAdvanced ${l.isAdvanced}`);
    if (l.chapter !== undefined && l.chapter !== n) throw new Error(`${f}: ADVANCED lesson ${lid} has chapter ${l.chapter}`);
    if (seen.has(lid)) throw new Error(`${f}: ADVANCED lesson id ${lid} is used twice`);
    seen.add(lid);
  }
  // 매일 도전 틀(v0.9): export const TEMPLATES = [{ id: "N-T1", … }]. 없어도 됨. 내용 검사는 tests/content.js(규칙 templates)
  const tpl = m.TEMPLATES === undefined ? [] : m.TEMPLATES;
  if (!Array.isArray(tpl)) throw new Error(`${f}: TEMPLATES must be an array`);
  const tseen = new Set();
  for (const t of tpl) {
    const tid = t && t.id;
    if (!new RegExp(`^${n}-T[1-9]\\d*$`).test(String(tid))) throw new Error(`${f}: template id ${tid} must look like ${n}-T1`);
    if (tseen.has(tid)) throw new Error(`${f}: template id ${tid} is used twice`);
    tseen.add(tid);
  }
  // ADVANCED 안에 있으면 심화다: isAdvanced를 빠뜨렸으면 채워 넣는다(앱·README가 같은 표시를 봄)
  mods.push({ n, CHAPTER: m.CHAPTER || { id: n, title: "" }, LESSONS: m.LESSONS,
    ADVANCED: adv.map((l) => (l.isAdvanced === true ? l : { ...l, isAdvanced: true })), TEMPLATES: tpl });
}
mods.sort((a, b) => a.n - b.n);
const index = lib.buildLessonIndex(mods);
const files = {}, contents = {}, tasks = [];
for (const m of mods) {
  // ADVANCED가 없는 장은 v0.6과 같은 내용(지문이 바뀌지 않아 저장본을 다시 받지 않음)
  // 틀(TEMPLATES)도 있을 때만 칸을 둔다
  const body = { CHAPTER: m.CHAPTER, LESSONS: m.LESSONS };
  if (m.ADVANCED.length) body.ADVANCED = m.ADVANCED;
  if (m.TEMPLATES.length) body.TEMPLATES = m.TEMPLATES;
  const text = JSON.stringify(body);
  const hash = crypto.createHash("sha256").update(Buffer.from(text, "utf8")).digest("hex").slice(0, 8);
  const name = lib.chapterFileName(m.n, hash);
  files[m.n] = name;
  contents[name] = text;
  for (const l of [...m.LESSONS, ...m.ADVANCED]) for (const it of l.items || []) if (it && it.task) tasks.push(it.task);
}
process.stdout.write(JSON.stringify({ index, files, contents, tasks }));
"""


# 보고서 나누기: data/reports.js → reports-<지문>.json (모양·이름은 src/reportdata.js가 정함, 내용 검사는 tests/reports.js)
NODE_REPORTS = r"""
const [dataUrl, libUrl] = process.argv.slice(1);
const crypto = await import("node:crypto");
const lib = await import(libUrl);
const { REPORTS } = await import(dataUrl);
if (!Array.isArray(REPORTS) || !REPORTS.length) throw new Error("data/reports.js: REPORTS must be a non-empty array");
const seen = new Set();
REPORTS.forEach((r, k) => {
  if (!r || r.id !== `R${k + 1}`) throw new Error(`data/reports.js: report ${k + 1} must have id R${k + 1} (got ${r && r.id})`);
  if (!Array.isArray(r.sections) || !r.sections.length) throw new Error(`data/reports.js: ${r.id} has no sections`);
  for (const s of r.sections) {
    const id = s && s.build && s.build.id;
    if (!id || seen.has(id)) throw new Error(`data/reports.js: ${r.id} section build id ${id} missing or used twice`);
    seen.add(id);
  }
});
const text = JSON.stringify(lib.stripReports(REPORTS));
const hash = crypto.createHash("sha256").update(Buffer.from(text, "utf8")).digest("hex").slice(0, 8);
const texts = REPORTS.flatMap((r) => [r.intro, r.finale, ...r.sections.flatMap((s) => [s.goal, s.say, s.conclude && s.conclude.why])]);
// 색인(첫 HTML에 넣음): 홈 카드·공방 목록·열림 판정에 쓰는 짧은 칸만(src/workshop/state.js reportIndexOf와 같은 모양)
const index = REPORTS.map((r) => ({ id: r.id, need: r.need, steps: r.sections.length, title: r.title, client: r.client, shop: r.shop }));
process.stdout.write(JSON.stringify({ name: lib.reportsFileName(hash), text, index, texts: texts.filter((t) => typeof t === "string") }));
"""


OWNED = ("index.html", "manifest.webmanifest", "sw.js", "icons", "lessons", "licenses.txt", "worker.js", "sql-wasm.js", "sql-wasm.wasm")  # sql-wasm.js: 작업 16 전 빌드가 두던 파일(지움)
SQLJS_DIST = os.path.join(ROOT, "node_modules", "sql.js", "dist")
SQLJS_FILES = ("sql-wasm.wasm",)
ENGINE_FILES = ["sql-wasm.wasm"]   # sw.js 실행기 저장본(src/offline.js ENGINE_REQUIRED와 같게)

SQLJS_AUTHORS_NOTE = ("위 「sql.js authors (see AUTHORS)」의 저작자 목록(AUTHORS)은 sql.js 저장소에 있습니다: "
                      "https://github.com/sql-js/sql.js/blob/master/AUTHORS")

# sql-wasm.wasm과 작업자 묶음의 sql.js 코드는 Emscripten으로 만든 것이라 Emscripten 실행 코드가 들어 있다.
# Emscripten은 MIT와 University of Illinois/NCSA 두 라이선스 중 고를 수 있고, 여기서는 MIT로 고지한다.
EMSCRIPTEN_NOTICE = """== Emscripten (sql.js {sqljs}의 sql-wasm.wasm과 실행 코드를 만든 컴파일러, MIT)

sql.js는 Emscripten으로 SQLite를 WebAssembly로 옮긴 것이라 Emscripten이 넣은 실행 코드가 함께 들어 있습니다.
Emscripten is available under 2 licenses, the MIT license and the University of Illinois/NCSA
Open Source License. This notice uses the MIT license.
https://github.com/emscripten-core/emscripten/blob/main/LICENSE

Copyright (c) 2010-2014 Emscripten authors, see AUTHORS file.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
Emscripten AUTHORS: https://github.com/emscripten-core/emscripten/blob/main/AUTHORS
"""

SQLITE_NOTICE = """== SQLite (sql.js {sqljs} 안의 sql-wasm.wasm)

SQLite는 저작권이 없는 퍼블릭 도메인(public domain) 프로그램입니다.
SQLite is in the public domain. "The author disclaims copyright to this source code.
In place of a legal notice, here is a blessing: May you do good and not evil. May you find
forgiveness for yourself and forgive others. May you share freely, never taking more than you give."
https://www.sqlite.org/copyright.html
"""



def bundled_packages(inputs):
    """esbuild가 실제로 묶어 넣은 node_modules 꾸러미 이름(정렬)."""
    pkgs = set()
    for p in inputs:
        m = re.search(r"(?:^|/)node_modules/((?:@[^/]+/)?[^/]+)/", p)
        if m:
            pkgs.add(m.group(1))
    return sorted(pkgs)


def third_party_notices(inputs):
    """판정 C43: 묶어 넣은 꾸러미의 라이선스 전문(실행기 안내는 작업 16)."""
    parts = ["두억이와 SQL! — 사용한 프로그램과 라이선스 (Third-party notices)", "",
             "이 앱에는 아래 공개 소프트웨어가 들어 있습니다. 각 저작권자에게 감사드립니다.", ""]
    for pkg in bundled_packages(inputs):
        d = os.path.join(ROOT, "node_modules", *pkg.split("/"))
        with open(os.path.join(d, "package.json"), encoding="utf-8") as f:
            meta = json.load(f)
        lic = next((os.path.join(d, n) for n in sorted(os.listdir(d)) if re.match(r"(?i)^licen[cs]e", n)), None)
        if not lic:
            raise SystemExit("build: no LICENSE file for bundled package " + pkg)
        with open(lic, encoding="utf-8") as f:
            body = f.read().strip()
        parts += ["== %s %s (%s)" % (pkg, meta.get("version", ""), meta.get("license", "")), "", body, ""]
        if pkg == "sql.js":
            parts += [SQLJS_AUTHORS_NOTE, ""]
        parts += [""]
    if "sql.js" in bundled_packages(inputs):
        parts += [EMSCRIPTEN_NOTICE.format(sqljs=sqljs_version()), "", SQLITE_NOTICE.format(sqljs=sqljs_version()), ""]
    return "\n".join(parts)


def sqljs_version():
    with open(os.path.join(ROOT, "node_modules", "sql.js", "package.json"), encoding="utf-8") as f:
        return json.load(f)["version"]


def check_worker(code):
    """작업자 묶음이 실행 중에 글자를 코드로 바꾸거나 바깥 스크립트를 부르지 않는지(엄격한 CSP·하위 경로·오프라인)"""
    for bad in ("new Function", "eval(", "importScripts"):
        if bad in code:
            raise SystemExit("build: worker.js contains %r (sql.js must be bundled, not loaded at run time)" % bad)

def check_output(html):
    """한 장짜리 결과에 바깥 파일을 부르는 script·stylesheet가 남지 않았는지 확인한다."""
    if re.search(r"<script\b[^>]*\ssrc\s*=", html, re.I):
        raise SystemExit("build: external <script src> left in output")
    if re.search(r"<link\b[^>]*rel\s*=\s*[\"']?stylesheet", html, re.I):
        raise SystemExit("build: <link rel=\"stylesheet\"> left in output (CSS must be inlined)")


def need_node():
    if not shutil.which("node"):
        raise SystemExit("build: `node` was not found on PATH. Install Node.js 18+ (esbuild runs through it) and retry.")
    if not os.path.exists(os.path.join(ROOT, "node_modules", "esbuild", "lib", "main.js")):
        raise SystemExit("build: node_modules/esbuild is missing. Run `npm install` first.")


REPORTS_FILE_RE = re.compile(r"^reports-[0-9a-f]{8}\.json$")   # src/reportdata.js REPORTS_FILE_RE와 같게


def clean(out):
    for name in OWNED:
        p = os.path.join(out, name)
        if os.path.isdir(p):
            shutil.rmtree(p)
        elif os.path.exists(p):
            os.remove(p)
    for name in os.listdir(out):
        if REPORTS_FILE_RE.match(name):
            os.remove(os.path.join(out, name))


def bundle():
    args = {"app": os.path.join(SRC, "app.js"), "worker": os.path.join(SRC, "worker.js"),
            "css": os.path.join(SRC, "style.css"), "target": TARGET}
    esb = os.path.join(ROOT, "node_modules", "esbuild", "lib", "main.js")
    r = subprocess.run(["node", "--input-type=module", "-e", NODE_BUNDLE, "file://" + esb, json.dumps(args)],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr)
        raise SystemExit("esbuild failed")
    if r.stderr.strip():
        sys.stderr.write(r.stderr)
    return json.loads(r.stdout)


def split_lessons(lessons_dir):
    """장 파일 나누기 결과: {index, files: {n: 이름}, contents: {이름: JSON 글자}, tasks: [문제 문장]}"""
    lib = "file://" + os.path.join(SRC, "lessondata.js")
    r = subprocess.run(["node", "--input-type=module", "-e", NODE_LESSONS, lessons_dir, lib],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr)
        raise SystemExit("build: could not read lessons from %s" % lessons_dir)
    out = json.loads(r.stdout)
    if not out["files"]:
        raise SystemExit("build: no chN.js lesson files in %s" % lessons_dir)
    return out


def split_reports(reports_file=None):
    """보고서 파일 나누기 결과: {name: reports-<지문>.json, text: JSON 글자, texts: 첫 HTML에 있으면 안 되는 글}"""
    data = reports_file or os.path.join(ROOT, "data", "reports.js")
    r = subprocess.run(["node", "--input-type=module", "-e", NODE_REPORTS, "file://" + data, "file://" + os.path.join(SRC, "reportdata.js")],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr)
        raise SystemExit("build: could not read reports from %s" % data)
    return json.loads(r.stdout)


def check_no_report_text(html, texts):
    """index.html에 보고서 글이 남지 않았는지 (보고서 파일로만 나가야 함)"""
    leaked = [t for t in texts if t and len(t) >= 12 and t in html]
    if leaked:
        raise SystemExit("build: report text leaked into index.html (e.g. %r)" % leaked[0][:60])


def check_no_lesson_text(html, tasks):
    """index.html에 문제 문장이 남지 않았는지 (장 파일로만 나가야 함)"""
    leaked = [t for t in tasks if t and t in html]
    if leaked:
        raise SystemExit("build: lesson text leaked into index.html (e.g. %r)" % leaked[0][:60])


def js_value(v):
    """<script> 안에 넣을 수 있는 JSON 값"""
    return js_string(v) if isinstance(v, str) else (
        json.dumps(v, ensure_ascii=False, separators=(",", ":"))
        .replace("</", "<\\/").replace("<!--", "<\\!--").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def app_version(src):
    m = re.search(r'export const VERSION = "([^"]+)"', src)
    if not m:
        raise SystemExit("build: VERSION not found in src/app.js")
    return m.group(1)


def js_string(s):
    """<script> 안에 안전하게 넣을 수 있는 JS 문자열 글자."""
    return (json.dumps(s, ensure_ascii=False)
            .replace("</", "<\\/").replace("<!--", "<\\!--")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def html_attr(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def inline_script(code):
    # 문자열·템플릿·정규식 안의 </script 는 <\/script 로 바꿔도 뜻이 같다.
    return re.sub(r"</(script)", r"<\\/\1", code, flags=re.I)


def replace_block(html, name, new):
    start, end = "<!-- RIA:%s -->" % name, "<!-- /RIA:%s -->" % name
    i, j = html.find(start), html.find(end)
    if i < 0 or j < 0:
        raise SystemExit("build: marker %s not found in src/index.html" % name)
    return html[:i] + new + html[j + len(end):]


# v0.3.4 밤의 장터: CSS보다 먼저 <html data-theme>·color-scheme·theme-color를 정함(열 때 밝게 번쩍이지 않게).
# 규칙은 src/theme.js와 같다(tests/unit/theme.test.js가 이 글자를 꺼내 같은 입력 표로 확인). src/index.html의
# <!-- RIA:THEME --> 자리에 이 글자가 그대로 들어가고(배포판·tools/dev.py 개발판 모두), CSP 지문 목록에도 들어간다.
# 속성 없는 <script>여야 한다(content_security_policy가 속성 붙은 인라인 스크립트를 거부). 색 값 #141C2B = 어둡게 --paper
THEME_HEAD = """<script>
(function () {
  var d = false;
  try {
    var v = localStorage.getItem("dueogi-sql.theme");
    d = v === "dark" || (v !== "light" && matchMedia("(prefers-color-scheme: dark)").matches);
  } catch (e) { try { d = matchMedia("(prefers-color-scheme: dark)").matches; } catch (e2) { d = false; } }
  var r = d ? "dark" : "light", el = document.documentElement;
  el.setAttribute("data-theme", r);
  el.style.colorScheme = r;
  var m = document.querySelector('meta[name="theme-color"]');
  if (m) m.setAttribute("content", d ? "#141C2B" : "#FBF6EA");
})();
</script>"""


def put_theme_head(html):
    if "<!-- RIA:THEME -->" not in html:
        raise SystemExit("build: marker THEME not found in src/index.html")
    return html.replace("<!-- RIA:THEME -->", THEME_HEAD, 1)


HEAD_LINKS = """<meta name="mobile-web-app-capable" content="yes">
<meta name="dueogi-version" content="{version}">{build_meta}
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">
<link rel="apple-touch-icon" sizes="180x180" href="icons/apple-touch-icon.png">
"""

CONFIG = """<script>
window.DUEOGI_VERSION = {version};
window.DUEOGI_LESSON_INDEX = {lesson_index};
window.DUEOGI_CHAPTER_FILES = {chapter_files};
window.DUEOGI_REPORTS_FILE = {reports_file};
window.DUEOGI_REPORT_INDEX = {report_index};
(function () {{
  if ("serviceWorker" in navigator && /^https?:$/.test(location.protocol)) {{
    window.addEventListener("load", function () {{
      navigator.serviceWorker.register("sw.js").catch(function (e) {{ console.warn("sw", e); }});
    }});
  }}
}})();
</script>"""


# 콘텐츠 보안 정책(v0.3.3). GitHub Pages는 응답 머리글을 못 바꾸므로 index.html의 <meta>로 건다(head 맨 앞, 어떤 script·style보다 먼저).
# - script-src: 'self' + 이 빌드의 인라인 <script> 세 개(v0.3.4 머리 화면 설정·설정·앱)의 sha256 지문. 'unsafe-inline'·'unsafe-eval' 없음
#   (sql.js는 작업자 묶음 안에 들어 있어 실행 중 글자를 코드로 바꾸지 않음 — check_worker).
#   'wasm-unsafe-eval': WebAssembly 컴파일만 허용(JS eval은 아님). 작업자는 자기 응답의 정책을 따르지만, 문서의 정책을
#   작업자에게도 적용하던 옛 사파리에서도 sql-wasm.wasm이 돌게 둔다.
# - style-src: 인라인 <style> 한 덩어리의 지문만. 화면 코드는 style 속성 대신 data-lay-*와 CSSOM을 쓴다(ui/dom.js applyLayout)
# - img-src 'self' data:(아이콘), connect-src 'self'(장 파일·wasm), worker-src 'self'(작업자·서비스 작업자), manifest-src 'self'
# - object-src·base-uri·form-action 'none'. frame-ancestors는 <meta>에서 무시되므로 넣지 않는다
def csp_hash(text):
    return "'sha256-%s'" % base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode()


def content_security_policy(html):
    scripts = re.findall(r"<script>(.*?)</script>", html, re.S)
    styles = re.findall(r"<style>(.*?)</style>", html, re.S)
    if re.search(r"<script\b(?![^>]*\ssrc=)[^>]+>", html):
        raise SystemExit("build: inline <script> with attributes is not hashed for CSP")
    if len(styles) != 1:
        raise SystemExit("build: expected one inline <style> for CSP, got %d" % len(styles))
    return "; ".join([
        "default-src 'self'",
        "script-src 'self' 'wasm-unsafe-eval' " + " ".join(csp_hash(x) for x in scripts),
        "style-src " + " ".join(csp_hash(x) for x in styles),
        "img-src 'self' data:",
        "connect-src 'self'",
        "worker-src 'self'",
        "manifest-src 'self'",
        "object-src 'none'",
        "base-uri 'none'",
        "form-action 'none'",
    ])


def add_csp(html):
    meta = '<meta http-equiv="Content-Security-Policy" content="%s">' % html_attr(content_security_policy(html))
    head = '<meta charset="utf-8">\n'
    if head not in html:
        raise SystemExit("build: <meta charset> not found for CSP")
    return html.replace(head, head + meta + "\n", 1)


def build(out, update_docs_icons=False, build_id="", lessons_dir=None):
    need_node()
    with open(os.path.join(SRC, "app.js"), encoding="utf-8") as f:
        app_src = f.read()
    version = app_version(app_src)
    split = split_lessons(lessons_dir or os.path.join(ROOT, "data", "lessons"))
    reports = split_reports()
    b = bundle()
    with open(os.path.join(SRC, "index.html"), encoding="utf-8") as f:
        html = f.read()

    html = put_theme_head(html)
    html = replace_block(html, "STYLE", "<style>" + b["css"].replace("</", "<\\/") + "</style>")
    html = html.replace("</title>\n", "</title>\n" + HEAD_LINKS.format(
        version=version, build_meta=('\n<meta name="dueogi-build" content="%s">' % html_attr(build_id)) if build_id else ""), 1)
    if 'rel="manifest"' not in html:
        raise SystemExit("build: could not insert head links after <title>")
    config = CONFIG.format(version=js_string(version), lesson_index=js_value(split["index"]), chapter_files=js_value(split["files"]),
                           reports_file=js_string(reports["name"]), report_index=js_value(reports["index"]))
    if "<!-- RIA:CONFIG -->" not in html:
        raise SystemExit("build: marker CONFIG not found in src/index.html")
    html = html.replace("<!-- RIA:CONFIG -->", config, 1)
    html = replace_block(html, "SCRIPT", "<script>" + inline_script(b["app"]) + "</script>")
    html = add_csp(html)   # 마지막에: 지문은 완성된 인라인 script·style 글자로
    check_output(html)
    check_worker(b["worker"])
    check_no_lesson_text(html, split["tasks"])
    check_no_report_text(html, reports["texts"])

    os.makedirs(out, exist_ok=True)
    clean(out)
    data = html.encode("utf-8")
    with open(os.path.join(out, "index.html"), "wb") as f:
        f.write(data)
    shutil.copy(os.path.join(ROOT, "manifest.webmanifest"), os.path.join(out, "manifest.webmanifest"))
    with open(os.path.join(out, "worker.js"), "w", encoding="utf-8") as f:
        f.write(b["worker"])
    for name in SQLJS_FILES:
        src = os.path.join(SQLJS_DIST, name)
        if not os.path.exists(src):
            raise SystemExit("build: %s is missing. Run `npm install` first." % os.path.relpath(src, ROOT))
        shutil.copy(src, os.path.join(out, name))
    os.makedirs(os.path.join(out, "lessons"))
    chapter_sizes = []
    for n, name in sorted(split["files"].items(), key=lambda kv: int(kv[0])):
        body = split["contents"][name].encode("utf-8")
        if hashlib.sha256(body).hexdigest()[:8] != re.search(r"-([0-9a-f]{8})\.json$", name).group(1):
            raise SystemExit("build: chapter file hash mismatch for " + name)
        with open(os.path.join(out, name), "wb") as f:
            f.write(body)
        chapter_sizes.append((name, len(body)))
    chapter_files = [name for name, _ in chapter_sizes]
    report_body = reports["text"].encode("utf-8")
    if hashlib.sha256(report_body).hexdigest()[:8] != re.search(r"-([0-9a-f]{8})\.json$", reports["name"]).group(1):
        raise SystemExit("build: reports file hash mismatch for " + reports["name"])
    with open(os.path.join(out, reports["name"]), "wb") as f:
        f.write(report_body)

    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import icon  # noqa: E402  (Playwright가 필요해서 쓸 때만 불러옴)
    icon.render(out, update_docs=update_docs_icons)
    with open(os.path.join(ROOT, "manifest.webmanifest"), encoding="utf-8") as f:
        manifest = json.load(f)
    icon_files = sorted({i["src"] for i in manifest["icons"]} | {"icons/apple-touch-icon.png"})
    with open(os.path.join(out, "licenses.txt"), "w", encoding="utf-8") as f:
        f.write(third_party_notices(b["inputs"]))
    game_files = ["./", "index.html", "worker.js", "manifest.webmanifest", "licenses.txt"] + icon_files

    h = hashlib.sha256(data)
    for rel in icon_files + ["worker.js", "manifest.webmanifest", "licenses.txt"]:
        with open(os.path.join(out, rel), "rb") as f:
            h.update(f.read())
    with open(os.path.join(ROOT, "sw.js"), encoding="utf-8") as f:
        sw = f.read()
    sw = (sw.replace("__DUEOGI_VERSION__", version).replace("__DUEOGI_HASH__", h.hexdigest()[:10])
            .replace("__DUEOGI_GAME_FILES__", json.dumps(game_files))
            .replace("__DUEOGI_SQLJS_VERSION__", sqljs_version())
            .replace("__DUEOGI_ENGINE_FILES__", json.dumps(ENGINE_FILES))
            .replace("__DUEOGI_ENGINE_BYTES__", str(os.path.getsize(os.path.join(out, "sql-wasm.wasm"))))
            .replace("__DUEOGI_CHAPTER_FILES__", json.dumps(chapter_files))
            .replace("__DUEOGI_REPORT_FILES__", json.dumps([reports["name"]])))
    if "__DUEOGI_" in sw:
        raise SystemExit("build: placeholder left in sw.js")
    with open(os.path.join(out, "sw.js"), "w", encoding="utf-8") as f:
        f.write(sw)

    raw, gz = len(data), len(gzip.compress(data, 9))
    print("dist: %s" % os.path.relpath(out, ROOT))
    print("version %s" % version)
    print("app.js %.1f KB, css %.1f KB, worker.js %.1f KB" % (len(b["app"].encode()) / 1024, len(b["css"].encode()) / 1024, len(b["worker"].encode()) / 1024))
    print("sql.js: %s" % ", ".join("%s %.1f KB" % (n, os.path.getsize(os.path.join(out, n)) / 1024) for n in SQLJS_FILES))
    print("sw cache %s, %s" % (re.search(r'GAME_CACHE = "([^"]+)"', sw).group(1), re.search(r'ENGINE_CACHE = "([^"]+)"', sw).group(1)))
    print("index.html raw %.1f KB (limit %d KB), gzip %.1f KB" % (raw / 1024, MAX_RAW // 1024, gz / 1024))
    print("lessons: %d chapter files, %.1f KB total" % (len(chapter_sizes), sum(sz for _, sz in chapter_sizes) / 1024))
    for name, sz in chapter_sizes:
        print("  %s %.1f KB" % (name, sz / 1024))
    print("reports: %s %.1f KB" % (reports["name"], len(report_body) / 1024))
    if raw > MAX_RAW:
        raise SystemExit("build: index.html is over %d KB" % (MAX_RAW // 1024))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"))
    ap.add_argument("--update-docs-icons", action="store_true", help="docs/img/ 아이콘 복사본도 갱신")
    ap.add_argument("--build-id", default="", help="빌드 표시(meta dueogi-build). 바꾸면 게임 저장본 이름도 바뀜")
    ap.add_argument("--lessons-dir", default=None, help="장 파일(chN.js) 폴더. 기본 data/lessons (시험용)")
    a = ap.parse_args()
    build(os.path.abspath(a.out), update_docs_icons=a.update_docs_icons,
          build_id=a.build_id, lessons_dir=os.path.abspath(a.lessons_dir) if a.lessons_dir else None)


if __name__ == "__main__":
    main()
