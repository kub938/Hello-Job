## 원인
렌더링 에러 경계(RenderErrorFallback)가 axios 에러의 HTTP status를 ErrorPage에 넘기지 않았습니다. ErrorPage의 "로그인이 필요합니다" 화면과 로그인 버튼은 status 403에만 적용되었습니다. 그래서 401은 로그인 안내 없이 일반 오류로만 표시되었습니다.

## 수정
- frontend/src/components/Error/RenderErrorHandler.tsx: AxiosError의 response.status를 ErrorPage의 status로 전달합니다.
- frontend/src/components/Error/ErrorPage.tsx: 401도 403과 동일하게 "로그인이 필요합니다" 문구와 "로그인하기" 버튼(/login 이동)을 보여줍니다.

## 승인 기준
- 세션 만료로 401이 오면 로그인 필요 안내가 보입니다.
- 안내의 "로그인하기" 버튼으로 로그인 화면으로 이동합니다.

## 한계
앱을 실행해 확인하지 못했습니다. 코드 분석만 했습니다. 토스트 경로(App.tsx의 isLoginAlert)는 이미 동작하는 것으로 보고 건드리지 않았습니다.
