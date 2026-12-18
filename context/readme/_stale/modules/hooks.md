# `frontend/src/hooks/`

## 역할
`api/`를 감싼 React Query 훅(`useQuery`/`useMutation`). 일부 도메인만 훅으로 분리되어 있습니다.

## 핵심 파일
- `frontend/src/hooks/companyHooks.ts` — `useGetCompanies(companyName)`(키 `["company-name", name]`, 공백이면 `enabled: false`), `useGetCompanyBookMarks(companyId)`.
- `frontend/src/hooks/companyAnalysis.ts` — `useGetCompanyAnalyses(companyId)` (키 `["companyAnalyses", id]`).
- `frontend/src/hooks/jobRoleAnalysisHook.ts` — `useGetJobBookMarks(companyId)`.
- `frontend/src/hooks/coverLetterHooks.ts` — `useGetCoverLetter`, `useCreateCoverLetter`, `useSendMessage`(mutationKey `["send-message"]`), `useGetCoverLetterContentIds`, `useGetContentStatus`, `useSaveCoverLetter`.
- `frontend/src/hooks/experienceHooks.ts` — `useGetExperiences`(키 `["experiences"]`), `usePostExperience`.
- `frontend/src/hooks/projectHooks.ts` — `useGetProjects`(키 `["projects"]`), `usePostProject`. `GetProjectsResponse` 인터페이스도 이 파일에서 export(같은 이름이 `types/projectApiTypes.ts`에도 있음).

## 다른 모듈과의 관계
- 아래로: `frontend/src/api/*` 호출, 타입은 `frontend/src/types/*`.
- 위로: `pages/CoverLetter`, `pages/CoverLetterAnalysis`(검색/ReportList/QuestionItem/SelectModal 등)에서 주로 사용.
- 전역 설정(`retry: 1`, `throwOnError: true`)은 `frontend/src/main.tsx`의 `QueryClient`에서 옴.

## 주의할 점
- `sendLoading`은 `pages/CoverLetter/CoverLetter.tsx`가 `useIsMutating({ mutationKey: ["send-message"] })`로 계산하므로 `useSendMessage`의 `mutationKey`를 바꾸면 로딩 표시가 깨집니다.
- `useGetContentStatus`의 쿼리 키에 `coverLetterId`가 없어 다른 자소서로 이동하면 캐시가 섞일 수 있습니다. `useSaveCoverLetter`의 `mutationKey`는 빈 배열입니다.
- 훅 내부에 `console.log`가 일부 남아 있습니다.
- 기업/직무 분석 화면(`CorporateSearch`, `CorporateResearch`, `JobResearch` 및 하위 컴포넌트)은 훅 대신 컴포넌트 안에서 직접 `useQuery`를 사용합니다. 쿼리 키 일관성(예: `jobResearchList` vs `jobRoleList`)을 확인하세요.
- 수정·삭제용 훅(`putProject`, `deleteExperience`, `deleteCoverLetter` 등)은 API에는 있으나 훅은 없습니다.
