# Hello Job Frontend 아키텍처

> 대상: 이슈를 처음 받은 새 팀원. 모든 경로는 저장소 루트 기준이며, 직접 코드를 읽고 확인한 내용만 적었습니다.
> 모듈별 상세는 [`modules/`](./modules) 참고.

## 1. 기술 스택 (`frontend/package.json`)

React 19 + TypeScript + Vite 6, React Router 7(`react-router`), TanStack Query 5(서버 상태), Zustand 5(클라이언트 상태), axios, Tailwind CSS 4, sonner(토스트), react-hook-form, react-markdown, framer-motion.
스크립트: `npm run dev` / `build`(`tsc -b && vite build`) / `lint`. **테스트 러너는 없습니다.**

## 2. 디렉터리 지도 (`frontend/src`)

| 경로 | 역할 | 상세 문서 |
|---|---|---|
| `frontend/src/main.tsx`, `App.tsx` | 앱 진입점, 루트 라우트 | (아래 3절) |
| `frontend/src/routes/` | 라우터 정의 | [routes](modules/routes.md) |
| `frontend/src/pages/` | 화면 (기능별 폴더) | [Interview](modules/Interview.md), [CoverLetter](modules/CoverLetter.md), [CoverLetterAnalysis](modules/CoverLetterAnalysis.md), [Mypage](modules/Mypage.md), [CorporateResearch](modules/CorporateResearch.md) |
| `frontend/src/components/` | 공용 컴포넌트·레이아웃·에러/로딩 | [components](modules/components.md) |
| `frontend/src/api/` | axios 인스턴스 + 엔드포인트 함수 | [api](modules/api.md) |
| `frontend/src/hooks/` | React Query 훅, SSE 훅 | [hooks](modules/hooks.md) |
| `frontend/src/store/` | Zustand 스토어 | [store](modules/store.md) |
| `frontend/src/types/` | 요청/응답·스토어 타입 | [types](modules/types.md) |
| `frontend/src/utils/` | 쿠키, 날짜, SSE ack | [utils](modules/utils.md) |
| `frontend/src/lib/utils.ts` | `cn()` (clsx + tailwind-merge) | – |
| `frontend/src/style/fonts.css`, `index.css` | 전역 스타일/폰트 | – |
| `frontend/docs/design-system.md` | 디자인 시스템(컬러 등) | – |

별칭: `@` → `frontend/src` (`frontend/vite.config.ts`).

문서 모듈이 없는 pages 폴더(작아서 여기서 요약):
- `frontend/src/pages/Home/Home.tsx` (+`components/LocateBtn.tsx`): 랜딩. `/corporate-search`, `/cover-letter`로 링크.
- `frontend/src/pages/Login/Login.tsx`: 구글 로그인 버튼 → 백엔드 OAuth 주소로 이동(4절).
- `frontend/src/pages/CorporateSearch/`: 기업 검색, `components/SelectModal.tsx`에서 기업분석/직무분석 페이지로 이동.
- `frontend/src/pages/JobResearch/`: 직무분석 조회/생성/수정(`components/CreateJob.tsx`, `JobEdit.tsx`, `ReadJob.tsx` 등).
- `frontend/src/pages/Resume/`: `ExperienceForm.tsx`, `ProjectForm.tsx`. **독립 페이지가 아니라** 마이페이지와 자소서 문항 입력(`QuestionItem.tsx`)에서 불러 쓰는 폼입니다.

## 3. 앱 부팅과 전역 처리

`frontend/src/main.tsx`
1. `ErrorBoundary`(`RouterErrorHandler`) → `QueryClientProvider` → `Suspense(Loading)` → `RouterProvider`.
2. QueryClient 기본값: `retry: 1`, `throwOnError: true` — 쿼리 에러는 가까운 ErrorBoundary로 던져집니다. 컴포넌트에서 `isError`만 보고 처리하려면 이 옵션을 감안해야 합니다.
3. ReactQueryDevtools는 주석 처리됨.

`frontend/src/App.tsx` (루트 라우트 element, `<Outlet/>` + `<Toaster/>`)
- `addCookies()`: 개발 모드에서만 `VITE_DEV_ACCESS_TOKEN`/`VITE_DEV_REFRESH_TOKEN`을 쿠키로 심음 (`frontend/src/utils/addCookies.ts`).
- 마운트 시 `userAuthApi.getLoginUserInfo()`(`GET /api/v1/auth/login`) 호출 → 성공하면 `isLoggedIn=true`, `userName=nickname`, 실패하면 `isLoggedIn=false`.
- `isLoginAlert`가 true가 되면 토스트 + `/login`으로 navigate (강제 리다이렉트 대신 이 플래그 사용).
- `useSSE(isLoggedIn)`: 로그인 상태에서만 SSE 연결.

## 4. 라우팅 (`frontend/src/routes/routes.tsx`)

`createBrowserRouter`, 루트 `/` → `App`(`errorElement: RouterErrorHandler`). 하위는 **레이아웃별 그룹**입니다.

| 레이아웃 (`frontend/src/components/layouts/`) | 포함 경로 |
|---|---|
| `StandardLayout` (Header, 전체 폭) | `cover-letter/:id` (자소서 작성/AI 채팅) |
| `DefaultLayout` (Header + `max-w-screen-xl`) | `cover-letter`, `corporate-search`, `job-research/:id`, `corporate-research/:id`, `interview/*` |
| `BlankLayout` (헤더 없음, Outlet만) | `""`(Home), `login`, `mypage/*` |

- `MainLayout.tsx`는 저장소 내 어디에서도 import되지 않습니다(미사용).
- 페이지는 `LazyComponent`(= `lazy` + `Suspense` + `ErrorBoundary(RenderErrorHandler)`)로 감쌉니다. Interview 하위 페이지와 Mypage 하위 대부분은 lazy가 아닌 직접 import입니다. `Home`, `Login`도 직접 import 후 `LazyComponent`로만 감쌉니다.
- `cover-letter`(분석 선택 단계)는 자식 라우트 `select-job/select-company/input-question`이 선언돼 있지만 element가 없습니다. 단계 전환은 URL이 아닌 **컴포넌트 state(`nowStep`)**로 합니다(`frontend/src/pages/CoverLetterAnalysis/CoverLetterAnalysis.tsx`).
- `interview/:category`에는 `loader: categoryValidator`(`frontend/src/pages/Interview/util/validRouteCategory.ts`)가 있어 `cs | cover-letter | personality` 외에는 `/interview/select`로 리다이렉트합니다.
- `Header.tsx`가 `/resume` 링크를 갖고 있지만 `routes.tsx`에 해당 경로가 없습니다(현재 404). 면접 링크는 주석 처리돼 있습니다.
- Vite 번들 분할: `vite.config.ts`의 `manualChunks`가 `pages/Interview`, `Mypage`, `CoverLetter`, `CoverLetterAnalysis`, `CorporateResearch|Search`를 각각 청크로 분리 (폴더 이름을 바꾸면 이 조건도 같이 수정).

### 전체 경로 요약
```
/                         Home
/login                    Login
/corporate-search         기업 검색 → SelectModal → /corporate-research/:id, /job-research/:id
/corporate-research/:id   기업분석 (?openId=<분석ID> 로 특정 분석 자동 열기)
/job-research/:id         직무분석
/cover-letter             기업/직무 선택 → 문항 입력 (단계형)
/cover-letter/:id         자소서 에디터 + AI 채팅 (:id = coverLetterId)
/interview/select         면접 유형 선택
/interview/:category      질문 선택 (cs | cover-letter | personality)
/interview/cover-letter   자소서 기반 질문 생성/선택
/interview/prepare        장치 점검/면접 시작
/interview/practice       면접 진행(녹화)
/interview/result, result-list   결과 (result-list는 5줄짜리 스텁)
/mypage/...               schedule(기본), cover-letter-list, bookmarks/companies, bookmarks/jobs,
                          interviews-videos, account, my-companies, my-jobs, my-experience,
                          my-project, interview-detail
```

## 5. 상태 관리

두 층으로 나뉩니다.
- **서버 상태 → TanStack Query**: `frontend/src/hooks/*Hooks.ts`에서 `useQuery/useMutation`으로 래핑. 컴포넌트는 `api/`를 직접 부르기보다 이 훅을 씁니다(예외: `Interview/components/CoverLetterSelectionPanel.tsx`가 `getCoverLetterList`로 `useInfiniteQuery`를 직접 구성).
- **클라이언트 상태 → Zustand** (`frontend/src/store/`):
  - `userStore.ts` `useAuthStore`: `isLoggedIn`, `userName`, `isLoginAlert`
  - `coverLetterStore.ts`: `useCoverLetterStore`(AI 채팅 로그), `useCoverLetterInputStore`(자소서 생성 입력 폼, 문항 최대 10개)
  - `coverLetterAnalysisStore.ts`: 선택된 기업/직무(`useSelectCompanyStore` 등)
  - `interviewStore.ts`: 선택한 카테고리·면접 유형·자소서 ID
  - `deviceStore.ts`: 카메라/마이크/스피커 장치 목록과 선택값
  - `scheduleStore.ts`: 일정 입력 폼
- 페이지 간 임시 데이터는 `navigate(path, { state })`로도 전달합니다(면접 시작 응답 → `/interview/prepare`, `/interview/practice`).

## 6. API 계층 (`frontend/src/api/`)

- `instance.ts`: `plainApi`(쿠키 없음), `authApi`(`withCredentials: true`). `baseURL`은 `import.meta.env.BASE_URL`. **대부분의 API 모듈은 `authApi`를 사용**합니다.
  - `authApi` 응답 인터셉터: 401이면 `POST /api/v1/auth/refresh` 후 원 요청 재시도(`_retry` 플래그, refresh URL 자체는 제외). refresh 실패 또는 이후 401 → `useAuthStore`의 `isLoggedIn=false`, `isLoginAlert=true` → `App.tsx`가 로그인 페이지로 이동.
  - `plainApi` 인터셉터: 401이면 alert 후 `/`로 이동(개발자용 경고 성격).
- `api.ts`: 또 다른 axios 인스턴스(`api`). `baseURL`이 dev에서는 `""`, 아니면 `https://k12b105.p.ssafy.io`이고 401이면 `/login`으로 이동. 현재 `jobRoleAnalysisApi.ts`의 북마크 조회 한 곳에서만 사용 → 새 코드는 `authApi`를 쓰는 것이 일관됩니다.
- 도메인별 파일: `userAuth`, `companyApi`, `corporateReport`, `jobRoleAnalysisApi`, `coverLetterApi`, `experienceApi`, `projectApi`, `scheduleApi`, `interviewApi`, `mypageApi`. 모두 `/api/v1/...` 경로.
- 개발 서버 프록시: `vite.config.ts`의 `/api` → `https://k12b105.p.ssafy.io` (쿠키 도메인/경로 재작성 포함).

### 새 API 추가 절차
1. `frontend/src/types/`에 요청/응답 타입 → 2. `frontend/src/api/<도메인>Api.ts`에 함수 → 3. `frontend/src/hooks/<도메인>Hooks.ts`에 `useQuery/useMutation` → 4. 페이지에서 훅 사용.

## 7. 실시간 알림 (SSE)

`frontend/src/hooks/sse.ts`: 로그인 시 `EventSource("https://k12b105.p.ssafy.io/sse/subscribe")`(절대 URL 하드코딩). 수신 이벤트:
- `company-analysis-completed` → 토스트(“보러가기” → `/corporate-research/{companyId}?openId={companyAnalysisId}`) + `sseAckHandler`로 `POST /sse/ack`
- `company-analysis-failed`, `interview-feedback-failed` → 실패 토스트
- `interview-feedback-completed` → 토스트(→ `/mypage/interviews-videos`) + ack
- `ping`
- 주의: 마지막 ack 호출에 넘기는 `data`는 이 파일 상단에서 `react-router`에서 import한 `data` 함수로 보이며(이벤트 페이로드를 파싱한 값이 아님), ack 페이로드가 의도와 다를 가능성이 있습니다. 이 영역 이슈를 받으면 먼저 확인하세요.

## 8. 주요 사용자 흐름

### 8.1 로그인
1. `/login` (`pages/Login/Login.tsx`)에서 Google 버튼 → `window.location.replace("https://k12b105.p.ssafy.io/oauth2/authorization/google")` (백엔드 OAuth, 쿠키로 토큰 발급).
2. 앱 로드 시 `App.tsx`가 `GET /api/v1/auth/login`으로 로그인 확인 → `useAuthStore` 갱신.
3. 토큰 만료 시 `authApi` 인터셉터가 refresh, 실패하면 `isLoginAlert`로 로그인 안내.
4. 로그아웃 API는 `userAuthApi.logout`(`POST /api/v1/auth/logout`). 호출 위치는 `frontend/src/pages/Mypage/Mypage.tsx`(48행 부근)입니다.

### 8.2 기업/직무 분석
`/corporate-search`(`CorporateSearch.tsx`) → `SelectModal`에서 기업분석 또는 직무분석 선택 → `/corporate-research/:id`(`CorporateResearch.tsx`, 생성/조회, SWOT·뉴스·공시 카드) / `/job-research/:id`(`JobResearch.tsx`). 기업 분석은 비동기 생성이고 완료는 SSE로 알려줍니다. 분석 본문 문자열은 `hooks/researchParseHook.ts`의 `parseData`로 `((제목))`, `(소제목) : {내용}` 형식을 파싱합니다.

### 8.3 자기소개서
1. `/cover-letter`(`pages/CoverLetterAnalysis/CoverLetterAnalysis.tsx`): `nowStep` 0 기업/직무 선택(`JobCompanyForm`) → 1·2 기업분석/직무분석 선택(`ReportList`) → 3 문항 입력(`InputQuestion/`). 단계 검증은 `hooks/stepValidationHook.ts`.
2. 입력값은 `useCoverLetterInputStore`에 모이고, `InputQuestion.tsx`가 `useCreateCoverLetter`(`POST /api/v1/cover-letter`) 호출 → 응답의 `coverLetterId`로 `navigate`(상대경로, `/cover-letter/:id`).
3. `/cover-letter/:id`(`pages/CoverLetter/CoverLetter.tsx`): `useGetFirstCoverLetter`가 문항 ID 목록 → 선택 문항 내용을 연쇄 조회. 오른쪽 `CoverLetterEditor`, `InputChat`으로 AI 채팅(`useSendMessage` → `POST /api/v1/cover-letter-content/{id}/chat`), 문항 전환은 `QuestionStep`, 저장은 `useSaveCoverLetter`, 완료는 `completeCoverLetter`. 채팅 로그는 `useCoverLetterStore`.
4. 작성 후 목록/열람은 마이페이지 `cover-letter-list`.

### 8.4 면접
`/interview/select`(`TypeSelectPage`: 유형 선택 → `useInterviewStore`) → `CategorySelectModal`(카테고리 선택, `POST /api/v1/interview/select/{category}`) → `/interview/:category`(`SelectQuestionPage`) 또는 `/interview/cover-letter`(`CoverLetterQuestionPage`: 질문 생성·저장) → 질문 확정 응답을 `state`로 들고 `/interview/prepare`(`PreparePage`: 카메라/마이크/스피커 점검, `useStartInterview`) → `/interview/practice`(`PracticeInterviewPage`: 녹화, 질문별 `useCompleteQuestion`이 영상/음성 FormData 업로드) → `InterviewCompleteModal`(`useCompleteInterview`) → 홈 또는 `/mypage/interviews-videos`. 결과 분석은 서버 비동기이며 SSE `interview-feedback-*`로 알림.

### 8.5 마이페이지
`/mypage`(`Mypage.tsx`)가 사이드 메뉴 + `<Outlet/>`. 일정(캘린더), 자소서 목록, 북마크, 면접 영상, 계정, 내 기업/직무분석, 경험/프로젝트 관리. 자세한 내용은 [Mypage](modules/Mypage.md).

## 9. 에러·로딩 처리
- 라우터 에러: `components/Error/RouterErrorHandler.tsx`(`useRouteError`, 404/401/403/500 분기, 공통 UI `ErrorPage.tsx`)
- 렌더링 에러: `RenderErrorHandler.tsx` (`LazyComponent` 안 ErrorBoundary)
- 로딩: `components/Loading/Loading.tsx`

## 10. 알아둘 점 (코드에서 확인된 것)
- 백엔드 호스트(`https://k12b105.p.ssafy.io`)가 `sse.ts`, `Login.tsx`, `api.ts`, `vite.config.ts`에 하드코딩돼 있음.
- 프로덕션 빌드에서는 `vite-plugin-remove-console`이 `console.*`을 제거(`Home.tsx`만 예외). 코드에 `console.log`가 많은 이유.
- `vite.config.ts`의 `rollup-plugin-visualizer`가 `open: true`라 `npm run build` 시 브라우저가 열림.
- `Login.tsx`의 이미지 경로가 `../../src/assets/google-icon.svg`로 되어 있어 import가 아닌 문자열 경로입니다.
