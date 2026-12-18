# pages/CorporateResearch (기업분석)

- **경로**: `frontend/src/pages/CorporateResearch/` (연관: `frontend/src/pages/CorporateSearch/`, `frontend/src/pages/JobResearch/`)
- **역할**: `/corporate-research/:id`에서 기업 상세와 AI 기업분석 리포트 목록·상세(SWOT, 공시 정보, 뉴스 등)를 보여주고 새 분석을 요청.

## 핵심 파일
| 파일 | 역할 |
|---|---|
| `frontend/src/pages/CorporateResearch/CorporateResearch.tsx` | `useQuery`로 리포트 목록(`["corporateReportList", id]`)과 기업 상세(`["companyDetail", id]`)를 직접 조회. `?openId=`가 있으면 해당 분석을 열고 URL에서 제거. `/job-research/:id`로 이동 버튼 |
| `.../components/CreateCorporate.tsx` | 분석 생성(`corporateReportApi.postCorporateReport`) 후 목록 쿼리 무효화 |
| `.../components/ReadCorporate.tsx`, `CorporateReportCard.tsx` | 리포트 열람/카드 |
| `.../components/AnalysisSummary.tsx`, `PublicInformation.tsx`, `NewsInformation.tsx`, `SWOTAnalysis.tsx`, `SWOTCard.tsx`, `ToggleInput.tsx` | 분석 섹션 UI |
| `frontend/src/pages/CorporateSearch/CorporateSearch.tsx`, `components/SelectModal.tsx` | 기업 검색, 선택 시 기업분석/직무분석 페이지 링크 |
| `frontend/src/pages/JobResearch/JobResearch.tsx` + `components/` | 직무분석 CRUD |

## 관계
- API: `frontend/src/api/corporateReport.ts`, `companyApi.ts`, `jobRoleAnalysisApi.ts`. 이 페이지는 훅 파일 대신 컴포넌트에서 `useQuery`를 직접 사용.
- 분석 본문 파싱: `frontend/src/hooks/researchParseHook.ts`(`parseData`)와 `types/coporateResearch.ts`.
- 완료 알림: `frontend/src/hooks/sse.ts`의 `company-analysis-completed`가 `?openId=`와 함께 이 페이지로 안내.
- 번들: `corporate` 청크(`CorporateResearch`, `CorporateSearch`). `JobResearch`는 별도 청크 규칙에 없음.
- 분석 결과는 자소서 단계(`pages/CoverLetterAnalysis`)에서 선택해 사용됨.

## 주의할 점
- 분석은 비동기 생성이라 완료 전에는 목록에 없을 수 있음 — SSE 알림이나 쿼리 무효화 흐름 확인.
- 쿼리 키 문자열이 컴포넌트 내부에 하드코딩 (`CreateCorporate.tsx`는 `String(corporateId)`를 사용, `CorporateResearch.tsx`는 `id` 변수 — 타입 일치 여부 확인 필요).
- 분석 텍스트는 `((제목))`, `(소제목) : {내용}` 형식에 의존하므로 서버 포맷 변경 시 파서 수정 필요.
