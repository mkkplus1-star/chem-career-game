# 《화학 전공 인생 시뮬레이션》 원스토어(ONE store) Web 상품 등록 — 진행 현황

최종 갱신 2026-12-15 08:55 (KST) · 담당: 핸드오프 `🇰🇷-화학-전공-인생-시뮬레이션-원스토어-등록`

## 1. 결과 요약

| 단계 | 상태 |
| --- | --- |
| 실행 페이지 | **배포 완료** — `https://mkkplus1-star.github.io/chem-career-game/onestore/` (HTTP 200, 359,375B, `<title>화학 전공 인생 시뮬레이션`, 커밋 `1564218`) |
| URL 유효성 | **통과 — 등록 가능** (게임 문서 로드·SDK v1.2.0·SDK 초기화·로딩 100%·게임 실행·오리진 검증·브리지 응답 전부 성공) |
| 상품 등록 | **완료** — PID **`0001015064`** · **Web AID `OH01015064`** · 정식 출시 · AI 게임 `예`(Gemini) · 카테고리 시뮬레이션 · 외부결제 사용안함 · Crypto 미적용 |
| 기본정보 | 실행 URL(위) · 유효성 검사 완료(버튼 비활성) · 화면 방향 **세로** · 광고 적용 **예** |
| 판매정보 | 상품제목 `화학 전공 인생 시뮬레이션`(14/50) · 한줄설명 **63자**(100 한도) · 상품설명 **980자**(3,000 한도, 줄바꿈 12개) · 그래픽 1024×578 · 아이콘 512² · 스크린샷 **5장**(720×1280) · 키워드 **10개** · 판매자명 **데일리심 랩** · mkkplus1@gmail.com · 010-6485-2527 · 공식사이트 |
| 배포정보 | 대한민국 |
| 공통정보 | 정보 수집·공유 **예** — 앱 활동(분석)·기기 또는 기타 ID(분석), 나머지 유형 **아니오** · 국외 이전 **미국** · 확률형 아이템 **미포함** |
| 연령등급 | **인증 완료** — MS 스토어 IARC Global Rating ID `d4c50c7c-7700-8ddd-85d0-3fd77c8d8ac0` (2026-12-11 자) → **GRAC 전체이용가** (ESRB E, IARC 3+, ClassInd L, DJSC 전체이용가) |
| 판매 상태 | **등록중** — 검증상태 `-` (검증 요청 전). 상품현황 목록 2026.12.15 갱신 |
| 인앱 광고 지면 | **미신청(남은 일)** — `수익화 > 인앱 광고`에서 리워드·전면 지면 신청 필요. `one-bridge.js` PLACEMENTS는 빈 값이라 지금은 보상 버튼이 숨고 전면광고가 나가지 않는다 |

상태 흐름: `등록중` → (검증요청) `검증중` → `판매대기` → (상태 버튼) `판매중`.

## 2. 이번에 한 일 (2026-12-15 08:26~08:55)

1. **저장소 최신화** — `work/chem-career-game`을 원격 `1564218`("화학 전공 인생 시뮬레이션 출시: 최신본(522문항·서사·일일 보상·연애·자산 등급) 배포 + 원스토어 빌드 구성")로 fast-forward. 로컬 미커밋 변경 없음.
2. **빌드 재현성 확인** — `../index.html` + `onestore/build.py`로 임시 디렉터리에 다시 빌드해 커밋된 `onestore/index.html`과 **바이트 단위 동일**(diff 0줄). `build.py` 자체 점검 14항목 OK(플래그·브리지 태그·모드 고정·지면 배선·보상 수신·숨김 정책·전면 규칙·애드센스 제거·PWA 제거·canonical·새 이름·tailwind).
3. **브라우저 검증 스크립트 신규 작성** — `onestore/check_build.py`(로컬·라이브 공용). **32/32 통과**(로컬 `127.0.0.1:8766`, 라이브 GitHub Pages):
   - 빌드 플래그·one-bridge 로드·지면 ID 4종 공백·모드 onestore·배너 자리 숨김·지면 발급 전 리워드 3버튼 숨김 + "지면 준비 중" 안내·배지 `원스토어 · 광고 준비 중`·`isLimited` true
   - 애드센스/애드핏 문자열 0·외부 광고 요청 0·콘솔 에러 0·pageerror 0·`h5sdk.onestore.net` 로드·시작 모달·프롤로그 닫고 행동 1회 진행
   - 가짜 브리지: 완시청 즉시 지급(`{ok:true, reason:'rewarded'}` 7ms)·중도 이탈 거부·지면 없으면 `no-placement`
   - 전면: 세션 180초 보호·만 24세 미만 보호·27세 미호출·**만 25세 1회 호출**·같은 나이 중복 차단·179초 쿨다운 차단·181초 후 만 30세 노출·하루 3회 상한(4번째 차단)·지면 없음/SDK 미지원/모달 열림 미호출·웹 모드 미노출
   - 지면이 발급된 상황을 흉내 내면 리워드 버튼 3종(체력 +25·스트레스 −15·연구·생활비 +150만원)이 정상 노출
4. **판매 자산 생성** — `onestore-assets/make_assets.py`(아이콘 512·그래픽 1024×578), `onestore/shoot.py`(라이브 빌드를 430×764로 띄워 720×1280 촬영).
5. **ONEconsole 등록** — `신규 상품 등록` → 정식 상품 → AI 게임 `예` → OS Web → 상품제목 `화학 전공 인생 시뮬레이션` → 기본 언어 한국어 → **PID `0001015064` 발급**.
   - 기본정보: 실행 URL 입력 → `유효성 검사`(새 탭 `m.onestore.co.kr/.../webgame/verify` → `통과 — 등록 가능`) → 광고 적용 `예` → 화면 방향 `세로` → 저장.
   - 판매정보: 상품제목·한줄설명·상품설명·그래픽·아이콘·스크린샷 5장·키워드 10개·판매자 정보 입력 → 저장. 새로고침 후 값 유지 확인(상품설명 980자·줄바꿈 12개, 한줄설명 63자, 키워드 10개, 판매자명 `데일리심 랩`).
   - 배포정보: 대한민국 체크 → 저장 (`배포 국가/지역 설정을 완료하였습니다.`).
   - 공통정보: 카테고리 `시뮬레이션`·AI Tool `Gemini`·지식재산권 `아니오`·정보 수집·공유 `예`(앱 활동 `앱 상호작용`+목적 `분석`, 기기 또는 기타 ID+목적 `분석`, 나머지 유형 `아니오`)·국외 이전 `예`(앱 활동·기기 또는 기타 ID → **미국**)·외부결제 `사용안함`·Crypto `미적용`·확률형 아이템 `미포함` → 저장.
   - 연령등급: `인증하기` → `기존 인증서 사용하기` → IARC ID 입력 → 인증 → `사용`. 화면에 GRAC 전체이용가·IARC 3+ 등 5개 등급 표시.
   - **검증 요청은 누르지 않았다**(사용자 지시 "등록만"). 상품현황 목록에서 `검증상태 -` / `판매상태 등록중` 확인.

증빙: `onestore/evidence/onestore-chem-url-verified-2026-12-15.png`(URL 검증 통과), `onestore-chem-age-rating-2026-12-15.png`(IARC 인증서·GRAC 전체이용가), `onestore-chem-basicinfo-2026-12-15.png`(PID 0001015064·실행 URL·세로·광고 예·등록중), `onestore-chem-salesinfo-2026-12-15.png`(판매정보 입력값), `onestore-chem-product-list-2026-12-15.png`(상품현황 4종: 신규 등록중 + 기존 3종 판매중), `check-local.json`·`check-live.json`(검증 32/32 원본).

## 3. IARC 등급 (MS 스토어 연동)

- IARC Live Rating Notice(2026-12-12 10:55 UTC 수신, 제목 `IARC Live Rating Notice: 화학 전공 커리어 키우기`)로 **Global Rating ID `d4c50c7c-7700-8ddd-85d0-3fd77c8d8ac0`** 확인. Rating Date 2026-12-11, Storefront Microsoft, Company 이정재.
- 인증서의 Product Title은 개명 전 이름(`화학 전공 커리어 키우기`)이지만, 원스토어 `기존 인증서 사용하기`에서 **정상 인증**되고 상품명은 콘솔의 현재 이름(화학 전공 인생 시뮬레이션)으로 표시됐다. 등급: GRAC 전체이용가 / ESRB E / IARC 3+ / ClassInd L / DJSC 전체이용가.

## 4. 배포 페이지 (`work/chem-career-game/onestore/`)

- `index.html` — 웹판(`../index.html`)에서 `build.py`가 생성(커밋 산출물). 게임 로직·문항·밸런스 동일.
- `build.py` 변환: ① `window.__ONESTORE_BUILD__ = true` ② `AD_CONFIG.mode='onestore'`(+지면 자리 빈 값) ③ `loadAdSense`·`renderBanner` 본문 제거 ④ 상·하단 배너 자리 숨김 ⑤ 지면 없으면 `markLimited()`(보상 버튼 숨김·안내, 광고 없는 보상 지급 금지) ⑥ PWA 배선 제거·canonical `/onestore/`·`one-bridge.js` 모듈 태그 삽입.
- `one-bridge.js` — 원스토어 H5 SDK v1.2.0 로드·초기화(`createSDK → initializeAsync → setLoadingProgress(100) → startGameAsync`), pause/resume/exit 저장 훅, `onBackPressed`, `window.__ONESTORE_ADS__` 노출. **`PLACEMENTS`(stamina/stress/money/interstitial)가 지면 ID 자리 — 발급 후 채우고 재빌드·푸시하면 된다.**
- `check_build.py` — 로컬/라이브 검증(위 32항목). `python3 onestore/check_build.py <URL> <출력접두>`.
- `shoot.py` — 스토어 스크린샷(430×764 → 720×1280). `python3 onestore/shoot.py`.
- 재생성: `python3 onestore/build.py` → `python3 onestore/check_build.py` → `git push`.

## 5. 판매 자산 (`work/chem-career-game/onestore-assets/`)

| 항목 | 규격 | 파일 | 크기 |
| --- | --- | --- | --- |
| 대표 아이콘 | 512×512 | `icon-512x512.png` | 57KB |
| 그래픽 | 1024×578 | `graphic-1024x578.png` | 76KB |
| 스크린샷 1 | 720×1280 | `screens/00-start-720x1280.png`(시작: 522문항·16루트·34엔딩) | 279KB |
| 스크린샷 2 | 720×1280 | `screens/01-main-720x1280.png`(대학 생활 HUD·행동바) | 475KB |
| 스크린샷 3 | 720×1280 | `screens/02-quiz-720x1280.png`(퀴즈 4지선다) | 197KB |
| 스크린샷 4 | 720×1280 | `screens/03-result-720x1280.png`(정답·해설) | 169KB |
| 스크린샷 5 | 720×1280 | `screens/04-career-720x1280.png`(진로 도전 루트 카드) | 365KB |

- 재생성: `python3 onestore-assets/make_assets.py`, `python3 onestore/shoot.py`
- 판매정보 문구 원본: `onestore-assets/listing-copy-ko.md`(콘솔과 동일 문자열)

## 6. 남은 일

1. **인앱 광고 지면 신청** — `수익화 > 인앱 광고`에서 리워드·전면 지면 요청 → 발급 ID를 `one-bridge.js` `PLACEMENTS`에 넣고 `build.py` 재빌드·푸시. (지면 발급 전에는 보상 버튼이 숨고 전면광고가 나가지 않는 안전 상태)
2. **검증 요청** — 상단 `검증요청` → 배포 옵션 선택 → 요청. 보통 수 초 안에 승인되어 `판매대기`가 된다. **사용자 승인 후 진행.**
3. **판매중 전환** — 기본정보 우측 상단 상태 드롭다운 `판매대기 → 판매중`(사용자 승인 후). 상태버튼은 기본정보 페이지에만 있다.
4. **폰에서 1회 확인** — 실제 광고 노출·보상 수신은 원스토어 앱 웹뷰 안에서만 일어난다(웹 스토어에는 Web 상품 상세페이지가 생기지 않음 — `m.onestore.co.kr`에서 확인 불가, 기존 3종과 동일).

## 7. 재현용 계정·콘솔 메모

- 콘솔 아이디: `mkkplus1@naver.com` (vault `dev.onestore.net`), 2단계 인증 메일: `mkkplus1@gmail.com`(10분 유효, `gog gmail`로 판독. 최신 메시지 ID로 `gmail get` 해야 그 회차 코드가 나온다 — 스레드 ID로 읽으면 이전 코드가 섞인다).
- 정산정보는 계정 공통 등록됨 — 상품별 재입력 불필요.
- 판매자명은 상품 판매정보에서 `데일리심 랩`(계정 기본값 `mkkplus1@naver.com`).
- 공통정보의 카테고리·AI Tool 등은 **커스텀 셀렉트**라 `browser_select`(native select ref)로 고르고, 국가 목록은 라벨 좌표 클릭으로 선택한다(행 클릭은 먹지 않음).
- 시크릿(비밀번호·인증번호) 입력 뒤에는 화면 캡처가 막힌다 → 로그인 후 콘솔 페이지를 새로 열면 해제된다.
- 상품현황 목록의 `수정`(연필) 버튼은 PID 그룹명 인라인 편집이라 누르지 않는다. 상품 진입은 **상품제목 셀 클릭**.
