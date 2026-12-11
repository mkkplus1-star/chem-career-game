# 화학 전공 커리어 키우기

만 19세 화학 전공 신입생에서 시작해 **노벨화학상 · 그룹 CEO · 석좌교수 · 명의 · 대형 로펌
대표변호사**까지, 한 사람의 화학 커리어를 만 65세 은퇴까지 굴려 보는 진로 시뮬레이션
게임입니다. 브라우저에서 바로 실행되는 단일 HTML 웹게임입니다.

- 라이브: https://mkkplus1-star.github.io/chem-career-game/
- 자격증 CBT 연계: https://mkkplus1-star.github.io/chem-cert-cbt/
- 화학구조 편집기 연계: https://mkkplus1-star.github.io/chem-editor/
- 원본 제작: Gemini로 만든 단일 HTML → 이 저장소에서 메타태그·GA4·하단 안내 링크만 추가
  (게임 로직·문항·밸런스 수치는 원본 그대로)

## 게임 구성

| 화면 | 내용 |
| --- | --- |
| 🎓 대학 4년 | 학기당 2턴. 공부·실험·동아리·인턴·토익으로 학점·전공실력·평판·네트워크를 쌓고, 장학금·공모전·연구실 사고 같은 이벤트를 고릅니다 |
| 🧭 진로 도전 | 석유화학·반도체·디스플레이·배터리·제약, 기술직 공무원·공기업, 약사·의사·변호사·변리사, 국내외 대학원·국책연구소·창업·해외 취업 — 진로마다 스펙 조건과 관문 시험이 다릅니다 |
| 🧪 화학 퀴즈 | 일반화학·유기화학·물리화학·분석화학·화공양론 문제은행(168문항) + 해외 루트용 영어 문제은행(24문항). 행동마다 퀴즈가 붙고, 오답이면 보상이 크게 줄어듭니다 |
| 🌍 해외 루트 | `해외`, `해외 유학 → 교수` 루트는 행동 이름·이벤트·스카우트 제안·퀴즈가 영어로 표시됩니다 |
| 📈 커리어 | 취업 후 승진 심사, 이직·스카우트, 창업·특허·구조조정 이벤트. 실적·평판·직급에 따라 엔딩 등급이 갈립니다 |
| 📚 도감 | 자격증·업적·엔딩 수집 |
| 🛌 마감 | 턴 종료. 연봉·장학금·시즌 성과급이 들어오고 생활비가 나가며 체력이 회복됩니다 |

- 성장 경로: 화학 전공 신입생 → 전공 자격·학위 → 취업·대학원·전문직 관문 → 승진·이직·창업 → SSS~D 엔딩
- 진행 상황은 브라우저 localStorage에만 저장되며 서버로 전송되지 않습니다.
- 스트레스 100은 번아웃, 자금이 크게 마이너스면 중도 하차 엔딩입니다.
- 휴식은 한 턴 1회, 체력 +20과 함께 행동 1회를 돌려줍니다. 체력 단련은 최대 체력 +2·체력 -30. 만 40세부터는 매년 최대 체력이 2씩 줄어듭니다(하한 70).
- 대기업(석유화학·반도체·디스플레이·배터리)은 트랙별 기본 연봉이 다르고, 모든 직업에 시즌 성과급·인센티브가 붙습니다(반도체 최대 50%, 그 외 최대 35%). 재직 연차에 따라 호황·둔화 사이클이 돌아갑니다.
- 소비·재테크 버튼(행동을 쓰지 않는 별도 메뉴)에서 내 집 마련(생활비 연 500만원 감소)·자동차 구매·주식·펀드 투자를 할 수 있습니다. 투자는 매년 마감 때 -20%~+50% 수익률이 붙고 전액 회수할 수 있습니다.
- 노벨화학상은 학계 루트에서 논문 36편·연구 480·평판 450을 채우면 만 50세 이후 자동 수상됩니다.
- 최고위 도전은 만 62세 이후, 승진·최고위 목표 칸에 현재 → 다음 연봉이 함께 표시됩니다.

## 운영 메모

- `assets/tailwind.js`는 Tailwind Play CDN 스크립트를 저장소에 포함한 파일입니다(CDN 장애·차단 대비).
- GA4 `G-NTSP6HP2P4`로 방문·조회수를 집계합니다.
- 개인정보처리방침·사이트 소개는 `mkkplus1-star.github.io` 루트 문서를 링크합니다.
- GitHub Pages: `main` 브랜치 루트(`/`) 배포.

## 광고 자리 (AD_CONFIG)

애드센스 승인 전에도 플레이가 막히지 않도록, 배너 슬롯과 보상형 광고 구조만 미리 심어 두었습니다.
`index.html`의 `AD_CONFIG`만 채우면 코드 수정 없이 실제 광고로 바뀝니다.

```js
const AD_CONFIG = {
  adsenseClient: "",                      // 승인 후 "ca-pub-..." 입력
  adsenseSlots: { top: "", bottom: "" },  // 광고 단위(슬롯) ID
  h5Rewarded: true,                       // AdSense H5 보상형(adBreak) 사용
  rewards: {                              // 하루 횟수·쿨다운이 걸린 지원 보상
    stamina: { ...amount: 25, daily: 2, cooldownSec: 20 },
    stress:  { ...amount: 15, daily: 2, cooldownSec: 20 },
    money:   { ...amount: 150, daily: 1, cooldownSec: 60 }
  }
};
```

| 상태 | 배너 | 보상형(🎁 지원 바) |
| --- | --- | --- |
| 승인 전 (`adsenseClient: ""`) | `AD · 웹 · 광고 자리(승인 전)` 플레이스홀더 | 안내 후 즉시 지급(데모) |
| 승인 후 (client·slot 입력) | `adsbygoogle` 스크립트 + `<ins class="adsbygoogle">` 동적 로드 | `adBreak({type:'reward'})` → 광고를 끝까지 봐야 지급, 실패·중도 이탈 시 미지급 |

- 슬롯 위치: `<main>` 상단(HUD 아래)과 하단(사이트 안내 링크 위) — 56px 슬림, 고정 행동바·스토리 카드와 겹치지 않습니다.
- 보상은 `AD_CONFIG.rewards`에서 금액·횟수·쿨다운을 바꿀 수 있고, 사용량은 `localStorage`(`chemCareerAds.v1`)에 날짜별로 남습니다.
- GA4 이벤트: `ad_reward_click`, `ad_impression`, `ad_reward_granted`(`reward_type`, `env`, `ad_state=demo|live`).
- 배포처에서 파일 수정 없이 ID만 주입하려면 `window.CHEM_AD_OVERRIDE = { adsenseClient: "...", adsenseSlots: { top: "...", bottom: "..." } }`를 먼저 선언하세요.

## PWA · MS 스토어 출시 준비

- `manifest.webmanifest` · `sw.js` · `icons/` · `privacy.html` — MS 스토어(PWA 게임) 등록용 자산. 라이브: https://mkkplus1-star.github.io/chem-career-game/
- `index.html` 의 PWA 배선(manifest 링크·서비스 워커 등록)은 `ms-store/inject_pwa.py` 가 마커 블록으로 삽입한다. 게임 본문은 건드리지 않으며 여러 번 실행해도 안전하다.
- 아이콘·스토어 로고 재생성: `python3 ms-store/make_icons.py` (원본 아트를 코드로 그린다)
- 스토어 스크린샷(1920×1080) 재생성: `python3 ms-store/shots.py` → `screenshots/`
- MSIX 패키지: `bash ms-store/make-msix.sh` (PWABuilder 생성 API, Product Identity 입력값은 `ms-store/product-identity.md`)
- 제출 진행 상황: `ms-store/STATUS.md`
