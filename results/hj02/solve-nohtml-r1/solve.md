## 원인
`frontend/src/components/Common/Header.tsx`에서 메뉴 강조 판정이 메뉴마다 달랐습니다. 기업·직무 분석과 면접은 경로가 정확히 같을 때만 강조해서 하위 페이지에서는 강조되지 않았습니다. 자기소개서는 `a || (b && "text-accent")` 식이라 경로가 정확히 `/cover-letter`이면 클래스가 `"true"`가 되어 강조되지 않았고, 그 밖의 경로에서는 `"false"`가 클래스로 들어갔습니다.

## 수정
`Header.tsx`에 `isActive(path)` 헬퍼를 추가했습니다. 경로가 `path`와 같거나 `path/`로 시작하면 true입니다. 세 메뉴 `li`의 className을 모두 `isActive(...) ? "text-accent" : ""`로 바꿨습니다.

## 승인 기준
- 각 메뉴 페이지와 하위 페이지(`/cover-letter/...` 등)에서 해당 메뉴만 강조됩니다. 접두 비교를 `path/` 기준으로 해서 다른 메뉴가 같이 강조되지 않습니다.
- 해당하지 않는 메뉴는 빈 클래스가 되어 기본 색(`text-text-disabled`)을 유지합니다.
- 빌드와 실행은 하지 않았습니다.
