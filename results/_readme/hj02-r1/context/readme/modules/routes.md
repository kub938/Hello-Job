# routes

- **경로**: `frontend/src/routes/routes.tsx` (단일 파일)
- **역할**: `createBrowserRouter`로 전체 라우트 트리 정의. 기본 export `router`를 `frontend/src/main.tsx`의 `RouterProvider`가 사용.

## 핵심 내용
- 루트 `/` → `frontend/src/App.tsx`, `errorElement: RouterErrorHandler`.
- 레이아웃 3종으로 그룹화: `StandardLayout`(`cover-letter/:id`), `DefaultLayout`(분석/자소서 선택/면접), `BlankLayout`(Home, login, mypage).
- `LazyComponent` 래퍼(`lazy` + `Suspense` + `ErrorBoundary`)로 코드 분할. 일부(Interview 하위, Mypage 하위 다수)는 직접 import.
- `interview/:category`에 `categoryValidator` loader(`frontend/src/pages/Interview/util/validRouteCategory.ts`).

## 다른 모듈과의 관계
- `frontend/src/pages/*`의 페이지를 import, `frontend/src/components/layouts/*`, `components/Error/*`, `components/Loading/*` 사용.
- 번들 청크 이름은 `frontend/vite.config.ts`의 `manualChunks`가 폴더 경로로 판단.

## 주의할 점
- 새 페이지 추가 시 어떤 레이아웃(헤더 유무)에 넣을지 먼저 결정. 헤더 필요하면 `DefaultLayout`/`StandardLayout`.
- `cover-letter`의 자식 라우트(`select-job` 등)는 element가 없는 선언뿐이고, 실제 단계 이동은 state 기반.
- `Header.tsx`의 `/resume` 링크에 대응하는 라우트는 없음.
- `MainLayout.tsx`는 어디서도 쓰이지 않음.
