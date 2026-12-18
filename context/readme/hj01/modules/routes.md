# frontend/src/routes — 라우팅

## 역할
`routes.tsx` 하나에 전체 라우트 트리가 있습니다. `createBrowserRouter`, 페이지는 `createLazyRoute`로 지연 로딩하고 페이지별 ErrorBoundary를 씌웁니다.

## 라우트 → 레이아웃 → 페이지
- StandardLayout: `/cover-letter/:id` → `pages/CoverLetter/CoverLetter`
- DefaultLayout: `/cover-letter` → `pages/CoverLetterAnalysis`, `/corporate-search`, `/job-research/:id`, `/corporate-research/:id`, `/interview` → `pages/Interview/pages/InterviewLayoutPage`
  - `/interview/select`, `/interview/:category`, `/interview/cover-letter`, `/interview/prepare`, `/interview/practice`, `/interview/result/:id`
- BlankLayout: `/`(Home), `/login`, `/mypage/*`(일정, 자기소개서 목록, 북마크, 면접 영상, 계정, 경험, 프로젝트, 면접 상세), `/resume`

## 주의할 점
- `/interview/:category`는 `pages/Interview/util/validRouteCategory`로 카테고리 값을 검증합니다.
- 배포(Vercel)에서는 `frontend/vercel.json`의 rewrite로 모든 경로를 `index.html`로 보냅니다.
