# Hello Job — Frontend 아키텍처

> 이슈를 받았을 때 "어느 파일부터 열어야 하는가"를 빠르게 찾기 위한 지도입니다.
> 모든 경로는 저장소 루트 기준이며, 직접 코드를 읽어 확인한 내용만 적었습니다.
> 폴더별 상세는 `modules/` 아래 문서를 참고하세요.

## 1. 기술 스택 (`frontend/package.json`)

- React 19 + TypeScript + Vite 6 (`frontend/vite.config.ts`)
- 라우팅: `react-router` v7 (`createBrowserRouter`)
- 서버 상태: `@tanstack/react-query` v5
- 클라이언트 상태: `zustand` v5
- HTTP: `axios`
- 스타일: Tailwind CSS v4 (`@tailwindcss/vite`), `tw-animate-css`, shadcn 스타일 헬퍼(`frontend/components.json`, `cn()`)
- 기타: `react-hook-form`(`pages/CorporateResearch/components/CreateCorporate.tsx`, `ToggleInput.tsx`에서 사용. 다른 폼은 `useState` 기반), `sonner`(토스트), `react-error-boundary`, `framer-motion`, `react-icons`, `react-spinners`
- 경로 별칭: `@/` → `frontend/src/` (`frontend/vite.config.ts`, `frontend/tsconfig.app.json`)
- 스크립트: `npm run dev | build | lint | preview` (`frontend/package.json`). 테스트 스크립트/테스트 파일은 없습니다.

디자인 토큰(색상, 타이포)은 `frontend/docs/design-system.md`와 `frontend/src/index.css`(`@theme inline`)에 있습니다.

## 2. 디렉터리 개요

```
frontend/
├─ vite.config.ts            # 별칭(@), /api 프록시, 빌드 옵션
├─ .env.sample               # API_URL, VITE_DEV_ACCESS_TOKEN, VITE_DEV_REFRESH_TOKEN
├─ docs/design-system.md     # 디자인 시스템
└─ src/
   ├─ main.tsx               # 진입점: ErrorBoundary > QueryClientProvider > Suspense > RouterProvider
   ├─ App.tsx                # 루트 라우트 element: 로그인 확인, 로그아웃 토스트, <Outlet/>, <Toaster/>
   ├─ routes/routes.tsx      # 라우트 테이블 전체
   ├─ api/                   # axios 인스턴스 + 도메인별 API 함수
   ├─ hooks/                 # react-query 훅 (일부 도메인만)
   ├─ store/                 # zustand 스토어
   ├─ types/                 # API/스토어 타입
   ├─ components/            # 공용 컴포넌트, 레이아웃, 에러/로딩
   ├─ pages/                 # 화면(라우트 단위) 폴더
   ├─ utils/addCookies.ts    # 개발용 인증 쿠키 주입
   ├─ lib/utils.ts           # cn() (clsx + tailwind-merge)
   ├─ style/fonts.css        # @font-face
   └─ assets/                # google-icon.svg, kakao-icon.svg
```

모듈 문서: [api](modules/api.md) · [components](modules/components.md) · [hooks](modules/hooks.md) · [lib](modules/lib.md) · [pages](modules/pages.md) · [routes](modules/routes.md) · [store](modules/store.md) · [style](modules/style.md) · [types](modules/types.md) · [utils](modules/utils.md)

## 3. 앱 부팅 순서

1. `frontend/src/main.tsx`
   - `QueryClient` 기본값: `retry: 1`, `throwOnError: true` → **쿼리 에러는 컴포넌트 렌더 중 throw 되어 가장 가까운 ErrorBoundary로 올라갑니다.**
   - 바깥부터 `ErrorBoundary(RouterErrorHandler)` → `QueryClientProvider` → `Suspense(Loading)` → `RouterProvider(router)`.
2. `frontend/src/routes/routes.tsx`의 `router`가 `/`에 `App`을 루트 element로 둡니다.
3. `frontend/src/App.tsx`
   - `addCookies()` 호출(개발 모드에서만 쿠키 주입, `frontend/src/utils/addCookies.ts`).
   - 마운트 시 `userAuthApi.getLoginUserInfo()`(`GET /api/v1/auth/login`)로 로그인 여부 확인 → 성공하면 `useAuthStore`에 `isLoggedIn=true`, `userName=nickname`.
   - `isLoginAlert`가 true가 되면 "현재 로그아웃 상태입니다" 토스트(로그인 이동 버튼 포함)를 띄운 뒤 플래그를 끕니다.
   - `<Outlet/>`과 `<Toaster/>`를 렌더합니다.

## 4. 라우팅 (`frontend/src/routes/routes.tsx`)

`App` 아래에 두 레이아웃 그룹이 있습니다.

| 그룹 | 레이아웃 | 경로 | 화면 |
|---|---|---|---|
| 헤더 있음 | `DefaultLayout` (`frontend/src/components/layouts/DefaultLayout.tsx`) | `/cover-letter` (+ 자식 `select-job`, `select-company`, `input-question`) | `pages/CoverLetterAnalysis/CoverLetterAnalysis.tsx` (lazy) |
| | | `/cover-letter/:id` | `pages/CoverLetter/CoverLetter.tsx` |
| | | `/corporate-search` | `pages/CorporateSearch/CorporateSearch.tsx` |
| | | `/job-research/:id` | `pages/JobResearch/JobResearch.tsx` |
| | | `/corporate-research/:id` | `pages/CorporateResearch/CorporateResearch.tsx` |
| 헤더 없음 | `BlankLayout` (`<Outlet/>`만 렌더) | `/` | `pages/Home/Home.tsx` |
| | | `/login` | `pages/Login/Login.tsx` |
| | | `/mypage` + 자식 | `pages/Mypage/Mypage.tsx` |

`/mypage` 자식: `""`·`schedule`(Schedule), `cover-letter-list`, `bookmarks/companies`, `bookmarks/jobs`, `interviews-videos`, `account` (모두 `pages/Mypage/components/`).

특징/주의:
- `/cover-letter`, `/cover-letter/:id`, `/job-research/:id`, `/corporate-research/:id`는 `SuspenseWrapper` + `ErrorBoundary(RenderErrorFallback)`로 감싸져 있습니다. 나머지 화면은 감싸지 않습니다.
- `:id` 경로에서 `/job-research/:id`, `/corporate-research/:id`의 `id`는 **회사 ID**(`companyId`)입니다 (`pages/CorporateSearch/components/SelectModal.tsx`에서 `corporateId`로 링크 생성).
- `/cover-letter`의 자식 라우트(`select-job` 등)는 element가 없고, 같은 컴포넌트가 `useLocation().pathname`으로 현재 단계를 판단합니다.
- `Header`(`frontend/src/components/Common/Header.tsx`)에는 `/resume`, `/job-analysis`, `/interview` 링크가 있으나 **`routes.tsx`에 해당 라우트는 없습니다.** (`MainLayout.tsx`도 정의만 있고 라우트에서 쓰이지 않습니다.)
- 라우터 에러는 `RouterErrorHandler`(`frontend/src/components/Error/RouterErrorHandler.tsx`), 렌더 에러는 `RenderErrorHandler.tsx`가 처리하고 둘 다 `ErrorPage.tsx`를 사용합니다.

## 5. 상태 관리

서버 상태와 클라이언트 상태를 분리합니다.

**서버 상태 — React Query**
- 훅 모음: `frontend/src/hooks/*.ts` (회사/자소서/경험/프로젝트/직무분석 북마크).
- 일부 화면은 훅을 거치지 않고 컴포넌트 안에서 직접 `useQuery`/`useMutation`을 씁니다: `pages/CorporateSearch/CorporateSearch.tsx`, `pages/JobResearch/JobResearch.tsx`, `pages/CorporateResearch/CorporateResearch.tsx`, `.../components/ReadCorporate.tsx`, `ReadJob.tsx`, `CreateCorporate.tsx`, `CreateJob.tsx`. 새 코드는 `hooks/`에 두는 쪽이 기존 규칙에 가깝지만, 두 방식이 혼재해 있습니다.
- 북마크 토글 후에는 `invalidateQueries`로 `corporateReportDetail`/`corporateReportList`, `jobRoleDetail`/`jobRoleList` 키를 갱신합니다 (`ReadCorporate.tsx`, `ReadJob.tsx`). 단 `JobResearch.tsx`의 목록 쿼리 키는 `jobResearchList`라서 `jobRoleList`와 일치하지 않습니다.

**클라이언트 상태 — Zustand (`frontend/src/store/`)**
- `userStore.ts` — `useAuthStore`: `isLoggedIn`, `userName`, `isLoginAlert`
- `coverLetterAnalysisStore.ts` — `useSelectCompanyStore`(선택한 기업), `useSelectJobStore`(직무 카테고리)
- `coverLetterStore.ts` — `useCoverLetterStore`(첨삭 챗 로그), `useCoverLetterInputStore`(자소서 생성 입력: 기업분석/직무분석 ID, 제목, 문항 배열 최대 10개)
- 스토어 타입은 `frontend/src/types/coverLetterStoreTypes.ts`. `useAuthStore`와 `JobRole` 타입은 스토어 파일 안에 직접 정의되어 있습니다.
- 컴포넌트 밖(axios 인터셉터)에서는 `useAuthStore.getState()`로 접근합니다 (`frontend/src/api/instance.ts`).

## 6. API 계층 (`frontend/src/api/`)

| 파일 | 역할 |
|---|---|
| `instance.ts` | `plainApi`(쿠키 없음), `authApi`(`withCredentials: true`) 생성 + 응답 인터셉터. **새 API는 `authApi`를 사용하는 것이 기본 패턴.** |
| `api.ts` | 별도 `api` 인스턴스(개발은 baseURL `""`, 운영은 하드코딩 `https://k12b105.p.ssafy.io`). 401이면 `alert` 후 `/login`으로 이동. 현재 `jobRoleAnalysisApi.ts`의 `getJobBookMarks`만 사용. |
| `userAuth.ts` | `GET /api/v1/auth/login`, `POST /api/v1/auth/logout` |
| `companyApi.ts` | `/api/v1/company/search`, `/api/v1/company-analysis/all-analysis`, `/bookmark` |
| `corporateReport.ts` | 기업 검색, 기업분석 목록/상세/생성, 북마크 추가/삭제 (`/api/v1/company-analysis/...`) |
| `jobRoleAnalysisApi.ts` | 직무분석 상세/목록/생성, 북마크 (`/api/v1/job-role-analysis/...`) |
| `coverLetterApi.ts` | 자소서 생성/조회/상태/문항 저장/삭제/챗 (`/api/v1/cover-letter`, `/cover-letter-content/...`) |
| `experienceApi.ts`, `projectApi.ts` | 경험/프로젝트 CRUD (`/api/v1/experience`, `/api/v1/project`) |

인증 처리 (`instance.ts`의 `authApi` 응답 인터셉터):
1. 401 응답 && `_retry` 아님 && 요청이 `/api/v1/auth/refresh`가 아님 → `POST /api/v1/auth/refresh` 후 원래 요청을 재시도.
2. 재발급 실패 → `useAuthStore`에서 `isLoggedIn=false`, `isLoginAlert=true` (강제 이동 대신 토스트로 안내; `App.tsx`가 표시).
3. 그 외 상태 코드(400/403/404/413/422)는 `console.error`만 하고 에러를 다시 reject.
- `plainApi`에서 401이 오면 `alert` 후 `window.location.replace("/")` — 인증이 필요한 API를 `plainApi`로 호출했다는 개발자 실수를 알리는 용도입니다.
- 두 인스턴스의 `baseURL`은 `import.meta.env.BASE_URL`(Vite의 base, 기본 `/`)입니다. 개발 서버는 `vite.config.ts`의 프록시(`/api` → `https://k12b105.p.ssafy.io`, 쿠키 도메인/경로 재작성)를 통해 백엔드와 통신합니다.
- 프로덕션 빌드는 `terserOptions.compress.drop_console: true` 설정이 있습니다(`vite.config.ts`). 다만 `build` 스크립트의 minifier 설정은 따로 확인하지 못했습니다.

## 7. 레이아웃

- `frontend/src/components/layouts/DefaultLayout.tsx`: `<Header/>` + `<main className="grow max-w-screen-xl mx-auto w-full">` + `<Outlet/>`
- `frontend/src/components/layouts/BlankLayout.tsx`: `<Outlet/>`만
- `Home.tsx`는 자체적으로 `<Header isMinimize />`와 `WaveAnimation`을 렌더합니다 (BlankLayout 하위).
- `Mypage.tsx`는 자체 사이드바 + `<Outlet/>` 구조입니다.
- `Header`: `isMinimize`면 로그인 버튼/`{userName}님 정보`, 아니면 메뉴 목록.

## 8. 주요 사용자 흐름

### 8.1 로그인 / 인증
1. `/login` (`pages/Login/Login.tsx`): "Google 로그인" 클릭 → `window.location.replace("https://k12b105.p.ssafy.io/oauth2/authorization/google")`(하드코딩된 백엔드 URL로 OAuth 시작). "카카오 로그인" 버튼은 핸들러가 없습니다. "비회원으로 서비스 이용하기"는 `/`로 이동합니다.
2. OAuth 완료 후 백엔드가 쿠키(access/refresh token)를 설정한다고 가정한 구조입니다(클라이언트 코드에서는 쿠키를 직접 다루지 않음. 개발 모드만 `utils/addCookies.ts`가 `VITE_DEV_*` 토큰을 쿠키로 심음).
3. `App.tsx`가 마운트될 때 로그인 확인 → `useAuthStore` 갱신 → `Header`가 `userName`을 표시.
4. 토큰 만료 시 `authApi` 인터셉터가 자동 재발급, 실패 시 토스트로 로그인 유도.
5. 로그아웃: `pages/Mypage/Mypage.tsx`의 `handleLogout` → `POST /api/v1/auth/logout` → (성공/실패 무관) 스토어 초기화 후 `/`로 이동.

### 8.2 기업/직무 분석
1. `/corporate-search` (`CorporateSearch.tsx`): 검색어로 `GET /api/v1/company/search` → 회사 카드(`GradientCard`/`CompanyCard`) 클릭 → `SelectModal`에서 "기업 분석" 또는 "직무 분석" 선택.
2. `/corporate-research/:id` (`CorporateResearch.tsx`): 해당 회사의 분석 리포트 목록(`CorporateReportCard`) → 카드 클릭 시 `DetailModal`에서 `ReadCorporate`(상세, 북마크 토글), 생성 시 `CreateCorporate`.
3. `/job-research/:id` (`JobResearch.tsx`): 같은 구조로 `JobResearchCard`, `ReadJob`, `CreateJob`.
4. 북마크한 분석은 자기소개서 작성 단계(8.3)에서 선택 대상이 됩니다.

### 8.3 자기소개서 작성
`/cover-letter` 단계형 화면 (`pages/CoverLetterAnalysis/CoverLetterAnalysis.tsx`, 컴포넌트명은 `CoverLetter`). `stepUrl` 배열로 단계와 URL을 매핑:

| 단계 | URL | 렌더링 | 상태 |
|---|---|---|---|
| 0 기업/직무 선택 | `/cover-letter` | `components/JobCompanyForm.tsx` → `SearchInputModal/CompanySearch.tsx`(기업 검색, 300ms 디바운스, `useGetCompanies`), `JobSearch.tsx`(직무 카테고리) | `useSelectCompanyStore` |
| 1 기업분석 선택 | `/cover-letter/select-company` | `components/ReportList.tsx` (`useGetCompanyBookMarks`) | `useCoverLetterInputStore.companyAnalysisId` |
| 2 직무분석 선택 | `/cover-letter/select-job` | `ReportList.tsx` (`useGetJobBookMarks`) | `jobRoleAnalysisId` |
| 3 문항 입력 | `/cover-letter/input-question` | `InputQuestion/InputQuestion.tsx` + `QuestionItem.tsx`, 경험/프로젝트 연결은 `SelectModal/SelectModal.tsx`, 신규 등록은 `pages/Resume/ExperienceForm.tsx`·`ProjectForm.tsx` | `inputData.contents` |

- 제목 입력 후 "초안 생성" → `useCreateCoverLetter` → `POST /api/v1/cover-letter` (`InputQuestion.tsx`의 `handleComplete`).
- `LetterStep.tsx`의 "이전/다음" 버튼은 현재 `onClick`이 없고, 단계 박스 클릭(`handleStep`)으로만 이동합니다. 4번째(`/cover-letter/1`, "초안입력")는 하드코딩된 ID `1`입니다. 생성 성공 후 `/cover-letter/:id`로 이동하는 코드는 확인되지 않았습니다.

### 8.4 자기소개서 첨삭 (`/cover-letter/:id`)
`pages/CoverLetter/CoverLetter.tsx`:
- `useParams`의 `id` = 자소서 ID. `useGetCoverLetterContentIds`(문항 ID 목록) → 첫 문항 선택 → `useGetCoverLetter`(문항 상세) + `useGetContentStatus`(문항별 상태 `PENDING/IN_PROGRESS/COMPLETED`).
- 좌측 챗(`InputChat.tsx`, 상태는 `useCoverLetterStore.chatLog`), 가운데 에디터(`CoverLetterEditor.tsx`), 우측 문항 선택(`QuestionStep.tsx`).
- 메시지 전송: `useSendMessage`(`POST /api/v1/cover-letter-content/{id}/chat`) 성공 시 `addAiMessage(data.aiMessage)`. 전송 중 여부는 `useIsMutating({ mutationKey: ["send-message"] })`로 판단(`sendLoading`).
- 저장: `useSaveCoverLetter`(`PATCH /api/v1/cover-letter-content/{id}`), 문항 전환 시 자동 저장(`onSaveContent("changeStep")`).

### 8.5 마이페이지
`pages/Mypage/Mypage.tsx` 사이드바 + 자식 라우트. `CoverLetterList.tsx`는 하드코딩 샘플 데이터(`useState`로 배열 보유)를 쓰며, 나머지 탭(`Schedule`, `Account`, `BookmarkedCompanies`, `BookmarkedJobs`, `InterviewVideos`)은 안내 문구만 있는 18줄짜리 플레이스홀더입니다.

### 8.6 면접 — 아직 구현되지 않음
- `Home.tsx`의 "모의 면접"(그리고 "인적사항 입력") 버튼은 `disabled` + "준비 중!" 모달만 띄웁니다.
- `Header.tsx`에 `/interview` 링크가 있으나 라우트가 없습니다.
- `pages/Mypage/components/InterviewVideos.tsx`는 문구만 있는 플레이스홀더이며 `api/`에도 면접 관련 호출이 없습니다.
- 따라서 "면접" 이슈는 현재 프런트엔드에 연결할 기존 코드가 거의 없고, 새로 만들 때 `routes.tsx` 등록 + `api/` + `hooks/` 추가가 필요합니다.

## 9. 이슈 유형별 시작점

| 이슈 | 먼저 볼 파일 |
|---|---|
| 로그인 상태가 이상함 / 토큰 만료 | `src/App.tsx`, `src/api/instance.ts`, `src/store/userStore.ts` |
| 페이지 추가·URL 변경 | `src/routes/routes.tsx`, `src/components/Common/Header.tsx` |
| API 엔드포인트 변경 | `src/api/<도메인>.ts` → `src/hooks/` → `src/types/` |
| 기업/직무 분석 화면 | `src/pages/CorporateSearch`, `CorporateResearch`, `JobResearch` |
| 자소서 단계/입력 | `src/pages/CoverLetterAnalysis/`, `src/store/coverLetterStore.ts` |
| 자소서 첨삭 챗/에디터 | `src/pages/CoverLetter/`, `src/hooks/coverLetterHooks.ts` |
| 에러 화면 | `src/components/Error/`, `src/main.tsx`(QueryClient 설정) |
| 색/폰트/전역 스타일 | `src/index.css`, `src/style/fonts.css`, `docs/design-system.md` |
| 개발 환경(프록시·쿠키) | `vite.config.ts`, `.env.sample`, `src/utils/addCookies.ts` |

## 10. 알아두면 좋은 불일치/주의점 (읽어서 확인한 것만)

- 하드코딩된 백엔드 주소: `src/pages/Login/Login.tsx`, `src/api/api.ts`, `vite.config.ts` (`https://k12b105.p.ssafy.io`). `.env.sample`의 `API_URL`을 참조하는 코드는 찾지 못했습니다.
- `src/pages/CorporateSearch/CorporateSearch.tsx`, `src/pages/JobResearch/JobResearch.tsx`에 `debugger;` 문이 남아 있습니다.
- `src/pages/Resume/ResumeForm.tsx`는 빈 파일(0줄)입니다.
- `src/pages/Login/Login.tsx`의 아이콘 경로가 `../../src/assets/...` 상대 문자열입니다(번들러 import가 아님).
- `src/api/corporateReport.ts`의 `postCorporateReport`는 요청 객체를 `{ postCorporateReportRequest }`로 한 번 더 감싸 전송합니다 (직무분석 `postJobRoleAnalysis`는 감싸지 않음).
- `hooks/coverLetterHooks.ts`의 `useGetContentStatus` 쿼리 키(`["cover-letter-status"]`)에는 `coverLetterId`가 없습니다.
- `Mypage/components/CoverLetterList.tsx`의 새 자소서 링크는 `/mypage/cover-letter/new`인데 해당 라우트는 없습니다.
