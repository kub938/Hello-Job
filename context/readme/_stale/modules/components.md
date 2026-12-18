# `frontend/src/components/`

## 역할
여러 페이지가 공유하는 UI: 레이아웃, 헤더, 모달, 버튼/입력, 카드, 에러·로딩 화면.

## 핵심 파일
- 레이아웃 `frontend/src/components/layouts/`
  - `DefaultLayout.tsx` — `Header` + `main(max-w-screen-xl)` + `Outlet`.
  - `BlankLayout.tsx` — `Outlet`만.
  - `MainLayout.tsx` — `main` + `Outlet`. 라우트에서 사용되지 않음.
- `frontend/src/components/Common/`
  - `Header.tsx` — 로고 + (`isMinimize`면 로그인/내정보 버튼, 아니면 메뉴 6개). `useAuthStore`로 로그인 상태 표시, 스크롤 52px 이상이면 배경 흰색.
  - `FormInput.tsx` — 라벨/타입/`require` 등을 받는 공용 입력.
  - `DetailModal.tsx` — 오버레이 클릭으로 닫히는 단순 모달(기업/직무 분석 상세·생성에서 사용).
- `frontend/src/components/Modal.tsx` — 제목/폭/높이/`warning` props가 있는 모달 (`Home.tsx`에서 사용).
- `frontend/src/components/Button.tsx` — `buttonVariants`(cva) 기반 `Button`(variant: default/white 등, size: default/lg/icon).
- `frontend/src/components/ui/` — shadcn 계열: `input.tsx`(`Input`), `sonner.tsx`(`Toaster`, `next-themes`의 `useTheme` 사용).
- 카드: `CompanyCard.tsx`(회사 카드, `Avatar` 사용), `GradientCard.tsx`(`CompanyCard`를 감싸는 카드, `CorporateSearch.tsx`에서 사용), `Avatar.tsx`.
- `WaveAnimation.tsx` — 홈 배경 애니메이션 (`Home.tsx`).
- 에러/로딩
  - `Error/ErrorPage.tsx` — 공통 에러 화면(`ErrorPageProps`: status, title, message, 액션 버튼, 홈/뒤로 버튼).
  - `Error/RouterErrorHandler.tsx` — `useRouteError`로 404/401/403/500 등 메시지 분기. `main.tsx`의 최상위 `ErrorBoundary`와 라우터 `errorElement` 양쪽에서 사용.
  - `Error/RenderErrorHandler.tsx` — 라우트별 `ErrorBoundary`의 fallback.
  - `Loading/Loading.tsx` — `Suspense` fallback.

## 다른 모듈과의 관계
- 의존: `store/userStore.ts`(Header), `lib/utils.ts`(`cn`), `types/errorTypes.ts`.
- 사용처: `routes/routes.tsx`(레이아웃/에러/로딩), `main.tsx`, `App.tsx`(`Toaster`), 대부분의 `pages/*`.

## 주의할 점
- `Header`의 메뉴 링크 중 `/resume`, `/job-analysis`, `/interview`는 라우트가 없습니다. 메뉴를 고칠 때는 `routes/routes.tsx`와 맞추세요.
- `Modal.tsx`, `DetailModal.tsx`, 그리고 `pages/CorporateSearch/components/SelectModal.tsx`, `pages/CoverLetterAnalysis/SelectModal/SelectModal.tsx`, `InputQuestion.tsx`의 인라인 `modal-overlay`처럼 모달 구현이 여러 개로 갈라져 있습니다. 새 모달을 만들기 전에 기존 것을 재사용할 수 있는지 확인하세요.
- `Common/` 폴더와 루트에 공용 컴포넌트가 섞여 있어 위치 규칙이 일관되지 않습니다.
