# 결과: 코드 수정 없음 (원인 미확정)

## 원인 조사 (1~3줄)
정적 리소스 요청 중에는 404가 날 만한 것이 없었습니다. `frontend/index.html`의 favicon, `fonts.css`의 폰트 6종, `robots.txt`, `dist/index.html`의 `/assets/*`를 확인했고, 모두 `frontend/public` 또는 `dist`에 있습니다. `frontend/nginx.conf`에는 `error_page 404 =200 /index.html`이 있어서 누락된 정적 파일도 404로 보이지 않습니다.
`frontend/src/App.tsx`는 마운트할 때마다 `GET /api/v1/auth/login`을 호출합니다. 비로그인 상태인 Lighthouse에서는 `access_token` 쿠키가 없으므로 `JwtAuthenticationFilter`가 401을 반환할 것으로 보입니다. 브라우저는 이를 콘솔 에러로 기록하고, 이슈에서 말한 "콘솔 에러"의 가장 유력한 후보입니다. 다만 상태 코드는 404가 아니라 401입니다.
Hotjar(외부 스크립트)가 콘솔에 404를 남길 가능성도 있지만, 코드만으로는 확인할 수 없습니다.

## 수정한 파일
없음. 실제 배포 사이트의 Lighthouse 결과(콘솔에 찍힌 URL)를 확인하지 못한 채로 로그인 API 의미를 바꾸면 잘못된 수정이 될 위험이 있습니다.

## 승인 기준
충족하지 못했습니다. 아래 확인이 먼저 필요합니다.
1. 배포 사이트의 Chrome DevTools Console/Network에서 404를 반환하는 URL을 확인합니다.
2. 그 URL이 `/api/v1/auth/login`이면 비로그인 시 200으로 응답하게 하거나(예: `authenticated:false`), `/api/v1/auth/login`을 permitAll로 두고 쿠키를 선택값으로 바꾸는 방법이 있습니다. 해당 요청이 401/404라면 백엔드 `AuthController`와 `JwtAuthenticationFilter`를 수정하면 됩니다. 이 방법은 API 계약이 바뀌므로 확인 후 진행하는 편이 좋습니다.
3. 다른 URL이면 해당 리소스 경로를 수정하면 됩니다.
