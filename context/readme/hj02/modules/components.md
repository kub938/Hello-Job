# components

- **경로**: `frontend/src/components/`
- **역할**: 여러 페이지가 공유하는 UI, 레이아웃, 에러/로딩 화면.

## 구조
- `frontend/src/components/layouts/`: `DefaultLayout`(Header + max-w-screen-xl), `StandardLayout`(Header, 전체 폭), `BlankLayout`(Outlet만), `MainLayout`(미사용)
- `frontend/src/components/Common/`: `Header.tsx`(스크롤 시 배경, 로그인 상태별 링크, `isMinimize`일 때 `useGetToken`으로 토큰 표시), `Select.tsx`, `FormInput.tsx`, `DetailModal.tsx`
- `frontend/src/components/Error/`: `RouterErrorHandler.tsx`(라우터 에러, 상태코드별 문구), `RenderErrorHandler.tsx`(렌더 에러 fallback), `ErrorPage.tsx`
- `frontend/src/components/Loading/Loading.tsx`: Suspense fallback
- `frontend/src/components/ui/`: `input.tsx`, `sonner.tsx`(Toaster 래퍼) — shadcn 스타일
- 루트 파일: `Button.tsx`, `Modal.tsx`, `Avatar.tsx`, `CompanyCard.tsx`, `GradientCard.tsx`, `WaveAnimation.tsx`

## 관계
- 레이아웃/에러/로딩은 `routes/routes.tsx`와 `main.tsx`가 사용. `Header`는 `store/userStore.ts`, `hooks/tokenHook.ts` 의존.
- `FormInput`, `Select`, `CompanyCard`, `Modal` 등은 Mypage, CorporateSearch, Resume 폼에서 사용.

## 주의할 점
- 컴포넌트 폴더가 `Common/` 하위와 루트에 혼재. 새 공용 컴포넌트는 기존 유사 컴포넌트 위치를 따를 것.
- `Header.tsx`의 `/resume` 링크는 대응 라우트가 없음. 면접 링크는 주석 처리.
- 스타일 컬러/규칙은 `frontend/docs/design-system.md` 참고.
