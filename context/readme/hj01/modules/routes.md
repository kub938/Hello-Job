# routes (`frontend/src/routes/`)

## 역할
앱 전체 URL 구조를 `createBrowserRouter`로 정의하는 단일 파일 모듈입니다.

## 핵심 파일
- `frontend/src/routes/routes.tsx`
  - 루트 `/` → `App`(`frontend/src/App.tsx`), `errorElement: RouterErrorHandler`
  - 자식은 레이아웃 3종(`StandardLayout`, `DefaultLayout`, `BlankLayout`)으로 그룹화
  - `LazyComponent`: `Suspense`(`Loading`) + `ErrorBoundary`(`RenderErrorFallback`)로 `lazy()` 페이지를 감싸는 래퍼
  - `/interview/:category` 라우트의 `loader`는 `frontend/src/pages/Interview/util/validRouteCategory.ts`의 `categoryValidator`

## 라우트 → 페이지 매핑
전체 표는 `ARCHITECTURE.md` 4장을 참고하세요.

## 다른 모듈과의 관계
- `components/layouts/*`, `components/Error/*`, `components/Loading/Loading.tsx`를 import
- 페이지는 `pages/*`에서 import. `lazy()` 대상은 `CoverLetter`, `CoverLetterAnalysis`, `JobResearch`, `CorporateSearch`, `CorporateResearch`, `Mypage`, `InterviewPage`(=`InterviewLayoutPage`), `MyExperience`, `MyProject`입니다. `Home`, `Login`은 정적 import한 뒤 `LazyComponent`로만 감싸 코드 스플리팅은 되지 않습니다.
- `vite.config.ts`의 `manualChunks`가 `/pages/Interview/`, `/pages/Mypage/` 등 경로 문자열로 청크를 나누므로 폴더명을 바꾸면 청크 구성이 바뀝니다.

## 주의할 점
- 새 페이지를 추가할 때 어느 레이아웃 아래에 둘지가 곧 "헤더 유무/폭 제한"을 결정합니다. `/cover-letter/:id`만 `StandardLayout`(폭 제한 없음)입니다.
- `/cover-letter`의 자식 경로(`select-job`, `select-company`, `input-question`)는 element 없이 선언만 있고 실제 단계는 컴포넌트 상태입니다. URL로 단계에 직접 진입할 수 없습니다.
- Interview 자식 페이지와 Mypage 자식 대부분은 lazy가 아닌 정적 import라 상위 청크에 포함됩니다.
- `:category` 동적 경로는 `loader`로 허용 값(`cs`, `cover-letter`, `personality`)만 통과시킵니다. 카테고리가 늘면 `validRouteCategory.ts`의 `VALID_CATEGORIES`와 `types/interviewApiTypes.ts`의 `InterviewCategory`를 같이 고치세요.
