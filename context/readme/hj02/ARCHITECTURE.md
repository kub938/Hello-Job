# Hello-Job 프론트엔드 아키텍처

취업 준비 서비스(기업·직무 분석, 자기소개서 작성, AI 모의 면접, 마이페이지)의 React SPA입니다. 경로는 저장소 루트 기준입니다.

## 기술 스택
- React 19 + TypeScript, Vite, Tailwind CSS 4
- 라우팅: react-router 7 (`createBrowserRouter`, 페이지는 `lazy` 로딩)
- 서버 상태: TanStack Query 5 / 클라이언트 상태: zustand 5
- HTTP: axios (인스턴스 2개), 실시간 알림: SSE
- 개발 환경 목 서버: MSW (`frontend/src/mocks/`)
- 별칭: `@/` → `frontend/src/`

## 진입점과 렌더 트리
```
frontend/index.html
└ frontend/src/main.tsx        QueryClient 생성(기본 retry 1, throwOnError), 전역 ErrorBoundary, 개발 시 MSW 시작
  └ RouterProvider(frontend/src/routes/routes.tsx)
    └ App (frontend/src/App.tsx)   로그인 확인, 로그아웃 알림 → /login 이동, SSE 연결, <Outlet/>, Toaster
      ├ StandardLayout   Header + 전체 폭 main        → /cover-letter/:id
      ├ DefaultLayout    Header + 최대 폭 main         → /cover-letter, /corporate-search, /job-research/:id, /corporate-research/:id, /interview/*
      └ BlankLayout      Header 없음                   → /, /login, /mypage/*, /resume ...
```
- 라우트마다 `createLazyRoute`로 페이지를 지연 로딩하고, 페이지 단위 ErrorBoundary(`RenderErrorHandler`)를 씌웁니다.

## 계층 구조
```
pages/*            화면. 라우트 하나 = 폴더 하나, 화면 전용 컴포넌트는 pages/<화면>/components
  ↓ 사용
hooks/*            TanStack Query 훅 (useQuery / useMutation). 화면은 API를 직접 부르지 않고 훅을 씀
  ↓ 사용
api/*              도메인별 API 함수. api/instance.ts 의 axios 인스턴스 사용
store/*            zustand 스토어. 화면 간에 공유하는 선택 상태(면접 유형, 자기소개서 선택 등)와 로그인 상태
components/*       공통 UI (Header, 모달, 폼 입력, 에러 화면, 로딩, shadcn ui)
types/*            API 요청·응답 타입
```

## 주요 사용자 흐름
1. **로그인 상태**: `App.tsx`가 `api/userAuth.ts`로 로그인 사용자 정보를 확인 → `store/userStore.ts`의 `isLoggedIn` 갱신. 인증 실패 시 `api/instance.ts` 인터셉터가 `isLoginAlert`를 켜고 `App`이 안내 후 `/login`으로 이동.
2. **자기소개서 분석·작성**: `/cover-letter`(`pages/CoverLetterAnalysis`, 단계형 폼: 직무 선택 → 기업 선택 → 문항 입력) → 생성 후 `/cover-letter/:id`(`pages/CoverLetter`, 문항별 편집기와 AI 첨삭 채팅, 문항 상태 표시).
3. **AI 모의 면접**: `/interview/select`(유형 선택) → `/interview/:category` 또는 `/interview/cover-letter`(질문 선택·자기소개서 기반 질문 생성) → `/interview/prepare`(카메라·마이크 준비, 면접 시작 요청) → `/interview/practice`(질문별 녹화·답변) → `/interview/result/:id`. 선택 상태는 `store/interviewStore.ts`.
4. **기업·직무 분석**: `/corporate-search`(기업 검색) → `/corporate-research/:id`, `/job-research/:id`(분석 보고서). 분석 완료는 SSE 알림으로 받음(`hooks/sse.ts`).
5. **마이페이지**: `/mypage/*` 하위에 일정, 자기소개서 목록, 북마크, 면접 영상, 경험·프로젝트 관리.

## 모듈 문서
`modules/` 폴더에 폴더별 상세 설명이 있습니다: api, store, hooks, components, routes, pages-interview, pages-cover-letter, pages-etc.
