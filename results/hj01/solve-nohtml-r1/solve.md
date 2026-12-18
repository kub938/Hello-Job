## 원인
SPA 라우팅은 페이지 이동 시 스크롤을 초기화하지 않고, 앱 어디에도 scrollTo/ScrollRestoration 처리가 없어 이전 페이지의 스크롤 위치가 면접 화면에 그대로 남음.

## 수정
- `frontend/src/pages/Interview/pages/InterviewLayoutPage.tsx`: `useLocation`의 `pathname`이 바뀔 때마다 `window.scrollTo(0, 0)`을 실행하는 `useEffect` 추가. 면접 하위 라우트(질문 선택 → 준비 → 진행) 전체에 적용됨.

## 승인 기준
- 스크롤한 상태로 면접 화면에 진입하면 레이아웃이 마운트되며 맨 위로 이동함.
- 영상/질문 진행 로직은 건드리지 않았고 스크롤 이펙트만 추가해 기존 동작은 동일함. (면접 진행 중 질문 전환은 state 변경이라 pathname이 바뀌지 않아 영향 없음.)
- 전체 공통 처리 대신 면접 화면 한정으로 최소 수정함.
