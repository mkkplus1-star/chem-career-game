#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""원스토어(ONE store) Web 상품용 실행 페이지 생성 — 《화학 전공 인생 시뮬레이션》.

- 원본: ../index.html (웹판 병합본. 게임 로직·문항·밸런스는 건드리지 않는다)
- 하는 일:
  1. window.__ONESTORE_BUILD__ = true 를 head 초입에 넣어 광고 어댑터가 원스토어 분기를 타게 한다.
  2. AD_CONFIG.mode 를 'onestore' 로 고정한다(웹 외부 광고 분기 진입 차단).
     지면 ID 자리는 AD_CONFIG.onestore.placements 와 one-bridge.js PLACEMENTS 에 있으며,
     비어 있으면 게임이 배너 자리와 보상 버튼을 숨기고 광고 없는 보상을 지급하지 않는다
     (AdBridge.markLimited). 2026-12-16 지면 ID 발급 후에는 PLACEMENTS 가 채워져 있다.
  3. 외부 광고(구글 애드센스) 로더·배너 렌더를 제거한다(원스토어는 인앱 광고만 허용).
  4. 원스토어 브리지(one-bridge.js) 태그를 넣고 PWA(매니페스트·서비스워커) 배선을 뺀다.
  5. canonical 을 실행 URL 로 바꾸고 assets/tailwind.js 를 함께 배치한다.
- 전면광고: 게임 본문 코드는 건드리지 않고, 이 빌드에서만 노출 시점을 후반부 나이
  마일스톤(만 50세·62세 — 만 19세 시작 → 만 65세 은퇴의 67%·93%)으로 좁힌다.
  게임 본문의 AdBridge.maybeInterstitial 은 정산(endTurn)마다 불리므로,
  래퍼가 먼저 나이를 보고 후반부 두 번만 통과시킨다(쿨다운 180초·하루 3회·
  세션 180초 보호·만 24세 미만 보호는 그대로 유지).
- 실행 URL: https://mkkplus1-star.github.io/chem-career-game/onestore/
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "index.html")
OUT_DIR = HERE

FLAG = (
    '<meta charset="utf-8" />\n'
    '    <script>window.__ONESTORE_BUILD__ = true;</script>\n'
)
BRIDGE = (
    "    <!-- 원스토어 Web 상품 전용 브리지 (원스토어 빌드에서만 로드) -->\n"
    '    <script type="module" src="./one-bridge.js"></script>\n'
)

# 전면광고 노출 시점 래퍼 — 웹판 원문(index.html)은 그대로 두고 원스토어 빌드에서만 덮어쓴다.
# 2026-12-15 사용자 결정: 전면광고가 길고 닫기 불편해 초반에 뜨면 이탈이 크다 →
#   초반·중반에는 절대 띄우지 않고 게임 후반부 두 번(만 50세·62세)만 요청한다.
#   만 19세 시작 → 만 65세 은퇴 엔딩. 50세 = 67%, 62세 = 93%.
#   게임 본문의 maybeInterstitial 은 '5년마다' 판정만 동기로 보고 나머지(쿨다운·하루 3회·
#   세션 보호·모달 겹침·지면 ID)는 그대로 지킨다 — 래퍼는 그 동기 판정 구간에서만
#   everyYears 를 1로 바꿔 '우리 마일스톤'이 시점을 정하게 한다(호출 뒤 즉시 복구).
INT_OVERLAY = (
    "    <!-- 원스토어 전면광고: 후반부 나이에서만 (빌드 전용 래퍼 · 게임 본문 무수정) -->\n"
    "    <script>\n"
    "      (function () {\n"
    "        var AD = (typeof AdBridge !== 'undefined') ? AdBridge : null;\n"
    "        if (!AD || typeof AD.maybeInterstitial !== 'function') return;\n"
    "        AD.intMilestones = [50, 62];   // 만 19세 시작 → 만 65세 은퇴. 후반부 2회(67%·93%)\n"
    "        var orig = AD.maybeInterstitial;\n"
    "        AD.maybeInterstitial = function () {\n"
    "          try {\n"
    "            var list = AD.intMilestones || [];\n"
    "            var age = Math.floor(S.age);\n"
    "            if (list.indexOf(age) < 0) return Promise.resolve(false);\n"
    "            var cfg = AD_CONFIG.interstitial || (AD_CONFIG.interstitial = {});\n"
    "            var prev = cfg.everyYears;\n"
    "            cfg.everyYears = 1;\n"
    "            var p;\n"
    "            try { p = orig.apply(AD, arguments); }\n"
    "            finally { cfg.everyYears = prev; }\n"
    "            return p;\n"
    "          } catch (e) { return Promise.resolve(false); }\n"
    "        };\n"
    "      })();\n"
    "    </script>\n"
)

# 지면 ID 발급(2026-12-16) 대응 — 모듈 브리지 로드 대기 (빌드 전용, 게임 본문 무수정).
#  one-bridge.js 는 type="module" 이라 AdBridge.init() 이 끝난 뒤에 실행된다. init 시점에
#  지면 ID 가 없다고 바로 markLimited() 를 부르면, ID 가 발급된 뒤에도 보상 버튼 3종이
#  영구히 숨는다. 그래서 원스토어 빌드에서만 0.25초×20(5초) 동안 지면 ID 를 기다린다.
WAIT_ANCHOR = "if(!onestoreHasPlacements()) markLimited(); // 지면 발급 전: 광고 없는 보상 지급 금지"
WAIT_REPLACE = "if(!onestoreHasPlacements()) waitForPlacements(20); // 원스토어 빌드: 모듈 브리지 로드 대기(지면 ID 2026-12-16 발급)"
WAIT_HELPER = (
    "  // 원스토어 빌드 전용: one-bridge.js(모듈)가 init 뒤에 로드되므로 지면 ID 를 잠깐 기다린다.\n"
    "  function waitForPlacements(left){\n"
    "    if(onestoreHasPlacements()) return;\n"
    "    if(left <= 0){ markLimited(); return; }\n"
    "    setTimeout(function(){ waitForPlacements(left-1); }, 250);\n"
    "  }\n"
)
INIT_ANCHOR = "  function init(){"

# 웹 외부 광고 로더 — 이름만 남기고 본문을 비운다(호출부는 그대로 둔다).
EXTERNAL_AD_FUNCS = {
    "loadAdSense": "원스토어 빌드: 구글 애드센스 스크립트 로드 제거",
    "renderBanner": "원스토어 빌드: 웹 배너(애드센스) 렌더 제거",
}


def strip_function_body(src, name, note):
    """`function name(...) { ... }` 의 본문을 빈 스텁으로 바꾼다. 찾지 못하면 None."""
    marker = "function %s(" % name
    i = src.find(marker)
    if i < 0:
        return None
    line_start = src.rfind("\n", 0, i) + 1
    indent = src[line_start:i]
    j = src.find("{", i)
    depth = 0
    k = j
    quote = None
    while k < len(src):
        c = src[k]
        if quote:
            if c == "\\":
                k += 2
                continue
            if c == quote:
                quote = None
            k += 1
            continue
        if c in "\"'`":
            quote = c
        elif c == "/" and src[k:k + 2] == "//":
            nl = src.find("\n", k)
            if nl < 0:
                return None
            k = nl + 1
            continue
        elif c == "/" and src[k:k + 2] == "/*":
            endc = src.find("*/", k)
            if endc < 0:
                return None
            k = endc + 2
            continue
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                break
        k += 1
    else:
        return None
    body_end = src.find("\n", k)
    if body_end < 0:
        body_end = len(src)
    stub = "%sfunction %s() { /* %s */ }" % (indent, name, note)
    return src[:line_start] + stub + src[body_end:]


def cut_block(src, begin, end, label):
    i = src.find(begin)
    if i < 0:
        sys.exit("%s 블록을 찾지 못했습니다" % label)
    line_start = src.rfind("\n", 0, i) + 1
    j = src.find(end, i)
    if j < 0:
        sys.exit("%s 블록 끝을 찾지 못했습니다" % label)
    j = src.find("\n", j) + 1
    return src[:line_start] + src[j:]


html = open(SRC, encoding="utf-8").read()

if "window.__ONESTORE_BUILD__ = true" in html:
    sys.exit("이미 생성된 파일입니다. ../index.html(웹판 원문)에서 다시 생성하세요.")
if "화학 전공 인생 시뮬레이션" not in html:
    sys.exit("원본이 화학 전공 인생 시뮬레이션 병합본이 아닙니다: %s" % SRC)

# 1) 환경 플래그 — 게임 코드보다 먼저
if html.count('<meta charset="utf-8" />\n') != 1:
    sys.exit("charset 앵커를 찾지 못했습니다")
html = html.replace('<meta charset="utf-8" />\n', FLAG, 1)

# 2) 광고 모드 고정 — 웹 분기로 새지 않게 (지면 ID 자리는 빈 값 유지)
mode_old = '  mode: "auto",'
if html.count(mode_old) != 1:
    sys.exit("AD_CONFIG.mode 앵커를 찾지 못했습니다")
html = html.replace(
    mode_old,
    '  mode: "onestore",                       // 원스토어 빌드 고정 — 웹 외부 광고 분기 차단',
    1,
)

# 3) 웹 외부 광고 로더 함수 본문 제거 (애드센스 스크립트·배너를 만들지 않는다)
for name, note in EXTERNAL_AD_FUNCS.items():
    out = strip_function_body(html, name, note)
    if out is None:
        sys.exit("%s 함수를 찾지 못했습니다" % name)
    html = out

# 4) PWA 배선 제거 (웹뷰 안에서는 매니페스트·서비스워커가 필요 없다)
html = cut_block(html, "<!-- PWA-STORE-HEAD:BEGIN", "<!-- PWA-STORE-HEAD:END", "PWA head")
html = cut_block(html, "<!-- PWA-STORE:BEGIN", "<!-- PWA-STORE:END", "PWA script")

# 5) 브리지 태그 + 전면광고 후반부 래퍼
if 'src="./one-bridge.js"' in html:
    sys.exit("one-bridge 태그가 이미 있습니다")
if html.count("</body>") != 1:
    sys.exit("</body> 앵커를 찾지 못했습니다")
html = html.replace("</body>", BRIDGE + INT_OVERLAY + "</body>", 1)

# 5-1) 지면 ID 로드 대기 — init() 의 markLimited 를 잠깐 미룬다
if html.count(WAIT_ANCHOR) != 1:
    sys.exit("markLimited 호출 앵커를 찾지 못했습니다")
if html.count(INIT_ANCHOR) != 1:
    sys.exit("init() 앵커를 찾지 못했습니다")
html = html.replace(INIT_ANCHOR, WAIT_HELPER + INIT_ANCHOR, 1)
html = html.replace(WAIT_ANCHOR, WAIT_REPLACE, 1)

# 6) canonical 은 실행 URL 로
html = html.replace(
    '<link rel="canonical" href="https://mkkplus1-star.github.io/chem-career-game/">',
    '<link rel="canonical" href="https://mkkplus1-star.github.io/chem-career-game/onestore/">',
    1,
)

# 검색 색인 제외(2026-12-20): 원스토어 Web 상품 실행 페이지는 본체 웹판과 같은 내용이라 중복 색인을 막는다.
_ROBOTS_INDEX = '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">'
if _ROBOTS_INDEX in html:
    html = html.replace(_ROBOTS_INDEX, '<meta name="robots" content="noindex,follow">', 1)
else:
    html = html.replace('</head>', '    <meta name="robots" content="noindex,follow">\n</head>', 1)

open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8").write(html)

# assets/tailwind.js 배치: 저장소 루트 assets 가 있으면 복사, 없으면 기존 onestore/assets 유지
os.makedirs(os.path.join(OUT_DIR, "assets"), exist_ok=True)
src_tw = os.path.join(HERE, "..", "assets", "tailwind.js")
dst_tw = os.path.join(OUT_DIR, "assets", "tailwind.js")
if os.path.exists(src_tw) and os.path.getsize(src_tw) > 10000:
    shutil.copy(src_tw, dst_tw)
elif not os.path.exists(dst_tw):
    print("WARN assets/tailwind.js 없음 — 저장소 루트 assets/tailwind.js 를 onestore/assets/ 에 복사하세요")

checks = [
    ("환경 플래그", "window.__ONESTORE_BUILD__ = true" in html),
    ("one-bridge 태그", 'src="./one-bridge.js"' in html),
    ("one-bridge 파일", os.path.exists(os.path.join(HERE, "one-bridge.js"))),
    ("광고 모드 고정", 'mode: "onestore"' in html),
    ("원스토어 지면 배선", "onestorePlacement" in html and "onestoreRewarded" in html),
    ("보상 수신 확인", "getRewardStatus" in html),
    ("배너·보상 숨김 정책", "function markLimited()" in html and "hideAllAdAreas" in html),
    ("지면 ID 로드 대기", "function waitForPlacements(" in html and "waitForPlacements(20)" in html),
    ("전면광고 규칙", "maybeInterstitial" in html and "everyYears: 5" in html),
    ("전면광고 후반부 래퍼", "AD.intMilestones = [50, 62];" in html and "AD.maybeInterstitial = function ()" in html),
    ("전면광고 호출 지점(정산)", "AdBridge.maybeInterstitial()" in html),
    ("애드센스 제거", "adsbygoogle" not in html and "pagead2.googlesyndication" not in html),
    ("광고 호스트 문자열 0", "googlesyndication" not in html and "daumcdn" not in html),
    ("PWA 배선 제거", "PWA-STORE" not in html and "manifest.webmanifest" not in html),
    ("canonical", "chem-career-game/onestore/" in html),
    ("새 이름", "화학 전공 인생 시뮬레이션" in html and "화학 전공 커리어 키우기" not in html),
    ("tailwind 배치", os.path.exists(dst_tw) and os.path.getsize(dst_tw) > 10000),
]
for name, ok in checks:
    print(("OK   " if ok else "FAIL ") + name)
print("index.html:", len(html), "bytes")
sys.exit(0 if all(ok for _, ok in checks) else 1)
