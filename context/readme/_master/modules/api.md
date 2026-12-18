# frontend/src/api — API 계층

## 역할
백엔드 REST API 호출 함수를 도메인별 파일로 모아 둡니다. 화면은 이 함수를 직접 부르지 않고 `hooks/`의 Query 훅을 거칩니다.

## 핵심 파일
- `instance.ts`: axios 인스턴스 2개
  - `plainApi`: 인증 없는 요청
  - `authApi`: 쿠키 포함(`withCredentials`) 요청. 응답 인터셉터에서 상태 코드별 처리, 토큰 재발급 실패 시 `userStore`의 로그인 상태를 끄고 로그인 알림을 켬
- `api.ts`: 별도 axios 인스턴스(일부 도메인에서 사용)
- 도메인별: `userAuth.ts`, `coverLetterApi.ts`, `interviewApi.ts`, `companyApi.ts`, `corporateReport.ts`, `jobRoleAnalysisApi.ts`, `scheduleApi.ts`, `mypageApi.ts`, `experienceApi.ts`, `projectApi.ts`

## 관계
- 사용처: `hooks/*`, 일부 `pages/*`, `App.tsx`(로그인 확인)
- 의존: `store/userStore.ts`(인증 실패 시 상태 변경)

## 주의할 점
- 인스턴스가 여러 개라 에러·인증 처리 방식이 인스턴스마다 다를 수 있습니다. 공통 처리를 바꿀 때는 어느 인스턴스를 쓰는 API인지 먼저 확인하세요.
