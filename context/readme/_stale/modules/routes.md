# `frontend/src/routes/`

## 역할
앱 전체 라우트 테이블. 파일은 `frontend/src/routes/routes.tsx` 하나이며 `createBrowserRouter` 결과를 default export 합니다 (`frontend/src/main.tsx`에서 `RouterProvider`에 전달).

## 핵심 구조
- 루트 `/` → `App`(`frontend/src/App.tsx`), `errorElement: RouterErrorHandler`.
- 자식 1: `DefaultLayout`(헤더 포함) → `cover-letter`, `cover-letter/:id`, `corporate-search`, `job-research/:id`, `corporate-research/:id`.
- 자식 2: `BlankLayout`(헤더 없음) → `""`(Home), `login`, `mypage`(+ 중첩 자식 6개와 index).
- `CoverLetterAnalysis`만 `React.lazy`로 지연 로딩. `SuspenseWrapper` 헬퍼(`Suspense` + `Loading`)와 `ErrorBoundary(RenderErrorFallback)`로 일부 라우트를 감쌉니다.

## 다른 모듈과의 관계
- 페이지: `frontend/src/pages/*`. 레이아웃/에러/로딩: `frontend/src/components/*`.
- 메뉴 링크는 `frontend/src/components/Common/Header.tsx`, 홈 버튼은 `pages/Home/Home.tsx`, 마이페이지 사이드바는 `pages/Mypage/Mypage.tsx`의 `navItems`에 따로 하드코딩되어 있어 URL 변경 시 같이 수정해야 합니다.

## 주의할 점
- 새 페이지를 추가할 때 헤더 유무에 따라 `DefaultLayout`/`BlankLayout` 중 알맞은 쪽 `children`에 넣습니다.
- `Header`의 `/resume`, `/job-analysis`, `/interview` 링크는 대응 라우트가 없어 404(`RouterErrorHandler`)가 납니다. `Mypage`의 `CoverLetterList`가 링크하는 `/mypage/cover-letter/new`도 없습니다.
- `cover-letter`의 자식(`select-job` 등)은 element 없이 URL만 정의하고, 실제 단계 전환은 `CoverLetterAnalysis.tsx`가 `pathname`을 보고 처리합니다. 단계 URL 목록(`stepUrl`)은 그 파일에도 있으니 URL을 바꾸면 양쪽을 수정해야 합니다.
- `cover-letter/:id` 요소 안에 `<CoverLetter />,` 처럼 쉼표 텍스트가 JSX 자식으로 들어가 있습니다(`routes.tsx` 72행 부근).
- `components/layouts/MainLayout.tsx`는 이 파일에서 사용되지 않습니다.
