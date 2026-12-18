# `frontend/src/pages/`

## 역할
라우트 단위 화면. 폴더 하나가 화면 하나이고, 화면 전용 하위 컴포넌트는 각 폴더의 `components/` 등에 둡니다. 라우트 연결은 `frontend/src/routes/routes.tsx`.

## 폴더별 핵심 파일
| 폴더 | URL | 핵심 파일 | 설명 |
|---|---|---|---|
| `Home/` | `/` | `Home.tsx`, `components/LocateBtn.tsx` | 4개 진입 버튼. "인적사항 입력", "모의 면접"은 `disabled` + "준비 중" 모달 |
| `Login/` | `/login` | `Login.tsx` | Google OAuth는 백엔드 URL로 리다이렉트, 카카오 버튼은 핸들러 없음 |
| `CorporateSearch/` | `/corporate-search` | `CorporateSearch.tsx`, `components/SelectModal.tsx` | 회사 검색(`corporateListApi`) → 모달에서 기업분석/직무분석 이동 |
| `CorporateResearch/` | `/corporate-research/:id` | `CorporateResearch.tsx`, `components/{CorporateReportCard,CreateCorporate,ReadCorporate,ToggleInput}.tsx` | 리포트 목록, 상세/북마크, 생성 폼(`react-hook-form`) |
| `JobResearch/` | `/job-research/:id` | `JobResearch.tsx`, `components/{JobResearchCard,CreateJob,ReadJob}.tsx` | 직무분석 목록/상세/생성/북마크 |
| `CoverLetterAnalysis/` | `/cover-letter` (+ 단계 URL) | `CoverLetterAnalysis.tsx`, `components/{CoverLetterAnalysisLayout,JobCompanyForm,ReportList,LetterStep}.tsx`, `SearchInputModal/{CompanySearch,JobSearch}.tsx`, `AddModal/*`, `InputQuestion/{InputQuestion,QuestionItem}.tsx`, `SelectModal/SelectModal.tsx` | 자소서 생성 4단계 마법사 |
| `CoverLetter/` | `/cover-letter/:id` | `CoverLetter.tsx`, `components/{InputChat,CoverLetterEditor,QuestionStep}.tsx` | AI 챗 첨삭 + 에디터 + 문항 단계 |
| `Mypage/` | `/mypage/*` | `Mypage.tsx`, `components/*` | 사이드바 + 자식 라우트. 로그아웃 처리 |
| `Resume/` | (라우트 없음) | `ExperienceForm.tsx`, `ProjectForm.tsx`, `ResumeForm.tsx` | 자소서 문항 입력 화면의 모달 폼으로만 재사용됨. `ResumeForm.tsx`는 빈 파일 |

## 다른 모듈과의 관계
- 데이터: `hooks/` 또는 `api/`를 직접 호출. 전역 선택값은 `store/`. 타입은 `types/`.
- 공용 UI: `components/`(Button, FormInput, DetailModal, Modal, GradientCard 등).
- 화면 간 연결: `CorporateSearch` → (`/corporate-research/:id`, `/job-research/:id`), `CorporateResearch`의 버튼 → `/job-research/:id`, `CoverLetterAnalysis`의 `QuestionItem` → `Resume/ProjectForm`·`ExperienceForm`(모달).
- 분석 북마크(`ReadCorporate`, `ReadJob`에서 토글) → `CoverLetterAnalysis/ReportList`의 선택 목록.

## 주의할 점
- 폴더 이름과 컴포넌트 이름이 어긋납니다: `pages/CoverLetterAnalysis/CoverLetterAnalysis.tsx`의 컴포넌트명은 `CoverLetter`, `pages/CoverLetter/CoverLetter.tsx`도 `CoverLetter`입니다. import 시 경로를 확인하세요.
- `CoverLetterAnalysis` 마법사에서 4단계(`/cover-letter/1`)는 하드코딩이고, 이전/다음 버튼은 동작이 없습니다. 생성 성공 후 이동 코드도 `InputQuestion.tsx`에서 찾지 못했습니다.
- `InputQuestion.tsx`는 로컬 상태(`localContents`)와 zustand를 병행합니다. 마운트 시 한 번만 스토어 값을 복사합니다.
- `CoverLetter.tsx`는 모든 훅을 먼저 선언한 뒤 조건부 return 합니다(훅 순서 규칙 유지). 새 훅은 early return 위에 추가하세요.
- `CorporateSearch.tsx`, `JobResearch.tsx`에 `debugger;`가 남아 있습니다. `CorporateSearch.tsx`의 `updatedAt`은 "1시간 전"으로 하드코딩되어 있습니다.
- `Mypage/components/`의 `Schedule`, `Account`, `BookmarkedCompanies`, `BookmarkedJobs`, `InterviewVideos`는 안내 문구만 있는 플레이스홀더(각 18줄)이고, `CoverLetterList.tsx`는 하드코딩 샘플 데이터입니다. 면접 기능은 프런트에 구현이 없습니다.
- 대형 파일: `CorporateResearch/components/ReadCorporate.tsx`(374줄), `JobResearch/components/CreateJob.tsx`(367줄), `CoverLetterAnalysis/InputQuestion/QuestionItem.tsx`(268줄). 수정 시 영향 범위를 먼저 파악하세요.
