# Hello Job Frontend 아키텍처

> 대상: 이슈를 처음 받은 새 팀원. 모든 경로는 저장소 루트 기준이며, 직접 코드를 읽어 확인한 내용만 적었습니다.
> 모듈별 상세는 `modules/` 폴더의 문서를 참고하세요.

## 1. 기술 스택 (`frontend/package.json`, `frontend/vite.config.ts`)

- React 19 + TypeScript + Vite, 스타일은 Tailwind CSS 4 (`@tailwindcss/vite`)
- 라우팅: `react-router` v7 (`createBrowserRouter`)
- 서버 상태: `@tanstack/react-query` v5 / 클라이언트 상태: `zustand`
- HTTP: `axios`, 알림: `sonner`, 폼: `react-hook-form`, 마크다운: `react-markdown`
- 경로 별칭 `@` → `frontend/src` (`frontend/vite.config.ts`의 `resolve.alias`)
- 스크립트: `npm run dev` / `build`(`tsc -b && vite build`) / `lint`. 테스트 스크립트는 없습니다.
- 빌드 시 `vite-plugin-remove-console`이 console 로그를 제거합니다(`frontend/src/pages/Home/Home.tsx`만 예외). `rollup-plugin-visualizer`는 `open: true`라 빌드 후 `stats.html`이 열립니다.
- `manualChunks`로 `vendor`, `interview`, `mypage`, `cover-letter`, `cover-letter-analysis`, `corporate` 청크를 나눕니다.

## 2. 디렉터리 개요 (`frontend/src`)

| 폴더 | 한 줄 설명 | 상세 문서 |
|---|---|---|
| `main.tsx`, `App.tsx` | 진입점 / 루트 라우트 요소 | 아래 3장 |
| `routes/` | 라우터 정의 | `modules/routes.md` |
| `api/` | axios 인스턴스와 엔드포인트 함수 | `modules/api.md` |
| `hooks/` | react-query 훅, SSE 훅 등 | `modules/hooks.md` |
| `store/` | zustand 스토어 6개 파일 | `modules/store.md` |
| `types/` | API/스토어 타입 | `modules/types.md` |
| `components/` | 공용 컴포넌트, 레이아웃, 에러/로딩 | `modules/components.md` |
| `utils/`, `lib/` | 작은 유틸 | `modules/utils.md` |
| `pages/Interview` | 면접 연습 | `modules/pages-Interview.md` |
| `pages/CoverLetterAnalysis` | 자소서 작성 전 단계 마법사 | `modules/pages-CoverLetterAnalysis.md` |
| `pages/CoverLetter` | 자소서 편집 + AI 챗 | `modules/pages-CoverLetter.md` |
| `pages/Mypage` | 마이페이지 | `modules/pages-Mypage.md` |
| `pages/CorporateSearch`, `CorporateResearch`, `JobResearch` | 기업/직무 분석 | `modules/pages-Corporate.md` |
| `pages/Home`, `pages/Login`, `pages/Resume` | 아래 별도 설명 | - |
| `assets/`, `style/`, `index.css` | 이미지, 폰트(`style/fonts.css`), 전역 스타일 | - |

디자인 시스템 문서는 `frontend/docs/design-system.md`에 있습니다(이 문서에서는 내용을 검증하지 않았습니다).

## 3. 앱 부트스트랩

`frontend/src/main.tsx`
1. `QueryClient`를 만들고 기본 옵션을 `retry: 1`, `throwOnError: true`로 지정합니다. 쿼리 에러는 에러 바운더리로 던져집니다.
2. `ErrorBoundary`(fallback: `components/Error/RouterErrorHandler.tsx`) → `QueryClientProvider` → `Suspense`(`components/Loading/Loading.tsx`) → `RouterProvider` 순으로 감쌉니다.
3. `ReactQueryDevtools`는 주석 처리돼 있습니다.

`frontend/src/App.tsx` (라우트 `/`의 element, 모든 페이지의 부모)
- `addCookies()` 호출 (개발용 쿠키 주입, 6장 참고)
- 마운트 시 `userAuthApi.getLoginUserInfo()`(`GET /api/v1/auth/login`)로 로그인 여부 확인 → 성공하면 `useAuthStore`에 `isLoggedIn=true`, `userName=nickname`, 실패하면 `isLoggedIn=false`
- `isLoginAlert`가 true가 되면 토스트를 띄우고 `/login`으로 이동
- `useSSE(isLoggedIn)` 호출 (로그인 상태에서만 SSE 연결)
- `<Outlet />`과 `<Toaster />` 렌더링

## 4. 라우팅 (`frontend/src/routes/routes.tsx`)

루트 `/`(`App`, errorElement `RouterErrorHandler`) 아래에 레이아웃별로 묶여 있습니다.

| 레이아웃 | 경로 | 페이지 |
|---|---|---|
| `StandardLayout` (헤더, 폭 제한 없음) | `/cover-letter/:id` | `pages/CoverLetter/CoverLetter.tsx` |
| `DefaultLayout` (헤더 + `max-w-screen-xl`) | `/cover-letter` | `pages/CoverLetterAnalysis/CoverLetterAnalysis.tsx` |
| | `/corporate-search` | `pages/CorporateSearch/CorporateSearch.tsx` |
| | `/job-research/:id` | `pages/JobResearch/JobResearch.tsx` |
| | `/corporate-research/:id` | `pages/CorporateResearch/CorporateResearch.tsx` |
| | `/interview` + 자식 | `pages/Interview/pages/*` (아래 참고) |
| `BlankLayout` (헤더 없음, `<Outlet/>`만) | `/` | `pages/Home/Home.tsx` |
| | `/login` | `pages/Login/Login.tsx` |
| | `/mypage` + 자식 | `pages/Mypage/Mypage.tsx` |

`/interview` 자식: `result`, `result-list`, `prepare`, `select`, `cover-letter`, `practice`, `:category`(loader `categoryValidator` — `cs`/`cover-letter`/`personality`만 허용, 아니면 `/interview/select`로 redirect). 정적 경로가 `:category`보다 먼저 선언돼 있습니다.

`/mypage` 자식: `""`·`schedule`(둘 다 `ScheduleManager`), `cover-letter-list`, `bookmarks/companies`, `bookmarks/jobs`, `interviews-videos`, `account`, `my-companies`, `my-jobs`, `my-experience`, `my-project`, `interview-detail`.

참고할 점
- `LazyComponent` 래퍼(`Suspense` + `ErrorBoundary`)로 감싼 페이지만 코드 스플리팅됩니다. Interview 자식 페이지와 Mypage 자식 대부분은 정적 import입니다.
- `/cover-letter` 자식 `select-job`, `select-company`, `input-question`은 element 없이 선언만 돼 있고, 단계 전환은 URL이 아니라 `useState`(`nowStep`)로 합니다.
- `components/layouts/MainLayout.tsx`는 라우터에서 import되지 않습니다(사용처 grep 결과 없음).
- `pages/Resume/`은 라우트가 없고 `ExperienceForm`, `ProjectForm` 모달 폼만 Mypage와 CoverLetterAnalysis에서 import합니다.

## 5. 상태 관리

두 층으로 나뉩니다.

**서버 상태 — react-query** (`frontend/src/hooks/*.ts`). 훅이 `api/`의 함수를 감싸 `useQuery`/`useMutation`을 제공합니다. 다만 페이지 컴포넌트가 `@/api/*`를 직접 import해 `useQuery`를 쓰는 곳도 많습니다(`pages/CorporateResearch/CorporateResearch.tsx`, `pages/JobResearch/*`, `pages/Mypage/components/*`, `pages/CorporateSearch/CorporateSearch.tsx`). 새 코드는 어느 쪽이 해당 영역의 관례인지 확인하고 맞추세요.

**클라이언트 상태 — zustand** (`frontend/src/store/`)
- `userStore.ts` `useAuthStore`: `isLoggedIn`, `userName`, `isLoginAlert`
- `coverLetterStore.ts`: `useCoverLetterStore`(AI 챗 로그), `useCoverLetterInputStore`(자소서 생성 입력값, 문항 최대 10개)
- `coverLetterAnalysisStore.ts`: `useSelectCompanyStore`(선택 기업), `useSelectJobStore`(직무 카테고리)
- `interviewStore.ts` `useInterviewStore`: 면접 카테고리/유형/선택한 자소서 id
- `deviceStore.ts`: 카메라·마이크·스피커 장치 스토어 3개
- `scheduleStore.ts` `useScheduleStore`: 일정 입력 폼 값

면접 진행 데이터(질문 목록 등)는 스토어가 아니라 `navigate(..., { state })`의 location state로 전달됩니다(7.3 참고).

## 6. API 계층 (`frontend/src/api/`)

인스턴스는 `api/instance.ts`에 두 개, 별도로 `api/api.ts`에 하나가 있습니다.

| 인스턴스 | 파일 | 특징 |
|---|---|---|
| `authApi` | `api/instance.ts` | `withCredentials: true`. 대부분의 API가 사용. 401이면 `POST /api/v1/auth/refresh` 후 원 요청을 한 번 재시도, 재발급도 실패하면 `useAuthStore`에서 `isLoggedIn=false`, `isLoginAlert=true`로 만들어 `App.tsx`가 `/login`으로 보냄 |
| `plainApi` | `api/instance.ts` | 쿠키 없음. 401이면 `alert` 후 `/`로 이동. `frontend/src`에서 `instance.ts` 밖의 사용처는 발견되지 않음 |
| `api` | `api/api.ts` | `DEV`면 baseURL `""`(Vite 프록시), 아니면 `https://k12b105.p.ssafy.io`. 401이면 `alert` 후 `/login`으로 이동. `api/jobRoleAnalysisApi.ts`의 일부(북마크 조회 등)만 사용 |

- `instance.ts`의 `baseURL`은 `import.meta.env.BASE_URL`(Vite 기본값 `/`)입니다. 개발 시 `vite.config.ts`의 `/api` 프록시(→ `https://k12b105.p.ssafy.io`, 쿠키 도메인 재작성)를 타고, 배포 시에는 같은 origin을 가정합니다.
- 엔드포인트 파일: `companyApi.ts`, `corporateReport.ts`(기업분석), `jobRoleAnalysisApi.ts`, `coverLetterApi.ts`, `interviewApi.ts`(`interviewApi`, `interviewResultApi`), `mypageApi.ts`(마이페이지 목록/상세/토큰 등), `experienceApi.ts`, `projectApi.ts`, `scheduleApi.ts`, `userAuth.ts`.
- 모든 경로는 `/api/v1/...` 형태입니다. 예외로 SSE는 `/sse/subscribe`, `/sse/ack`를 씁니다.
- 개발용 인증: `utils/addCookies.ts`가 `NODE_ENV === "development"`일 때 `VITE_DEV_ACCESS_TOKEN`, `VITE_DEV_REFRESH_TOKEN` 환경변수를 `access_token`, `refresh_token` 쿠키로 심습니다. 환경변수 값은 저장소에 없으므로 팀에 문의해야 합니다.

## 7. 레이아웃과 공통 UI

- `components/layouts/`: `DefaultLayout`, `StandardLayout`(둘 다 `components/Common/Header.tsx` 포함), `BlankLayout`, 미사용 `MainLayout`
- `Header.tsx`: 스크롤 시 배경 변경. `isMinimize` prop이 true면 로그인 상태에 따라 토큰 수(`useGetToken`)와 `{userName}님 정보` 또는 `로그인` 링크를 보여주고, false면 상단 메뉴(`/corporate-search`, `/cover-letter`, `/interview` 등)를 보여줍니다. `DefaultLayout`/`StandardLayout`은 `<Header />`를 prop 없이 쓰므로 메뉴가 표시되고, `isMinimize={true}`는 `pages/Home/Home.tsx`가 직접 `<Header>`를 렌더링할 때만 씁니다(Home은 헤더 없는 `BlankLayout` 아래).
- 에러: `components/Error/RouterErrorHandler.tsx`(라우트/최상위 에러, 404·401·403·500 분기), `RenderErrorHandler.tsx`(`LazyComponent`의 fallback), `ErrorPage.tsx`
- 공용 컴포넌트: `Button.tsx`, `Modal.tsx`, `Avatar.tsx`, `CompanyCard.tsx`, `GradientCard.tsx`, `WaveAnimation.tsx`, `Common/{DetailModal,FormInput,Select}.tsx`, `ui/{input,sonner}.tsx`

## 8. 실시간 알림 (SSE) — `frontend/src/hooks/sse.ts`

`App.tsx`가 로그인 상태에서 `useSSE`를 호출하면 `EventSource("https://k12b105.p.ssafy.io/sse/subscribe")`로 연결합니다(URL이 하드코딩되어 환경별 분기 없음). 수신 이벤트:
- `company-analysis-completed` → 토스트 + `/corporate-research/{companyId}?openId={companyAnalysisId}` 이동 액션, `utils/sseAckHandler.ts`로 `/sse/ack` 전송
- `company-analysis-failed` → 실패 토스트
- `interview-feedback-completed` / `interview-feedback-failed` → `/mypage/interviews-videos` 이동 액션
- `ping` → 무시

주의: `interview-feedback-completed` 핸들러는 `sseAckHandler`에 이벤트 데이터가 아니라 `react-router`에서 import한 `data` 함수를 넘기고 있습니다(`hooks/sse.ts` 상단 import와 해당 핸들러). 의도한 동작인지 확인이 필요합니다.

## 9. 주요 사용자 흐름

### 9.1 로그인
1. `/login`(`pages/Login/Login.tsx`)의 Google 버튼이 `window.location.replace("https://k12b105.p.ssafy.io/oauth2/authorization/google")`로 이동합니다. 소셜 로그인은 백엔드 OAuth2가 처리하고, 프런트에는 콜백 라우트가 없습니다. (카카오 버튼은 주석 처리됨)
2. 앱이 다시 로드되면 `App.tsx`가 `GET /api/v1/auth/login`으로 세션을 확인하고 `useAuthStore`를 채웁니다.
3. 토큰 만료 시 `authApi` 인터셉터가 자동 재발급을 시도하고, 실패하면 `isLoginAlert`로 `/login` 이동을 유도합니다.
4. 로그아웃: `pages/Mypage/Mypage.tsx`의 `handleLogout`이 `POST /api/v1/auth/logout` 후(실패해도) 스토어를 비우고 `/`로 이동합니다.

### 9.2 기업/직무 분석
`/corporate-search`에서 기업 검색(디바운스 후 `corporateListApi`) → 기업 선택 시 `/corporate-research/:id`(기업분석 목록·생성·읽기) 또는 `/job-research/:id`(직무분석). 생성은 비동기로 처리되고 완료는 SSE 이벤트로 알려줍니다(8장). 자세한 내용은 `modules/pages-Corporate.md`.

### 9.3 자기소개서
1. `/cover-letter`(`CoverLetterAnalysis.tsx`)가 `nowStep` 상태로 4단계를 진행: 0 기업/직무 선택(`JobCompanyForm`) → 1 기업분석 선택 / 2 직무분석 선택(`ReportList`) → 3 문항 입력(`InputQuestion`). 다음 단계 진입 전 `hooks/stepValidationHook.ts`가 검증합니다(단계 0: 기업 선택 여부, 단계 1: 기업분석 선택 여부).
2. 입력값은 `useCoverLetterInputStore`, 선택 기업은 `useSelectCompanyStore`에 보관됩니다.
3. "초안 생성" → `InputQuestion.tsx`가 `useCreateCoverLetter`(`POST /api/v1/cover-letter`) 호출 → 성공 시 스토어들을 리셋하고 `navigate(`${data.coverLetterId}`)`로 `/cover-letter/:id` 이동.
4. `/cover-letter/:id`(`pages/CoverLetter/CoverLetter.tsx`): `useGetFirstCoverLetter`가 문항 id 목록(`GET /api/v1/cover-letter/{id}`)을 받고, 선택한 문항 번호의 내용(`GET /api/v1/cover-letter-content/{contentId}`)을 로드합니다. 오른쪽 AI 챗은 `useSendMessage`(`POST .../chat`)를 쓰며, 챗 로그는 `useCoverLetterStore`에 보관됩니다. 저장은 `useSaveCoverLetter`(PATCH), 완료는 `useCompleteCoverLetter`.

### 9.4 면접
1. `/interview/select`(`TypeSelectPage`)에서 유형 선택("선택 문항 연습"=`question`, "실전 모의 면접"=`practice`) → `useInterviewStore`에 저장 후 `CategorySelectModal` 열기.
2. 카테고리 선택(`cs` / `personality` / `cover-letter`):
   - `question` 유형: cs·personality는 `useSelectCategory`(`POST /api/v1/interview/select/{category}`) 성공 후 `/interview/{category}`(`SelectQuestionPage`)로 응답을 location state로 전달. cover-letter는 `/interview/cover-letter`(`CoverLetterQuestionPage`).
   - `practice` 유형: cs·personality는 바로 `/interview/prepare`, cover-letter는 자소서 선택 패널(`CoverLetterSelectionPanel`)을 엽니다.
3. 문항 선택 완료 → `/interview/prepare`(`PreparePage`)로 `state: response`와 함께 이동. `PreparePage`에서 카메라/마이크 장치를 고르고(`deviceStore`), 시작 버튼이 유형에 따라 분기합니다: `question`은 받은 state를 그대로, `practice`는 `useStartInterview`로 면접을 시작해 응답을 `/interview/practice`로 전달.
4. `/interview/practice`(`PracticeInterviewPage`)는 `location.state`(`StartInterviewResponse`)의 `questionList`를 순서대로 진행하며 `MediaRecorder`와 `hooks/cameraStream.ts`, `hooks/useAudioStream.ts`로 녹화합니다. 답변마다 `useCompleteQuestion`(멀티파트 `POST /api/v1/interview/practice/question`), 끝나면 `useCompleteInterview`(`POST .../practice/end`)와 `InterviewCompleteModal`.
5. 분석 결과는 비동기이고 SSE `interview-feedback-completed`로 알림이 오며, 토스트 액션이 `/mypage/interviews-videos`로 보냅니다. **다만 현재 해당 화면(`pages/Mypage/components/InterviewVideos.tsx`)은 "2차 배포에서 추후 추가" 안내 문구만 있는 플레이스홀더**이고, `MyInterviewDetail.tsx`(`/mypage/interview-detail`)와 `pages/Interview/pages/ResultList.tsx`(`/interview/result-list`)도 빈 플레이스홀더입니다. `pages/Interview/pages/ResultPage.tsx`는 API 연동 없이 하드코딩된 UI입니다. `hooks/interviewResultHook.ts`(`useGetInterviewResult` 등)와 `interviewResultApi`는 `frontend/src` 내 컴포넌트에서 import하는 곳이 없습니다.

주의: location state에 의존하므로 `/interview/practice`나 `/interview/prepare`를 새로고침/직접 접근하면 state가 없어 오류가 날 수 있습니다(`PracticeInterviewPage`는 `location.state`의 `questionList`를 바로 읽음).

### 9.5 마이페이지
`/mypage`(`Mypage.tsx`)가 사이드바 + `<Outlet/>` 구조. 일정(`ScheduleManager`, react-dnd 드래그 카드 + `Schedule/Calendar.tsx`), 자소서 목록, 북마크, 내 분석, 내 프로젝트/경험은 구현돼 있고, 면접 영상·계정(`Account`)·면접 상세는 플레이스홀더입니다. 상세는 `modules/pages-Mypage.md`.

## 10. 이슈 유형별 시작 위치

| 이슈 | 먼저 볼 곳 |
|---|---|
| 로그인/세션/401 | `App.tsx`, `api/instance.ts`, `store/userStore.ts`, `pages/Login/Login.tsx` |
| 알림(토스트) 문제 | `hooks/sse.ts`, `utils/sseAckHandler.ts` |
| 라우트 추가/수정 | `routes/routes.tsx`, `components/layouts/` |
| 자소서 생성 단계 | `pages/CoverLetterAnalysis/`, `store/coverLetterStore.ts`, `hooks/stepValidationHook.ts` |
| 자소서 편집/챗 | `pages/CoverLetter/`, `hooks/coverLetterHooks.ts`, `api/coverLetterApi.ts` |
| 면접 녹화/장치 | `pages/Interview/pages/PreparePage.tsx`, `PracticeInterviewPage.tsx`, `pages/Interview/hooks/`, `store/deviceStore.ts` |
| 새 API 추가 | `api/<도메인>Api.ts` → `hooks/<도메인>Hooks.ts` → 페이지 순 |
| 번들/빌드 | `frontend/vite.config.ts` |

## 11. 알아둘 점 (코드 읽으며 발견)

- `console.log`가 많이 남아 있지만 빌드 시 제거됩니다(Home 제외).
- `api/api.ts`, `plainApi`, `MainLayout`은 사용처가 거의 없거나 없습니다. 제거/통합 전에 grep으로 확인하세요.
- 쿼리 키 일부는 파라미터를 포함하지 않습니다(예: `hooks/coverLetterHooks.ts`의 `["cover-letter-status"]`는 `coverLetterId`가 키에 없음). 서로 다른 자소서 간 캐시가 섞일 수 있어 관련 이슈에서 의심해 볼 만합니다.
- 헤더에서 `Header.tsx`의 `console.log(location)`이 렌더마다 실행됩니다(프로덕션 빌드에서는 제거).
