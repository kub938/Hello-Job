# hooks

- **경로**: `frontend/src/hooks/`
- **역할**: `api/`를 TanStack Query(`useQuery`/`useMutation`)로 감싼 훅 + 전역 SSE 훅 + 소수 유틸.

## 핵심 파일
| 파일 | 내용 |
|---|---|
| `frontend/src/hooks/coverLetterHooks.ts` | `useGetCoverLetterContentIds`, `useGetCoverLetter`, `useGetFirstCoverLetter`(두 쿼리 연쇄), `useCreateCoverLetter`, `useSendMessage`, `useGetContentStatus`, `useSaveCoverLetter`, `useCompleteCoverLetter` |
| `frontend/src/hooks/interviewHooks.ts` | `useGetQuestions`, `useCreateCoverLetterQuestion`, `useSaveCoverLetterQuestions`, `useGetCoverLetterQuestions`, `useSelectCategory`, `useSelectQuestionComplete`, `useSelectCoverLetterQuestionComplete`, `useStartInterview`, `useCompleteQuestion`, `useCompleteInterview` |
| `frontend/src/hooks/interviewResultHook.ts` | `useGetInterviewResult`, `useGetInterviewDetail`, `useDeleteInterviewResult` |
| `frontend/src/hooks/scheduleHooks.ts` | 일정 조회/생성/수정/상태변경/삭제, 일정에 연결할 자소서 목록 |
| `frontend/src/hooks/companyHooks.ts`, `companyAnalysis.ts`, `jobRoleAnalysisHook.ts` | 기업 검색/북마크, 기업분석, 직무 북마크 |
| `frontend/src/hooks/experienceHooks.ts`, `projectHooks.ts`, `mypageHooks.ts` | 경험/프로젝트/마이페이지 자소서 |
| `frontend/src/hooks/tokenHook.ts` | `useGetToken(enabled)` — Header(`isMinimize`일 때)가 토큰 수량 표시에 사용 |
| `frontend/src/hooks/sse.ts` | `useSSE(isLoggedIn)` — `App.tsx`에서 한 번 호출 |
| `frontend/src/hooks/stepValidationHook.ts` | 자소서 단계별 입력 검증(`useStepValidation`) |
| `frontend/src/hooks/researchParseHook.ts` | `parseData`(분석 텍스트 파서; 훅이 아니라 순수 함수) |
| `frontend/src/hooks/timeParser.ts` | `timeParser` |

## 관계
- `api/*` + `types/*`를 사용, 일부는 `store/*`를 읽음(`stepValidationHook.ts`는 `coverLetterStore`, `coverLetterAnalysisStore`).
- 사용처는 `pages/*`. 면접 전용 장치 훅은 여기가 아니라 `frontend/src/pages/Interview/hooks/`.

## 주의할 점
- 쿼리 키 문자열이 훅 파일마다 정의됨(예: `["questions", category]`, `["cover-letter-number", "cover-letter", contentId]`). 캐시 무효화 시 정확한 키 확인 필요.
- QueryClient가 `throwOnError: true`(`frontend/src/main.tsx`)라 쿼리 실패는 ErrorBoundary로 전파됨.
- 이름과 달리 `researchParseHook.ts`, `timeParser.ts`는 React 훅이 아님.
- `sse.ts`: ack 호출에 쓰는 `data`가 `react-router`의 `data` import라 의도 확인 필요(ARCHITECTURE.md 7절).
- `console.log`가 많음(프로덕션 빌드에서는 제거됨).
