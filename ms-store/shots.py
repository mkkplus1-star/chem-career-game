#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MS 스토어 목록용 스크린샷 3장(1920×1080) — 라이브 페이지에서 캡처.

    python3 ms-store/shots.py

뷰포트 1280×720 · device_scale_factor 1.5 → 실제 PNG 1920×1080.
빈 광고 자리표시(승인 전)만 숨기고 게임 화면은 그대로 담는다.
출력: screenshots/screenshot-0{1,2,3}-*-1920x1080.png
"""
import asyncio
import os
import pathlib

os.environ.setdefault(
    "LD_LIBRARY_PATH",
    "/workspace/tmp/pwlibs2/root/usr/lib/x86_64-linux-gnu:/workspace/tmp/pwlibs2/root/lib/x86_64-linux-gnu",
)
from playwright.async_api import async_playwright

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / 'screenshots'
RAW = HERE / 'raw'
URL = 'https://mkkplus1-star.github.io/chem-career-game/'
HIDE = '#ad-top,#ad-bottom{display:none !important;}'


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(viewport={'width': 1280, 'height': 720},
                                        device_scale_factor=1.5)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until='load')
        await pg.wait_for_timeout(1800)

        for b in await pg.query_selector_all('button'):
            if (await b.inner_text()).strip() == '입학하기':
                await b.click()
                break
        await pg.wait_for_timeout(900)
        await pg.add_style_tag(content=HIDE)
        await pg.evaluate("window.scrollTo(0,0)")
        await pg.wait_for_timeout(300)

        # 01 — 메인(HUD·스토리·행동 바)
        await pg.screenshot(path=str(OUT / 'screenshot-01-main-1920x1080.png'))

        # 02 — 화학 퀴즈 (첫 행동: 수업·전공공부)
        btn = await pg.query_selector('.act-btn')
        if btn:
            await btn.click()
            await pg.wait_for_timeout(1300)
        await pg.screenshot(path=str(OUT / 'screenshot-02-quiz-1920x1080.png'))

        # 03 — 진로 도전 구역
        await pg.evaluate("closeModal()")
        await pg.wait_for_timeout(600)
        await pg.evaluate("""() => {
            for (const x of document.querySelectorAll('h2'))
                if (x.textContent.includes('진로 도전')) {
                    window.scrollTo({top: x.getBoundingClientRect().top + window.scrollY - 210, behavior: 'instant'});
                    return;
                }
        }""")
        await pg.wait_for_timeout(700)
        await pg.screenshot(path=str(OUT / 'screenshot-03-career-1920x1080.png'))

        sw = await pg.evaluate("""async () => {
            const r = await navigator.serviceWorker.getRegistration();
            return r ? (r.active ? r.active.state : r.installing ? 'installing' : 'waiting') : 'none';
        }""")
        print('serviceWorker:', sw)
        await ctx.close()
        await browser.close()

    from PIL import Image
    for f in sorted(OUT.glob('*.png')):
        print(f.name, Image.open(f).size, f.stat().st_size)


asyncio.run(main())
