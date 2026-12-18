# frontend/src/hooks — 서버 상태 훅 (TanStack Query)

## 역할
API 함수를 `useQuery` / `useMutation`으로 감싼 훅입니다. 캐시 키, 갱신(invalidate) 시점이 여기서 정해집니다.

## 핵심 파일
- `coverLetterHooks.ts`: 자기소개서 문항 목록·내용 조회, 생성, AI 채팅 전송, 문항 작성 상태 조회, 저장, 완료
- `interviewHooks.ts`: 질문 조회, 자기소개서 기반 질문 생성·저장, 유형 선택, 면접 시작·답변 완료·면접 종료
- `companyHooks.ts`, `companyAnalysis.ts`, `jobRoleAnalysisHook.ts`, `researchParseHook.ts`: 기업·직무 분석
- `scheduleHooks.ts`, `mypageHooks.ts`, `experienceHooks.ts`, `projectHooks.ts`: 마이페이지
- `sse.ts`: 로그인 사용자 SSE 연결(분석 완료 알림)
- `stepValidationHook.ts`, `tokenHook.ts`, `timeParser.ts`: 단계 검증, 토큰 사용량, 시간 포맷

## 관계
- 의존: `api/*`, `types/*`
- 사용처: `pages/*`
- 전역 기본값은 `main.tsx`의 QueryClient(`retry: 1`, `throwOnError: true`)

## 주의할 점
- `throwOnError`가 켜져 있어 쿼리 에러는 가까운 ErrorBoundary로 올라갑니다.
