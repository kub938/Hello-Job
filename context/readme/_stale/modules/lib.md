# `frontend/src/lib/`

## 역할
shadcn 스타일 공용 헬퍼.

## 핵심 파일
- `frontend/src/lib/utils.ts` — `cn(...inputs)`: `clsx` + `tailwind-merge`로 Tailwind 클래스를 합칩니다. 설정은 `frontend/components.json`.

## 다른 모듈과의 관계
`frontend/src/components/CompanyCard.tsx`, `frontend/src/components/Button.tsx`, `frontend/src/components/ui/input.tsx`에서 import 합니다(`grep`으로 확인).

## 주의할 점
조건부 클래스 병합은 템플릿 문자열 대신 `cn()`을 쓰면 충돌하는 Tailwind 클래스가 정리됩니다. 현재 일부 페이지는 템플릿 문자열을 직접 씁니다(예: `ReportList.tsx`).
