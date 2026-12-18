# `frontend/src/utils/`

## 역할
앱 보조 유틸. 현재 파일은 하나입니다.

## 핵심 파일
- `frontend/src/utils/addCookies.ts` — `addCookies()`는 내부에서 `useEffect`를 호출하는 **커스텀 훅 형태의 함수**입니다. `NODE_ENV === "development"`일 때만 `.env`의 `VITE_DEV_ACCESS_TOKEN`, `VITE_DEV_REFRESH_TOKEN`을 `access_token`/`refresh_token` 쿠키로 심습니다(`max-age=3600`, `path=/`).

## 다른 모듈과의 관계
- 호출: `frontend/src/App.tsx` 최상단에서 `addCookies()`.
- 값 출처: `frontend/.env.sample`의 `VITE_DEV_*` 변수. 이 쿠키는 `authApi`(`withCredentials`)와 Vite 프록시(`vite.config.ts`의 `Cookie` 헤더 전달)를 통해 백엔드로 전달됩니다.

## 주의할 점
- 함수 이름이 훅 규칙(`use` 접두사)을 따르지 않지만 훅을 포함하므로 반드시 컴포넌트 최상단에서만 호출해야 합니다.
- 운영 환경에서는 동작하지 않습니다(조기 return). 토큰 값은 절대 커밋하지 마세요(`.env` 사용).
