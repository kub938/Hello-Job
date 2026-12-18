# `frontend/src/api/`

## 역할
백엔드(`/api/v1/...`) 호출을 한 곳에 모은 계층. 도메인별 파일이 axios 호출을 객체/함수로 노출하고, 컴포넌트나 `hooks/`가 이를 부릅니다.

## 핵심 파일
- `frontend/src/api/instance.ts` — `plainApi`(쿠키 없음)와 `authApi`(`withCredentials: true`) 생성, 응답 인터셉터.
  - `authApi`: 401 → `POST /api/v1/auth/refresh` 후 원 요청 재시도(`_retry` 플래그, refresh 요청 자체는 제외). 재발급 실패 시 `useAuthStore`의 `isLoggedIn=false`, `isLoginAlert=true`.
  - `plainApi`: 401이면 `alert` 후 `window.location.replace("/")`.
- `frontend/src/api/api.ts` — 또 다른 `api` 인스턴스. 개발 `baseURL ""`, 운영 `https://k12b105.p.ssafy.io`. 401 시 `alert` + `/login` 이동. 현재 `jobRoleAnalysisApi.getJobBookMarks`만 사용.
- `frontend/src/api/userAuth.ts` — `getLoginUserInfo`(`GET /api/v1/auth/login`), `logout`.
- `frontend/src/api/companyApi.ts` — `getCompanies`(검색), `companyAnalysisApi.getCompanyAnalyses/getCompanyBookMarks`.
- `frontend/src/api/corporateReport.ts` — `corporateListApi`(회사 검색), `corporateReportApi`(리포트 목록/상세/생성, 북마크 추가/삭제).
- `frontend/src/api/jobRoleAnalysisApi.ts` — `jobRoleAnalysis` 객체(상세, 목록, 북마크, 생성).
- `frontend/src/api/coverLetterApi.ts` — `coverLetterApi`(생성, 문항 조회, 문항 ID 목록, 챗 전송, 상태 조회, 저장, 삭제).
- `frontend/src/api/experienceApi.ts`, `projectApi.ts` — CRUD. `experienceApi.ts`는 요청/응답 타입도 같은 파일에 정의.

## 다른 모듈과의 관계
- 사용처: `frontend/src/hooks/*`, 그리고 훅을 거치지 않고 직접 호출하는 `pages/*`(예: `CorporateSearch.tsx`, `JobResearch.tsx`, `Mypage.tsx`의 로그아웃).
- 타입은 `frontend/src/types/*`에서 import(`@/types/...`).
- `instance.ts`는 `frontend/src/store/userStore.ts`를 `getState()`로 참조 → 인증 실패 UI는 `frontend/src/App.tsx`의 토스트가 담당.
- 개발 시 `/api` 요청은 `frontend/vite.config.ts` 프록시를 탑니다.

## 주의할 점
- 인증이 필요한 API는 `authApi`를 쓰세요. `plainApi`로 401이 나면 개발자 오류 알림이 뜹니다.
- `api.ts`는 `instance.ts`와 중복되는 레거시처럼 보이며 동작이 다릅니다(401 시 즉시 `/login` 이동, 토큰 재발급 없음). 새 코드에 쓰지 마세요.
- `corporateReport.ts`의 `postCorporateReport`는 본문을 `{ postCorporateReportRequest }`로 한 번 감쌉니다. 백엔드 스펙과 맞는지 확인이 필요합니다.
- 엔드포인트 문자열이 각 파일에 흩어져 있고 상수화되어 있지 않습니다. 같은 `/api/v1/company/search`가 `companyApi.ts`와 `corporateReport.ts`에 중복 존재합니다(전자는 `params`, 후자는 쿼리스트링 직접 결합).
- 프로덕션 빌드에서는 `console.*`가 제거되도록 설정(`vite.config.ts`)되어 있어 인터셉터의 `console.error`는 운영 디버깅에 쓸 수 없습니다.
