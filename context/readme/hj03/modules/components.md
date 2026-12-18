# frontend/src/components — 공통 컴포넌트

## 역할
여러 화면이 함께 쓰는 UI입니다.

## 핵심 파일
- `Common/Header.tsx`: 상단 메뉴(기업/직무분석, 자기소개서, AI 모의 면접, 마이페이지). 현재 경로(`location.pathname`)로 메뉴 강조, 스크롤 시 배경 변경, 로그인 상태 표시
- `Common/DetailModal.tsx`, `Common/FormInput.tsx`, `Common/Select.tsx`: 공통 모달·입력
- `layouts/DefaultLayout.tsx`, `StandardLayout.tsx`, `BlankLayout.tsx`, `MainLayout.tsx`: Header 포함 여부와 main 폭이 다른 레이아웃
- `Error/ErrorPage.tsx`, `RouterErrorHandler.tsx`, `RenderErrorHandler.tsx`: 상태 코드별 에러 화면(403 등 로그인 필요 안내 포함), 라우터·렌더 에러 처리
- `Loading/`: 로딩 화면
- `ui/`: shadcn 기반 기본 컴포넌트(button, sonner 토스트 등)

## 관계
- 사용처: `routes/routes.tsx`(레이아웃, 에러 처리), `pages/*`
- Header 의존: `store/userStore.ts`, react-router `useLocation`
