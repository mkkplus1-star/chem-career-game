"""원스토어 빌드 검증 — 로컬/라이브 공용 (《화학 전공 인생 시뮬레이션》).

확인 항목
 1) __ONESTORE_BUILD__ 플래그 · one-bridge(모듈) 로드 · 원스토어 광고 지면 ID(2026-12-16 발급값과 일치)
 2) 상·하단 배너 자리 숨김, 지면 발급 후 리워드 3버튼 노출(markLimited 해제), 환경 배지 문구
 3) 외부 광고(애드센스·애드핏) 네트워크 요청 0건, 콘솔 에러·pageerror 0건
 4) 게임 진행(행동 1회) 확인
 5) 가짜 브리지 보상 흐름 — 완시청 즉시 지급 · 중도 이탈 거부 · 지면 없으면 요청 안 함
 6) 전면광고 규칙 — 초반 보호(만 24세 미만·세션 180초) · 후반부 마일스톤(만 50·62세)만 호출 ·
    180초 쿨다운 · 하루 3회 · 지면/SDK 없으면 패스 · 웹 모드 미노출
사용: python3 onestore/check_build.py <URL> <출력PNG접두>
"""
import asyncio
import json
import os
import re
import sys
from urllib.parse import urlparse

from playwright.async_api import async_playwright

CHROME = os.environ.get("CHROME", "/workspace/.chromelibs/chrome-wrap.sh")
LAUNCH = {"args": ["--no-sandbox", "--disable-gpu"]}
if not os.path.exists(CHROME):
    CHROME = None

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8765/onestore/"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/workspace/work/chem-career-game/onestore/check"

AD_HOSTS = re.compile(
    r"(googlesyndication|doubleclick|googleadservices|pagead2|adsbygoogle|daumcdn|adfit)", re.I
)


async def main():
    console, errors, ad_requests, hosts = [], [], [], set()

    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME, **LAUNCH)
        page = await browser.new_page(viewport={"width": 430, "height": 932}, locale="ko-KR")

        page.on("console", lambda m: console.append(f"{m.type}: {m.text}"))
        page.on("pageerror", lambda e: errors.append(str(e)))

        def on_request(req):
            hosts.add(urlparse(req.url).netloc)
            if AD_HOSTS.search(req.url):
                ad_requests.append(req.url)

        page.on("request", on_request)

        await page.goto(URL, wait_until="load", timeout=60000)
        await page.wait_for_timeout(4000)

        # 첫 방문 모달 → 입학하기, 이어하기 저장본 → 새로 시작, 프롤로그 스토리 → 계속하기 순으로 닫는다
        closed_new = False
        for _ in range(25):
            done = await page.evaluate(
                """() => {
                    const root = document.getElementById('modalRoot');
                    if (!root || !root.innerHTML.trim()) return false;
                    const btns = [...root.querySelectorAll('button')];
                    const btn = btns.find(b => /새로 시작/.test(b.innerText))
                             || btns.find(b => /입학하기|계속하기/.test(b.innerText))
                             || btns.find(b => /확인|닫기|계속/.test(b.innerText));
                    if (!btn) return false;
                    btn.click();
                    return true;
                }"""
            )
            if not done:
                break
            closed_new = True
            await page.wait_for_timeout(500)
        modal_clear = await page.evaluate("() => !document.getElementById('modalRoot').innerHTML.trim()")

        boot = await page.evaluate(
            """() => {
                const vis = (el) => { if (!el) return null; const s = getComputedStyle(el); if (s.display === 'none' || s.visibility === 'hidden') return false; return el.getClientRects().length > 0; };
                const ads = window.__ONESTORE_ADS__ || null;
                const btns = [...document.querySelectorAll('.ad-reward-btn')].map(b => ({ text: b.innerText.split('\\n')[0], visible: vis(b) }));
                const bar = document.getElementById('adRewardBar');
                return {
                    title: document.title,
                    buildFlag: !!window.__ONESTORE_BUILD__,
                    bridgeScript: !!document.querySelector('script[src="./one-bridge.js"]'),
                    bridge: ads ? { placements: ads.placements, methods: ['isSupported','showRewarded','showInterstitial','getRewardStatus'].filter(k => typeof ads[k] === 'function') } : null,
                    adTopVisible: vis(document.getElementById('ad-top')),
                    adBottomVisible: vis(document.getElementById('ad-bottom')),
                    rewardBarVisible: vis(bar),
                    adButtons: btns,
                    adButtonsHidden: btns.length === 3 && btns.every(b => b.visible === false),
                    note: (document.getElementById('adRewardNote') || {}).textContent || null,
                    noteShown: /광고 지면을 준비하고 있습니다/.test((document.getElementById('adRewardNote') || {}).textContent || ''),
                    badge: (document.getElementById('adEnvBadge') || {}).textContent || null,
                    limited: !!(AdBridge && AdBridge.isLimited && AdBridge.isLimited()),
                    onestoreMode: (window.AD_CONFIG || {}).mode || (typeof AD_CONFIG !== 'undefined' ? AD_CONFIG.mode : null),
                    interstitialCfg: (typeof AD_CONFIG !== 'undefined' ? AD_CONFIG.interstitial : null),
                    state: (typeof S !== 'undefined') ? { age: S.age, semester: S.semester, stamina: S.stamina, money: S.money, phase: S.phase } : null,
                    qCount: (document.getElementById('qCount') || {}).textContent || null,
                    eCount: (document.getElementById('eCount') || {}).textContent || null,
                    adStringsInDom: (document.documentElement.innerHTML.match(/adsbygoogle|pagead2\\.googlesyndication|daumcdn/g) || []).length,
                };
            }"""
        )
        await page.screenshot(path=OUT + "-boot.png")
        await page.screenshot(path=OUT + "-boot-full.png", full_page=True)

        # ---------- 가짜 브리지: 보상 흐름 ----------
        flow = {}
        try:
            flow = await page.evaluate(
                """async () => {
                    const real = window.__ONESTORE_ADS__;
                    const mk = (opt) => {
                        opt = opt || {};
                        return {
                            placements: opt.placements || { stamina: 'TEST-REW', stress: 'TEST-REW', money: 'TEST-REW', interstitial: 'TEST-INT' },
                            isSupported: () => opt.supported === false ? false : true,
                            showRewarded: async () => ({ status: opt.rewarded === false ? 'dismissed' : 'rewarded', reason: opt.rewarded === false ? 'user_canceled' : '' }),
                            showInterstitial: async () => ({ status: 'shown' }),
                            getRewardStatus: async () => ({ status: 'pending' })
                        };
                    };
                    const out = {};
                    try {
                        const before = S.stamina;
                        window.__ONESTORE_ADS__ = mk();
                        const t0 = Date.now();
                        out.rewarded = await AdBridge.showRewarded('stamina');
                        out.ms = Date.now() - t0;
                        window.__ONESTORE_ADS__ = mk({ rewarded: false });
                        out.dismissed = await AdBridge.showRewarded('stress');
                        window.__ONESTORE_ADS__ = mk({ placements: { stamina: '', stress: '', money: '', interstitial: '' } });
                        out.noPlacement = await AdBridge.showRewarded('stamina');
                        window.__ONESTORE_ADS__ = real;
                        out.staminaUnchanged = S.stamina === before;
                    } catch (e) { out.error = String(e); }
                    window.__ONESTORE_ADS__ = real;
                    return out;
                }"""
            )
        except Exception as e:
            flow = {"error": str(e)}

        # ---------- 전면광고 규칙 ----------
        ad = {}
        try:
            ad = await page.evaluate(
                """async () => {
      const real = window.__ONESTORE_ADS__;
      const realNow = Date.now;
      const calls = [];
      let shift = 0;                       // 쿨다운을 건너뛰기 위한 테스트용 시간 이동
      Date.now = () => realNow() + shift;
      const mk = (opt) => {
        opt = opt || {};
        return {
          placements: Object.assign({ stamina: 'TEST-REW', stress: 'TEST-REW', money: 'TEST-REW', interstitial: 'TEST-INT' }, opt.placements || {}),
          isSupported: () => opt.supported === false ? false : true,
          showRewarded: async () => ({ status: 'rewarded' }),
          showInterstitial: (o) => { calls.push({ age: Math.floor(S.age), placementId: o && o.placementId }); return Promise.resolve({ status: 'shown' }); },
          getRewardStatus: async () => ({ status: 'pending' })
        };
      };
      const resetUsage = () => { adUsage = { date: adToday(), counts: { stamina:0, stress:0, money:0 }, lastAt: { stamina:0, stress:0, money:0 }, interstitial: { count:0, lastAt:0, lastAge:0 } }; };
      const adToday = () => { const d = new Date(); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); };
      const saved = { age: S.age, gameOver: S.gameOver, modal: document.getElementById('modalRoot').innerHTML,
                      milestones: (AdBridge.intMilestones || []).slice(), everyYears: AD_CONFIG.interstitial.everyYears };
      const out = { phase: {} };
      try {
        document.getElementById('modalRoot').innerHTML = '';
        S.gameOver = false;
        window.__ONESTORE_ADS__ = mk();
        // A) 세션 180초 보호 — 세션 시작 직후에는 후반부 나이여도 호출 없음
        S.age = 50; resetUsage();
        out.phase.sessionProtected = await AdBridge.maybeInterstitial();
        out.phase.afterSession = calls.length;
        shift = 200000;   // 세션 보호 통과(테스트에서만)
        // B) 만 24세 미만 보호
        S.age = 20; resetUsage();
        out.phase.ageProtected = await AdBridge.maybeInterstitial();
        // C) 마일스톤 아닌 나이(전반·중반)는 부르지 않는다
        S.age = 25; resetUsage();
        out.phase.age25 = await AdBridge.maybeInterstitial();
        S.age = 45; resetUsage();
        out.phase.age45 = await AdBridge.maybeInterstitial();
        S.age = 55; resetUsage();
        out.phase.age55 = await AdBridge.maybeInterstitial();
        out.phase.afterNotMilestone = calls.length;
        // D) 전체 나이 스윗 — 만 19~64세 중 50·62세에서만 호출된다
        const hits = [];
        for (let a = 19; a <= 64; a++) {
          S.age = a; resetUsage(); shift += 200000;
          const n = calls.length;
          await AdBridge.maybeInterstitial();
          if (calls.length === n + 1) hits.push(a);
        }
        out.phase.hits = hits;
        out.phase.total = hits.length;
        out.phase.earlyCalls = hits.filter(a => a < 50).length;
        out.phase.midCalls = hits.filter(a => a > 50 && a !== 62).length;
        out.phase.first = calls[0] || null;
        // E) 같은 나이 중복 방지
        S.age = 62; adUsage.interstitial = { count: 1, lastAt: Date.now() - 200000, lastAge: 62 };
        out.phase.sameAge = await AdBridge.maybeInterstitial();
        // F) 180초 쿨다운 — 179초는 막히고 181초에 풀린다
        S.age = 62; adUsage.interstitial = { count: 1, lastAt: Date.now() - 179000, lastAge: 50 };
        const b1 = calls.length;
        out.phase.cooldownBlocked = await AdBridge.maybeInterstitial();
        out.phase.afterCooldown = calls.length - b1;
        adUsage.interstitial = { count: 1, lastAt: Date.now() - 181000, lastAge: 50 };
        out.phase.age62 = await AdBridge.maybeInterstitial();
        out.phase.after62 = calls.length - b1;
        // G) 하루 3회 상한 — 3번째는 허용, 4번째는 차단 (테스트용 나이 추가)
        AdBridge.intMilestones.push(63, 64);
        S.age = 63; adUsage.interstitial = { count: 2, lastAt: Date.now() - 200000, lastAge: 62 };
        const b2 = calls.length;
        out.phase.thirdOk = await AdBridge.maybeInterstitial();
        S.age = 64; adUsage.interstitial = { count: 3, lastAt: Date.now() - 200000, lastAge: 63 };
        out.phase.capped = await AdBridge.maybeInterstitial();
        out.phase.afterCap = calls.length - b2;
        // H) 지면 없음 / SDK 미지원 / 이벤트 모달 열림 → 호출 없음
        const b3 = calls.length;
        S.age = 50; resetUsage();
        window.__ONESTORE_ADS__ = mk({ placements: { interstitial: '' } });
        out.phase.noPlacement = await AdBridge.maybeInterstitial();
        window.__ONESTORE_ADS__ = mk({ supported: false });
        out.phase.unsupported = await AdBridge.maybeInterstitial();
        window.__ONESTORE_ADS__ = mk();
        document.getElementById('modalRoot').innerHTML = '<div class="modal-bg">이벤트</div>';
        out.phase.modalOpen = await AdBridge.maybeInterstitial();
        document.getElementById('modalRoot').innerHTML = '';
        out.phase.afterGuards = calls.length - b3;
        // I) 웹 모드에서는 호출하지 않는다
        const mode = AD_CONFIG.mode;
        AD_CONFIG.mode = 'web'; resetUsage();
        out.phase.webMode = await AdBridge.maybeInterstitial();
        AD_CONFIG.mode = mode;
        out.phase.everyYears = AD_CONFIG.interstitial.everyYears;
      } catch (e) { out.error = String(e); }
      Date.now = realNow;
      S.age = saved.age; S.gameOver = saved.gameOver;
      document.getElementById('modalRoot').innerHTML = saved.modal;
      AdBridge.intMilestones = saved.milestones; AD_CONFIG.interstitial.everyYears = saved.everyYears;
      window.__ONESTORE_ADS__ = real;
      out.calls = calls.length;
      return out;
                }"""
            )
        except Exception as e:
            ad = {"error": str(e)}

        # ---------- 게임 진행: 행동 1회 ----------
        played = {}
        try:
            played = await page.evaluate(
                """() => {
                    const btns = [...document.querySelectorAll('nav.actionbar button')];
                    return { actionButtons: btns.map(b => b.innerText.split('\\n')[0]).slice(0, 10), modalClear: !document.getElementById('modalRoot').innerHTML.trim(),
                             count: btns.length, stageLen: (document.getElementById('game-stage') || document.body).innerText.length };
                }"""
            )
            btn = page.locator("nav.actionbar button").first
            await btn.click(timeout=5000)
            await page.wait_for_timeout(1200)
            played["after"] = await page.evaluate(
                """() => ({ age: S.age, semester: S.semester, stamina: S.stamina,
                            logLines: (document.getElementById('game-stage') || document.body).innerText.slice(-160) })"""
            )
            await page.screenshot(path=OUT + "-play.png")
        except Exception as e:
            played["error"] = str(e)

        # ---------- 보상 버튼 force 표시(지면 발급 후 UI) 확인 ----------
        ui = {}
        try:
            ui = await page.evaluate(
                """() => {
                    const vis = (el) => { if (!el) return null; const s = getComputedStyle(el); if (s.display === 'none' || s.visibility === 'hidden') return false; return el.getClientRects().length > 0; };
                    // 지면이 발급된 상황을 흉내: AD_CONFIG.onestore.placements 주입 + markLimited 해제
                    const real = window.__ONESTORE_ADS__;
                    const saved = JSON.parse(JSON.stringify(AD_CONFIG.onestore.placements));
                    Object.assign(AD_CONFIG.onestore.placements, { stamina: 'TEST-REW', stress: 'TEST-REW', money: 'TEST-REW', interstitial: 'TEST-INT' });
                    const bar = document.getElementById('adRewardBar');
                    bar.style.display = '';
                    const out = {
                      barVisible: vis(bar),
                      buttons: [...document.querySelectorAll('.ad-reward-btn')].map(b => ({ id: b.id, text: b.innerText.replace(/\\s+/g,' ').trim() }))
                    };
                    bar.style.display = 'none';
                    AD_CONFIG.onestore.placements = saved;
                    window.__ONESTORE_ADS__ = real;
                    return out;
                }"""
            )
            await page.screenshot(path=OUT + "-rewardbar.png")
        except Exception as e:
            ui = {"error": str(e)}

        await browser.close()

    # 기대 지면 ID — ONEconsole > 앱 수익화 > 인앱 광고 (2026-12-16 발급)
    WANT = {"stamina": "xHWMG-V7NM-WE4T-8CRG", "stress": "xHWMG-V7NM-WE4T-8CRG",
            "money": "xHWMG-V7NM-WE4T-8CRG", "interstitial": "x96M2-XCVN-6FSJ-EWLW"}
    # one-bridge.js 파일 값과 페이지 주입값이 같은지 함께 본다(빌드 누락 조기 발견)
    try:
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "one-bridge.js"), encoding="utf-8").read()
        FILE = {k: (re.search(r'%s:\s*"([^"]*)"' % k, src) or [None, None])[1] for k in WANT}
    except Exception:
        FILE = {}
    boot_pl = (boot.get("bridge") or {}).get("placements") or {}
    ph = (ad or {}).get("phase", {}) or {}
    checks = [
        ("원스토어 빌드 플래그", boot.get("buildFlag") is True),
        ("one-bridge 로드", boot.get("bridgeScript") is True),
        ("지면 ID 4종 발급·주입", boot_pl == WANT, boot_pl),
        ("one-bridge.js 파일 = 기대 ID", FILE == WANT, FILE),
        ("브리지 메서드 4종", (boot.get("bridge") or {}).get("methods") == ["isSupported", "showRewarded", "showInterstitial", "getRewardStatus"]),
        ("광고 모드 onestore 고정", boot.get("onestoreMode") == "onestore", boot.get("onestoreMode")),
        ("배너 자리 숨김", boot.get("adTopVisible") is False and boot.get("adBottomVisible") is False),
        ("리워드 3버튼 노출", boot.get("adButtonsHidden") is False and len(boot.get("adButtons") or []) == 3, [(b.get("text"), b.get("visible")) for b in (boot.get("adButtons") or [])]),
        ("보상 바 표시", boot.get("rewardBarVisible") is True),
        ("대기 안내 문구 없음", boot.get("noteShown") is False, boot.get("note")),
        ("배지 문구(원스토어 · 리워드 광고)", boot.get("badge") == "원스토어 · 리워드 광고", boot.get("badge")),
        ("markLimited 해제", boot.get("limited") is False),
        ("외부 광고 문자열 0건", boot.get("adStringsInDom") == 0, boot.get("adStringsInDom")),
        ("외부 광고 요청 0건", len(ad_requests) == 0, ad_requests),
        ("콘솔 에러 0건", len([c for c in console if c.startswith("error")]) == 0, [c for c in console if c.startswith("error")][:3]),
        ("페이지 예외 0건", len(errors) == 0, errors[:3]),
        ("광고 SDK 호스트 접속(h5sdk.onestore.net)", "h5sdk.onestore.net" in hosts, sorted(h for h in hosts if h)),
        ("시작 모달·프롤로그 닫힘", modal_clear is True),
        ("게임 진행(행동 버튼 동작)", bool((played or {}).get("count")) and (played or {}).get("modalClear") is True and "error" not in (played or {}), (played or {}).get("error")),
        ("가짜 브리지: 완시청 즉시 지급", (flow.get("rewarded") or {}).get("ok") is True, flow.get("rewarded")),
        ("가짜 브리지: 지연 없이 지급(<3s)", ((flow.get("ms") or 99999) < 3000), flow.get("ms")),
        ("가짜 브리지: 중도 이탈 거부", (flow.get("dismissed") or {}).get("ok") is False, flow.get("dismissed")),
        ("가짜 브리지: 지면 없으면 요청 안 함", (flow.get("noPlacement") or {}).get("reason") == "no-placement", flow.get("noPlacement")),
        ("전면: 세션 180초 보호", ph.get("sessionProtected") is False and ph.get("afterSession") == 0, {"r": ph.get("sessionProtected"), "n": ph.get("afterSession")}),
        ("전면: 만 24세 미만 보호", ph.get("ageProtected") is False),
        ("전면: 초반·중반 나이(25·45·55세) 미호출", ph.get("age25") is False and ph.get("age45") is False
         and ph.get("age55") is False and ph.get("afterNotMilestone") == 0,
         {"25": ph.get("age25"), "45": ph.get("age45"), "55": ph.get("age55"), "calls": ph.get("afterNotMilestone")}),
        ("전면: 만 19~64세 스윗 — 호출은 50·62세 2회뿐", ph.get("hits") == [50, 62] and ph.get("total") == 2,
         {"hits": ph.get("hits"), "n": ph.get("total")}),
        ("전면: 지면 ID = TEST-INT", (ph.get("first") or {}).get("placementId") == "TEST-INT", ph.get("first")),
        ("전면: 같은 나이 중복 방지", ph.get("sameAge") is False),
        ("전면: 180초 쿨다운 차단(179초)", ph.get("cooldownBlocked") is False and ph.get("afterCooldown") == 0,
         {"r": ph.get("cooldownBlocked"), "n": ph.get("afterCooldown")}),
        ("전면: 쿨다운 경과 후 만 62세 노출", ph.get("age62") is True and ph.get("after62") == 1,
         {"r": ph.get("age62"), "n": ph.get("after62")}),
        ("전면: 하루 3회 상한(3번째 허용·4번째 차단)", ph.get("thirdOk") is True and ph.get("capped") is False
         and ph.get("afterCap") == 1,
         {"thirdOk": ph.get("thirdOk"), "capped": ph.get("capped"), "n": ph.get("afterCap")}),
        ("전면: 지면 없음/SDK 미지원/모달 열림 → 미호출", ph.get("noPlacement") is False and ph.get("unsupported") is False
         and ph.get("modalOpen") is False and ph.get("afterGuards") == 0,
         {"noPlacement": ph.get("noPlacement"), "unsupported": ph.get("unsupported"), "modal": ph.get("modalOpen"), "n": ph.get("afterGuards")}),
        ("전면: 웹 모드 미노출", ph.get("webMode") is False),
        ("전면: 래퍼가 게임 본문 5년 주기를 되돌린다", ph.get("everyYears") == 5, ph.get("everyYears")),
        ("지면 발급 시 리워드 버튼 3종 표시", (ui or {}).get("barVisible") is True and len((ui or {}).get("buttons") or []) == 3, ui),
    ]
    for c in checks:
        print(("OK   " if c[1] else "FAIL ") + c[0] + ((" — " + str(c[2])) if len(c) > 2 else ""))
    passed = sum(1 for c in checks if c[1])
    print("\n결과: %d / %d 통과" % (passed, len(checks)))

    result = {
        "url": URL,
        "boot": boot,
        "flow": flow,
        "interstitial": ad,
        "rewardbar": ui,
        "play": played,
        "pageerrors": errors,
        "console_error_count": len([c for c in console if c.startswith("error")]),
        "console_tail": console[-10:],
        "ad_requests": ad_requests,
        "request_hosts": sorted(h for h in hosts if h),
        "checks": [{"name": c[0], "ok": c[1]} for c in checks],
        "screenshots": [OUT + "-boot.png", OUT + "-boot-full.png", OUT + "-play.png", OUT + "-rewardbar.png"],
    }
    print(json.dumps(result, ensure_ascii=False, indent=1))
    with open(OUT + ".json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    sys.exit(0 if passed == len(checks) else 1)


asyncio.run(main())
