# hooks (`frontend/src/hooks/`)

## 역할
`api/` 함수를 react-query(`useQuery`/`useMutation`)로 감싼 훅과, 앱 전역 부수효과 훅(SSE), 파싱/검증 유틸 훅이 섞여 있는 폴더입니다. 도메인별 파일 구성입니다.

## 핵심 파일
| 파일 | 내용 |
|---|---|
| `frontend/src/hooks/sse.ts` | `useSSE(isLoggedIn)`: `EventSource`로 `/sse/subscribe` 구독, 기업분석/면접 피드백 완료·실패 이벤트를 토스트로 표시. `App.tsx`에서 호출 |
| `frontend/src/hooks/coverLetterHooks.ts` | `useGetCoverLetterContentIds`, `useGetCoverLetter`, 복합 `useGetFirstCoverLetter`, `useCreateCoverLetter`, `useSendMessage`(503 토스트 분기), `useGetContentStatus`, `useSaveCoverLetter`, `useCompleteCoverLetter` |
| `frontend/src/hooks/interviewHooks.ts` | 질문 조회, 자소서 질문 생성/저장, 카테고리 선택, 문항 선택 완료, 면접 시작, 답변 제출(`useCompleteQuestion`), 면접 종료 |
| `frontend/src/hooks/interviewResultHook.ts` | 면접 결과 목록/상세/삭제. 컴포넌트에서 import하는 곳이 없음(grep 확인) |
| `frontend/src/hooks/scheduleHooks.ts` | 일정 CRUD, 상태 변경(`useUpdateScheduleStatus`는 `onMutate`에서 `["schedules"]` 캐시를 낙관적으로 갱신하고 `onError`에서 롤백), 일정용 자소서 목록 |
| `frontend/src/hooks/companyHooks.ts`, `companyAnalysis.ts`, `jobRoleAnalysisHook.ts` | 기업 검색(`enabled`: 검색어 비어있지 않을 때), 기업 북마크, 기업분석 목록, 직무 북마크 |
| `frontend/src/hooks/mypageHooks.ts`, `experienceHooks.ts`, `projectHooks.ts`, `tokenHook.ts` | 마이페이지 자소서 목록/상세, 경험/프로젝트 조회·등록, 보유 토큰(`useGetToken(enabled)`) |
| `frontend/src/hooks/stepValidationHook.ts` | 자소서 마법사 단계 이동 전 검증(`validateProceed`) — 스토어 값을 읽는 훅 |
| `frontend/src/hooks/researchParseHook.ts` | `parseData`: 기업분석 텍스트(`((제목))`, `(소제목) : {내용}` 형식)를 `Section[]`로 파싱. 훅이 아니라 순수 함수 |
| `frontend/src/hooks/timeParser.ts` | `timeParser`: 시각을 "방금 전" 등 상대 시간 문자열로 변환(여러 페이지에서 사용). 훅이 아니라 순수 함수 |

## 다른 모듈과의 관계
- 아래로: `api/*` 호출, `types/*` 타입, 일부는 `store/*`(`stepValidationHook`) 읽기
- 위로: `pages/*`가 소비. 일부 페이지는 훅 대신 `useQuery`를 직접 작성합니다(예: `pages/CorporateResearch/CorporateResearch.tsx`).
- `useSSE`는 `utils/sseAckHandler.ts`와 `react-router`의 `useNavigate`를 사용합니다.

## 주의할 점
- 파일명이 `*Hooks.ts`와 `*Hook.ts`, `companyAnalysis.ts` 등으로 일관되지 않습니다. 파일 이름이 아니라 export 이름으로 검색하세요.
- 쿼리 키 일부에 식별자가 빠져 있습니다: `["cover-letter-status"]`(`coverLetterId` 없음), `["cover-letter-number", "cover-letter", contentId]`. 동일 키 `["save-cover-letter-question"]`가 `coverLetterHooks.ts`(`useSaveCoverLetter`의 mutationKey)와 `interviewHooks.ts`(`useSaveCoverLetterQuestions`)에서 서로 다른 뮤테이션에 사용됩니다. `useIsMutating`으로 mutationKey를 조회하는 코드(`pages/CoverLetter/CoverLetter.tsx`는 `["send-message"]`)가 있으니 키 변경 시 사용처를 grep하세요.
- `useSSE`: `interview-feedback-completed` 핸들러가 `sseAckHandler`에 `react-router`의 `data`를 넘기는 것으로 보이는 코드가 있습니다(파일 상단 `import { data, useNavigate }`). 이벤트 payload가 아닙니다. 또 의존성 배열이 `[isLoggedIn]`뿐이라 `navigate`가 바뀌어도 재구독되지 않습니다.
- `useSSE`의 SSE URL은 하드코딩된 운영 서버 주소입니다.
- 전역 `QueryClient`가 `throwOnError: true`이므로 쿼리 실패는 에러 바운더리로 전파됩니다. 화면 내 에러 처리를 원하면 훅에서 `throwOnError: false` 등을 지정해야 합니다.
- `useGetFirstCoverLetter`는 `useGetCoverLetterContentIds` → `useGetCoverLetter` 의존 쿼리입니다. 이름과 달리 `selectContentNumber`번째 문항을 가져옵니다.
