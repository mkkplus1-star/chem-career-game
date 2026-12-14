"""원스토어 스토어 스크린샷 촬영 — 《화학 전공 인생 시뮬레이션》 실행 페이지.

사용:
  python3 onestore/shoot.py [URL] [출력폴더]
기본: 라이브 /onestore/ → onestore-assets/screens/ (720×1280 PNG 4장 + raw 원본)
"""
import asyncio
import json
import os
import sys

from PIL import Image
from playwright.async_api import async_playwright

CHROME = os.environ.get("CHROME", "/workspace/.chromelibs/chrome-wrap.sh")
if not os.path.exists(CHROME):
    CHROME = None

URL = sys.argv[1] if len(sys.argv) > 1 else "https://mkkplus1-star.github.io/chem-career-game/onestore/"
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "/workspace/work/chem-career-game/onestore-assets/screens"
RAW = OUTDIR + "/raw"
os.makedirs(RAW, exist_ok=True)
os.makedirs(OUTDIR, exist_ok=True)


async def main():
    errors = []
    info = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu"])
        pg = await b.new_page(viewport={"width": 430, "height": 764}, device_scale_factor=2, locale="ko-KR")
        pg.on("pageerror", lambda e: errors.append(str(e)))
        await pg.goto(URL, wait_until="load", timeout=60000)
        await pg.wait_for_timeout(3000)

        # 시작 모달 정면(제목·문항·루트·엔딩 수치)
        try:
            await pg.screenshot(path=RAW + "/00-start.png")
        except Exception as e:
            errors.append("start: %s" % e)

        # 입학하기 → 프롤로그 닫기
        for _ in range(20):
            done = await pg.evaluate(
                """() => {
                    const root = document.getElementById('modalRoot');
                    if (!root || !root.innerHTML.trim()) return false;
                    const btns = [...root.querySelectorAll('button')];
                    const btn = btns.find(b => /새로 시작/.test(b.innerText))
                             || btns.find(b => /입학하기|계속하기/.test(b.innerText))
                             || btns.find(b => /확인|닫기/.test(b.innerText));
                    if (!btn) return false;
                    btn.click();
                    return true;
                }"""
            )
            if not done:
                break
            await pg.wait_for_timeout(450)
        await pg.wait_for_timeout(600)
        await pg.evaluate("() => window.scrollTo(0, 0)")
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=RAW + "/01-main.png")

        # 행동(수업·전공공부) → 퀴즈
        await pg.click("nav.actionbar button", timeout=6000)
        await pg.wait_for_timeout(1400)
        # 퀴즈 카드 위치로 스크롤
        await pg.evaluate(
            """() => {
                const st = document.getElementById('game-stage');
                if (st) st.scrollIntoView({block: 'center'});
            }"""
        )
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=RAW + "/02-quiz.png")

        # 정답 선택 → 결과·해설 (quiz.opts 안에서 ok:true 인 항목을 찾아 클릭)
        idx = await pg.evaluate("() => (typeof quiz !== 'undefined' && quiz && quiz.opts) ? quiz.opts.findIndex(o => o.ok) : -1")
        if idx < 0:
            idx = await pg.evaluate(
                """() => {
                    const bs = [...document.querySelectorAll('#optBox .opt-btn')];
                    return bs.findIndex(b => /true/.test(b.getAttribute('onclick') || ''));
                }"""
            )
        if idx >= 0:
            await pg.locator("#optBox .opt-btn").nth(idx).click()
            await pg.wait_for_timeout(1200)
            await pg.evaluate(
                """() => {
                    const st = document.getElementById('optBox') || document.getElementById('quizFeed');
                    if (st) st.scrollIntoView({block: 'center'});
                }"""
            )
            await pg.wait_for_timeout(400)
            await pg.screenshot(path=RAW + "/03-result.png")
            # 결과 닫기: '결과 보기' → 결과 모달의 '확인'
            try:
                await pg.click("#quizFeed button", timeout=4000)
                await pg.wait_for_timeout(900)
                await pg.evaluate(
                    """() => {
                        const root = document.getElementById('modalRoot');
                        const btn = root ? [...root.querySelectorAll('button')].find(b => /확인|닫기/.test(b.innerText)) : null;
                        if (btn) btn.click();
                    }"""
                )
                await pg.wait_for_timeout(1200)
            except Exception as e:
                errors.append("close quiz: %s" % e)
        else:
            errors.append("정답 버튼을 찾지 못했습니다")

        # 진로 도전 루트 카드 (모달을 모두 닫은 뒤 그 섹션으로 스크롤)
        try:
            for _ in range(5):
                still = await pg.evaluate(
                    """() => {
                        const root = document.getElementById('modalRoot');
                        if (!root || !root.innerHTML.trim()) return false;
                        const btn = [...root.querySelectorAll('button')].find(b => /확인|닫기|계속하기/.test(b.innerText));
                        if (btn) btn.click();
                        return true;
                    }"""
                )
                if not still:
                    break
                await pg.wait_for_timeout(700)
            await pg.evaluate(
                """() => {
                    const el = document.getElementById('routeGrid');
                    if (!el) return;
                    const y = el.getBoundingClientRect().top + window.scrollY - 340;
                    window.scrollTo(0, y);
                }"""
            )
            await pg.wait_for_timeout(800)
            scrolled = await pg.evaluate("() => ({ y: window.scrollY, top: Math.round(document.getElementById('routeGrid').getBoundingClientRect().top) })")
            await pg.screenshot(path=RAW + "/04-career.png")
        except Exception as e:
            errors.append("career: %s" % e)

        info = await pg.evaluate(
            """() => ({ age: S.age, semester: S.semester, stamina: S.stamina, money: S.money,
                        routes: document.querySelectorAll('#routeGrid > *').length,
                        title: document.title })"""
        )
        info["scroll"] = scrolled if 'scrolled' in dir() else None
        await b.close()

    made = []
    for name in ["00-start", "01-main", "02-quiz", "03-result", "04-career"]:
        src = RAW + "/" + name + ".png"
        if not os.path.exists(src):
            continue
        im = Image.open(src).convert("RGB").resize((720, 1280), Image.LANCZOS)
        out = "%s/%s-720x1280.png" % (OUTDIR, name)
        im.save(out, optimize=True)
        made.append((out, os.path.getsize(out)))
    print(json.dumps({"info": info, "errors": errors, "made": made}, ensure_ascii=False, indent=1))


asyncio.run(main())
