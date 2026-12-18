# 코드베이스 맵 자동 생성 + 효과 측정

## 해결하려는 문제

이슈 유입량에 비해 해결량이 부족했다. 원인은 이슈마다 관련 코드베이스를 파악하는 데 오래 걸렸기 때문이다.
그래서 이슈가 올라오면 관련 모듈 관계도 HTML을 자동으로 붙여, 같은 기간에 더 많은 이슈를 해결하게 한다.

팀원 **누구든** GitHub에서 이슈를 만들면 다음이 자동으로 돌아간다. 개인 PC나 개인 설정이 필요 없다.

1. `claude-issue-explainer` 워크플로에서 Claude가 `issue-explainer` 스킬로 설명 HTML(`docs/issues/`)과 예측 파일 목록(manifest)을 만든다.
2. 워크플로가 HTML에 측정 블록(열람 기록·투표)을 넣고 `main`에 커밋한다. GitHub Pages(`main` 브랜치 `/docs`)로 서비스되고, 이슈에 Pages 링크와 요약 댓글이 달린다. **모든 이슈**에 붙인다(A/B 배정 없음).
3. HTML 열람과 투표가 기록되고, PR이 머지되면 해결된 이슈 1건의 결과가 만들어진다.

## 측정하는 것

| 지표 | 정의 | 용도 |
|---|---|---|
| **월별 해결 이슈 수** | `Closes #번호`로 연결된 PR이 머지된 이슈 수 (한국 시간 기준 월, 이슈 하나는 한 번만) | **주 지표**: 도입 전 vs 도입 후 |
| **HTML 정확도** | HTML이 꼽은 파일 vs PR 실제 변경 파일 (파일·모듈 Recall/Precision, 상위 3개 적중) | HTML이 맞는 곳을 가리켰나 |
| **HTML 사용률 (주별)** | 해결된 이슈 중 PR 작성자가 **머지 전에** HTML을 연 비율 | 실제로 쓰이는가 |
| **사용자 투표** | 도움됨 / 도움 안 됨 / 분석 오류, **1인 1이슈 1표** | 체감 효과 |

- **도입 전 수치**는 `config.json`에 직접 넣는다: `introduced_on`(도입일, `YYYY-MM-DD`)과 `baseline_monthly_resolved`(`{"2026-11": 8, ...}`).
  도입일 이전에 머지된 PR은 도입 후 집계에서 빠진다.
- `baseline_is_sample: true`인 동안 리포트는 도입 전 수치를 **가짜 샘플**로 표시하고 경고를 붙인다. 실제 수치로 바꾼 뒤 false로 둔다.
- 사람별·난이도별 분석, 리드타임 측정은 하지 않는다.

## 동작 흐름

```
이슈 생성 ──▶ [claude-issue-explainer] Claude 분석 → 측정 블록 삽입·manifest 전송 → main 커밋(Pages) → 이슈 댓글
HTML 열람 ──▶ view 기록 / 버튼 클릭 ──▶ vote 기록 (1인 1표)
PR 머지 ────▶ [metrics 워크플로] result 1행 (해결 시각·머지 전 열람·작성자 투표·정확도)
                                        │
                        report.py ◀─────┘ + config의 도입 전 수치
                        (월별 해결 수 · 주별 사용률 · 투표 · 정확도)
```
모든 기록은 구글 시트 하나에 탭별로 쌓인다 (`view`, `vote`, `manifest`, `result`).

## 팀 규칙 (이것만 지키면 됨)

- PR 본문에 `Closes #12`처럼 **해결하는 이슈 번호**를 쓴다. 이게 없으면 해결 수에 잡히지 않는다.
  (없을 때는 브랜치 이름의 이슈 번호로 대신 연결한다: `12-제목`, `feature/12-...`, `issue-12`)

## 설치 (저장소 관리자 1회, 약 30분)

### 1. 데이터 저장소 (Google Sheets + Apps Script)
1. 새 구글 시트 만들기 → 확장 프로그램 → Apps Script
2. `.github/codebase-map/apps-script/Code.gs` 내용 붙여넣기
3. 프로젝트 설정 → 스크립트 속성 → `WRITE_TOKEN` = 임의의 긴 문자열
4. 배포 → 새 배포 → 웹 앱 / 실행: **나** / 액세스: **모든 사용자** → URL 복사

### 2. GitHub 저장소
1. `.github/` 폴더를 **기본 브랜치**(master)에 머지한다. 이슈 이벤트는 기본 브랜치에 있는 워크플로만 실행한다.
2. Settings → Secrets and variables → Actions
   - `CLAUDE_CODE_OAUTH_TOKEN`: Claude 구독 토큰. 터미널에서 `claude setup-token` 실행 후 나온 값 (API 크레딧 불필요, 발급한 사람의 구독 한도에서 차감)
   - `CODEBASE_MAP_SINK_URL`: 1-4의 URL
   - `CODEBASE_MAP_TOKEN`: 1-3의 `WRITE_TOKEN`과 같은 값
3. 저장소를 **Public**으로 두고(무료 계정은 공개 저장소만 Pages 가능) Settings → Pages → Source: **Deploy from a branch** → `main` / `/docs`.
4. Settings → Actions → General → Workflow permissions: **Read and write**
5. `.github/codebase-map/config.json`
   - `sink_url`: 1-4의 URL. HTML 안의 버튼이 이 주소로 투표를 보낸다.
   - `introduced_on`, `baseline_monthly_resolved`, `baseline_is_sample`: 도입일과 도입 전 월별 해결 수
   - `pages_base_url`: Pages 주소 (`https://<아이디>.github.io/<저장소>`)

### 3. 확인
- 테스트 이슈 하나 만들기 → Actions 탭에서 `Claude Issue Explainer` 실행 확인 → 이슈 댓글의 Pages 링크 열기 → 구글 시트 `view` 탭에 기록 확인

## 리포트

```bash
# 시트의 result, vote 탭을 CSV로 받아서
python .github/codebase-map/report.py --result-csv result.csv --vote-csv vote.csv
# 또는 저장소에서 바로
CODEBASE_MAP_SINK_URL=... CODEBASE_MAP_TOKEN=... python .github/codebase-map/report.py
```
PR이 머지될 때마다 Actions 실행 화면(Summary)에도 그 이슈의 결과가 표로 나온다.

테스트: `python .github/codebase-map/test_codebase_map.py`

## ⚠️ 알려진 한계 · 주의

- **Pages 공개 범위**: Pages 사이트는 공개 주소다. 설명 HTML에 코드 구조와 일부 코드가 들어가므로, 공개돼도 되는 저장소에서만 쓴다.
- 기존 이슈에 다시 만들려면 이슈에 `explain` 라벨을 붙이거나 Actions → Claude Issue Explainer → Run workflow에 이슈 번호를 넣는다.
- **열람자 식별**: HTML을 처음 열 때 GitHub 아이디를 한 번 묻는다 (브라우저에 저장). 투표와 1인 1표 판정도 이 아이디로 한다. 다른 사람 아이디를 입력하는 것까지는 막지 못한다.
- **열람·투표 API는 토큰 없이 받는다** (HTML에 토큰을 넣을 수 없어서). 이슈 키 형식과 투표 값만 검사한다.
- **이슈 본문은 Claude에게 데이터로만** 전달하고, Claude에게는 읽기 도구와 파일 쓰기만 허용한다 (명령 실행·네트워크 불가). 저장소 멤버나 협업자가 만든 이슈에만 실행한다.
- **월별 해결 수는 HTML 말고도 흔들린다**: 그달 들어온 이슈 양, 인원, 휴가, 팀이 코드에 익숙해지는 것까지 섞인다. A/B 배정이 없어서 이 영향을 분리할 수 없으므로, 사용률·투표·정확도를 함께 근거로 제시한다.
- 한 이슈를 PR 여러 개로 나눠 머지하면 result 행은 PR마다 생기지만, 해결 수는 가장 이른 머지 월에 한 번만 센다.
- 정확도는 "수정한 파일" 기준이다. 읽기만 한 필수 파일은 반영되지 않으므로 Precision은 낮게 나오는 게 자연스럽고, **Recall을 주 지표**로 본다.
- Apps Script 코드를 고쳤다면 **배포 관리 → 새 버전**으로 다시 배포해야 반영된다. 이미 만들어진 시트 탭의 열은 바뀌지 않으니, 열이 바뀌었다면 해당 탭을 지우고 다시 생성되게 한다.
