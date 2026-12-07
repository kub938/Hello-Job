# 코드베이스 맵 자동 생성 + 효과 측정

팀원 **누구든** GitHub에서 이슈를 만들면 다음이 자동으로 돌아간다. 개인 PC나 개인 설정이 필요 없다.

1. 이슈를 **A/B 그룹에 반반 배정**한다 (`html` / `control`).
2. Claude가 코드베이스를 분석해 관련 모듈 관계도 HTML을 만든다.
3. `html` 그룹이면 GitHub Pages에 올리고 이슈에 링크를 코멘트한다. `control` 그룹은 이슈에 아무것도 붙이지 않는다.
4. 브랜치 생성, HTML 열람, 투표, PR 머지가 각각 기록되고, 머지 시점에 이슈 1건의 측정 결과가 만들어진다.

## 측정하는 것

| 지표 | 정의 | 용도 |
|---|---|---|
| **파악 리드타임** | 브랜치 생성 → 첫 커밋 (근무시간, author date 기준) | 주 지표 |
| **A/B 비교** | control vs html 그룹의 리드타임 중앙값·p75, 순열검정 p값 | HTML 효과 |
| **HTML 사용률 (주별)** | html 그룹 이슈 중 PR 작성자가 **첫 커밋 전에** HTML을 연 비율 | 보조: 실제로 쓰이는지 |
| **사용자 투표** | 도움됨 / 도움 안 됨 / 분석 오류, **1인 1이슈 1표** | 보조: 체감 효과 |
| **HTML 정확도** | HTML이 꼽은 파일 vs PR 실제 변경 파일 (파일·모듈 Recall/Precision, 상위 3개 적중) | HTML 품질 |

- 정확도는 control 그룹도 HTML을 만들어서(이슈에는 안 붙임) 계산한다. 그래서 모든 이슈에서 정확도를 모을 수 있다. 비용을 줄이려면 `generate_for_control: false`.
- 레벨(신입/주니어/시니어)은 `config.json`의 `members`, 난이도는 이슈 라벨 `difficulty:S|M|L`에서 가져온다.

## 동작 흐름

```
이슈 생성 ──▶ [generate 워크플로] ─ 배정(assignment) ─ Claude 분석 ─ manifest 전송
                                   └ html 그룹: Pages 게시 + 이슈 코멘트
HTML 열람 ──▶ view 기록 / 버튼 클릭 ──▶ vote 기록 (1인 1표)
브랜치 push ─▶ [metrics 워크플로] branch 생성 시각 기록
PR 머지 ────▶ [metrics 워크플로] result 1행 (리드타임·열람·투표·정확도·그룹)
                                        │
                     report.py ◀┘ (A/B 비교·주별 사용률·투표·정확도)
```
모든 기록은 구글 시트 하나에 탭별로 쌓인다 (`assignment`, `view`, `vote`, `manifest`, `branch`, `result`).

## A/B 배정 방식

- **블록 랜덤화**를 쓴다. 이슈 2개를 한 묶음으로 보고, 첫 번째는 무작위로, 두 번째는 반대 그룹으로 배정한다. 그래서 이슈가 몇 개든 html과 control 수가 **항상 반반**(차이 최대 1)이다. 동전 던지기 방식은 표본이 적으면 7:3처럼 쏠릴 수 있다.
- 같은 이슈로 다시 실행해도 처음 배정된 그룹을 그대로 쓴다.
- 리포트에서 주로 볼 비교는 **control vs html 전체**다. "html · 열람"은 스스로 열어본 사람만 모은 집단이라 효과가 부풀려질 수 있어서 참고용으로만 본다.

## 팀 규칙 (이것만 지키면 됨)

- 브랜치 이름에 **이슈 번호**를 넣는다. 이슈 오른쪽 사이드바의 **Development → Create a branch**를 쓰면 `12-제목` 형식으로 자동으로 맞춰진다. `feature/12-...`, `issue-12`도 인식한다.
- PR 본문에 `Closes #12`를 쓰면 브랜치 이름보다 우선한다.
- 난이도는 이슈를 만들 때 `difficulty:S|M|L` 라벨을 붙인다. **작업 전에** 붙여야 결과에 끌려가지 않는다.

## 설치 (저장소 관리자 1회, 약 30분)

### 1. 데이터 저장소 (Google Sheets + Apps Script)
1. 새 구글 시트 만들기 → 확장 프로그램 → Apps Script
2. `.github/codebase-map/apps-script/Code.gs` 내용 붙여넣기
3. 프로젝트 설정 → 스크립트 속성 → `WRITE_TOKEN` = 임의의 긴 문자열
4. 배포 → 새 배포 → 웹 앱 / 실행: **나** / 액세스: **모든 사용자** → URL 복사

### 2. GitHub 저장소
1. `.github/` 폴더를 **기본 브랜치**(develop 등)에 머지한다. 이슈와 브랜치 이벤트는 기본 브랜치에 있는 워크플로만 실행한다.
2. Settings → Secrets and variables → Actions
   - `ANTHROPIC_API_KEY`
   - `CODEBASE_MAP_SINK_URL`: 1-4의 URL
   - `CODEBASE_MAP_TOKEN`: 1-3의 `WRITE_TOKEN`과 같은 값
3. Settings → Pages → Source: **Deploy from a branch** → `codebase-maps` / `(root)`. 이 브랜치는 첫 HTML이 만들어질 때 자동으로 생기니, 첫 이슈 이후에 설정해도 된다.
4. Settings → Actions → General → Workflow permissions: **Read and write**
5. `.github/codebase-map/config.json`
   - `sink_url`: 1-4의 URL. HTML 안의 버튼이 이 주소로 투표를 보낸다.
   - `members`: GitHub 아이디 → `신입` / `주니어` / `시니어`
   - 사내 도메인으로 Pages를 쓴다면 `pages_base_url`

### 3. 확인
- 테스트 이슈 하나 만들기 → Actions 탭에서 `codebase-map-generate` 실행 확인
- 이미 있는 이슈에 돌리려면 Actions → codebase-map-generate → Run workflow → 이슈 번호 입력

## 리포트

```bash
# 시트의 result, vote, assignment 탭을 CSV로 받아서
python .github/codebase-map/report.py --result-csv result.csv --vote-csv vote.csv --assignment-csv assignment.csv
# 또는 저장소에서 바로
CODEBASE_MAP_SINK_URL=... CODEBASE_MAP_TOKEN=... python .github/codebase-map/report.py
```
PR이 머지될 때마다 Actions 실행 화면(Summary)에도 그 이슈의 결과가 표로 나온다.

## ⚠️ 알려진 한계 · 주의

- **Pages 공개 범위**: 비공개 저장소라도 GitHub Pages 사이트는 기본적으로 **공개**다. 비공개 Pages는 Enterprise Cloud에서만 지원된다. 코드 구조가 드러나도 되는지 먼저 확인하고, 안 된다면 사내 정적 호스팅으로 바꾸고 `pages_base_url`을 그 주소로 설정한다.
- **열람자 식별**: HTML을 처음 열 때 GitHub 아이디를 한 번 묻는다 (브라우저에 저장). 투표와 1인 1표 판정도 이 아이디로 한다. 다른 사람 아이디를 입력하는 것까지는 막지 못한다.
- **열람·투표 API는 토큰 없이 받는다** (HTML에 토큰을 넣을 수 없어서). 이슈 키 형식과 투표 값만 검사한다.
- **이슈 본문은 Claude에게 데이터로만** 전달하고, Claude에게는 읽기 도구와 파일 쓰기만 허용한다 (명령 실행·네트워크 불가). 저장소 멤버나 협업자가 만든 이슈에만 실행한다.
- **control 그룹 유출**: control 이슈 담당자가 다른 경로로 HTML을 보면 비교가 오염된다. 결과의 `notes`에 표시된다.
- 워크플로 도입 전에 만든 브랜치는 생성 시각이 없어서 리드타임이 비어 있다.
- 정확도는 "수정한 파일" 기준이다. 읽기만 한 필수 파일은 반영되지 않으므로 Precision은 낮게 나오는 게 자연스럽고, **Recall을 주 지표**로 본다.
- Apps Script 코드를 고쳤다면 **배포 관리 → 새 버전**으로 다시 배포해야 반영된다. 이미 만들어진 시트 탭의 열은 바뀌지 않으니, 열이 바뀌었다면 해당 탭을 지우고 다시 생성되게 한다.
