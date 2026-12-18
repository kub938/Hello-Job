# `frontend/src/style/`

## 역할
전역 스타일 보조. 폰트 선언만 있습니다.

## 핵심 파일
- `frontend/src/style/fonts.css` — `@font-face`로 `LINESeedKR`, `NEXONLv1Gothic`, `Pretendard`(여러 weight)를 선언하고, 하단에 폰트 유틸 클래스가 있습니다. 폰트 파일은 `frontend/public/fonts/`(`LINESeedSansKR-Regular.woff2`, `NEXONLv1GothicLight.woff2`, `woff2-subset/Pretendard-*.subset.woff2`)에 있습니다.
- (같은 계층) `frontend/src/index.css` — `@import "tailwindcss"`, `tw-animate-css`, `./style/fonts.css`, `@theme inline` 토큰(`--color-primary` 등), `@layer base/components`. 색/토큰 수정은 여기서 합니다.

## 다른 모듈과의 관계
`frontend/src/main.tsx`가 `index.css`를 import하고, 디자인 가이드는 `frontend/docs/design-system.md`를 따릅니다. `Login.tsx`의 `typing-demo`, `typing-demo-2` 클래스는 `index.css`에 정의되어 있습니다(`font-gothic`의 정의 위치는 확인하지 못했습니다).

## 주의할 점
- 폰트 `src`가 `format("truetype")`인데 확장자는 `.woff2`입니다(`fonts.css`). 폰트 렌더링 이슈 시 확인 지점.
- 본문 기본 폰트는 `index.css`의 `@layer base`에서 `Pretendard`로 지정됩니다.
