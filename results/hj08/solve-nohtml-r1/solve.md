## 원인
`frontend/index.html`의 폰트 preload 경로(`/fonts/Pretendard-*.subset.woff2`)가 실제 파일 위치 및 `index.css`의 @font-face 경로(`/fonts/woff2-subset/...`)와 달랐습니다. 그래서 preload가 CSS 요청과 매칭되지 않아 요청이 두 번 나갔습니다. 해당 경로에는 파일도 없었습니다.

## 수정
- `frontend/index.html`: Bold/Regular preload href를 `/fonts/woff2-subset/Pretendard-*.subset.woff2` 로 변경했습니다.

## 승인 기준
- 폰트 요청 1회: preload URL이 @font-face URL과 같아졌고 `crossorigin`도 이미 있어서, 브라우저가 preload한 응답을 재사용합니다.
- 글꼴 유지: CSS는 수정하지 않아 화면 글꼴은 그대로입니다.
