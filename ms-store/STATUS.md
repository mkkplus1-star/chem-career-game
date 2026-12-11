# MS 스토어 등록 — 진행 상태 (화학 전공 커리어 키우기)

최종 갱신 2026-12-11 19:45 (KST) · 담당: 핸드오프 `🪟-위험물-화학커리어-ms-스토어-출시`

## 2026-12-11 — **심사 제출 완료 (In certification)**

- 파트너 센터 **인증을 위해 제출** 실행 → 제품 상태 `초안` → **`인증 중`**
- 진행 단계: 제출 → **사전 처리 중** → 인증 → 게시 중
- 게시 시점: **인증 통과 즉시 자동 게시**
- 증빙: `ms-store/evidence/chem-in-certification-2026-12-11-194205.png`, `-before-submit-...png`, `-product-identity-...png`

### 제출 시점 섹션 상태 (모두 `완료`)
| 섹션 | 내용 |
| --- | --- |
| 가격 책정 및 가용성 | 무료(0 USD 기준, 240개 시장) |
| 속성 | 게임 / 장르 시뮬레이션+교육 / 개인 정보 사용 "예" / 정책·웹사이트 URL |
| 연령별 등급 | IARC 설문 완료 — **전체이용가**(GRAC 전체이용가, ESRB E, PEGI 3, IARC 3+, Microsoft 3+) · 등급 ID `보류 중` |
| 패키지 | `화학 전공 커리어 키우기.msixbundle` 1.82MB · **Validated** · v1.0.0.0 neutral · Windows.Desktop 10.0.19041.0 |
| Store 목록 (ko-KR) | 아래 값 — **스크린샷 1장**(1920×1080, 메인) + 300×300 타일 아이콘 |
| 제출 옵션 | 자동 게시 + runFullTrust 사유 297자 |

### 입력값 요약
- 제품 이름 `화학 전공 커리어 키우기` / 간단한 제목 `화학 커리어` / 개발자 `이정재` / 저작권 `© 2026 이정재`
- 짧은 설명 `화학 전공 신입생에서 CEO·석좌교수·노벨화학상까지 키우는 진로 시뮬레이션`
- 설명 769자(4문단 + 기능 7줄) / 새로운 기능 `첫 버전 출시` / 제품 기능 1개
- 웹사이트 `https://mkkplus1-star.github.io/chem-career-game/`
- 개인정보처리방침 `https://mkkplus1-star.github.io/chem-career-game/privacy.html`
- 지원 연락처 `mkkplus1@gmail.com` / 전체 문구: `ms-store/listing/listing-copy-ko.md`

### 미완료·다음 업데이트에서 보완할 것
- **스크린샷이 1장만 들어갔다.** 이 파트너 센터(이 제품의 목록 편집기)에서는 첫 이미지를 저장한 뒤 같은 페이지에서 두 번째 파일을 붙이면 목록이 초기화되고 업로드가 10초 타임아웃으로 실패했다(4회 반복 재현). 규격상 최소 1장은 충족해 제출은 가능했고 그대로 제출했다. 남은 2장(`screenshots/screenshot-02-quiz-…`, `-03-career-…`)은 **게시 후 새 제출(업데이트)에서 1장씩 저장하며 추가**하거나, 콘솔 UI가 정상화되면 보완한다.
- 검색 키워드 7개는 미입력(콤보박스가 Enter로 값을 커밋하지 않음). 설명·제품 기능·제목으로 검색 노출은 된다.

## 남은 일
1. 심사 통과 → 자동 게시 → 스토어 URL `https://apps.microsoft.com/detail/9PKH05GNRJFP`
2. 게임물관리위원회 자체등급분류 게임물 조회(`MSFT-SG…`) — 출시 후 확인
3. (선택) 업데이트 제출로 스크린샷 2장 추가, 검색 키워드 입력
4. 반려 시 사유 확인 → 수정 → 재제출

## 파일
- `ms-store/product-identity.md`, `ms-store/listing/listing-copy-ko.md`
- `ms-store/make_icons.py`, `ms-store/shots.py`, `ms-store/inject_pwa.py`, `ms-store/make-msix.sh`
- `ms-store/package/chem-msix-*.zip`, `ms-store/package/unzipped/*.msixbundle` — 제출 패키지(저장소 커밋 안 함)
