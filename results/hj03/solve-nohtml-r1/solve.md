## 원인
Header.tsx 에서 자기소개서 메뉴 강조 조건이 `nowPath.includes("/cover-letter")` 라서, `/interview/cover-letter` 같은 면접 하위 경로에도 강조됐음.

## 수정
frontend/src/components/Common/Header.tsx
- 자기소개서: `includes("/cover-letter")` → `startsWith("/cover-letter/")` (정확히 `/cover-letter` 일치 조건은 유지)
- 모의 면접: `includes("/interview")` → `startsWith("/interview/")` (같은 유형의 부분 일치 방지)

## 승인 기준
- 면접 하위 화면(`/interview/...`)은 `/cover-letter` 로 시작하지 않아 자기소개서 메뉴가 강조되지 않음.
- `/cover-letter`, `/cover-letter/:id` 에서는 기존처럼 강조됨.
