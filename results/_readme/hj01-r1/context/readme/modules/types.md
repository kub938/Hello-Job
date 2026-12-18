# types (`frontend/src/types/`)

## 역할
API 요청/응답 타입, 스토어 타입, 일부 컴포넌트 props 타입(`coverLetterTypes.ts`의 `QuestionStepProps`·`ReportListProps`, `errorTypes.ts`, `interviewType.ts`의 `TypeSelectModalProps`) 모음. 인터페이스/타입 위주입니다(예외: `scheduleTypes.ts`는 enum과 매핑 상수를 export).

## 핵심 파일
| 파일 | 내용 |
|---|---|
| `frontend/src/types/interviewApiTypes.ts` | `InterviewCategory`(`null | "cover-letter" | "cs" | "personality"`), 질문/면접 시작 응답(`StartInterviewResponse`, `StartQuestionInterviewResponse`), 메모·저장 요청 |
| `frontend/src/types/interviewType.ts`, `interviewResult.ts` | 면접 유형, 결과 목록/상세 응답 |
| `frontend/src/types/coverLetterTypes.ts` | 자소서 생성 요청(`CoverLetterPostRequest`, `CoverLetterRequestContent`), 문항 id 목록 응답, 북마크 응답 |
| `frontend/src/types/coverLetterApiType.ts` | 자소서 상세/상태/저장 요청 |
| `frontend/src/types/coverLetterStoreTypes.ts` | 챗·입력·기업 선택 스토어 타입 |
| `frontend/src/types/coporateResearch.ts`, `jobResearch.ts` | 기업분석/직무분석 요청·응답 (파일명 `coporateResearch`는 오타 그대로 사용 중) |
| `frontend/src/types/mypage.ts` | 마이페이지 목록/상세/수정 응답 |
| `frontend/src/types/scheduleTypes.ts`, `scheduleApiTypes.ts` | 일정 타입, `ScheduleStatusStep` enum, 상태 라벨·색상 매핑 |
| `frontend/src/types/projectApiTypes.ts`, `errorTypes.ts` | 프로젝트 요청, 에러 타입 |

## 다른 모듈과의 관계
`api/`, `hooks/`, `store/`, `pages/`가 모두 import합니다. `types/` 내부에서 `@/types`로 서로 import하는 코드는 grep에서 발견되지 않았습니다. 다른 `src` 폴더 import 여부는 파일별로 확인하지 않았습니다.

## 주의할 점
- 타입이 `types/`와 `api/*.ts`(`experienceApi.ts`의 `GetExperienceResponse`, `hooks/projectHooks.ts`의 `GetProjectsResponse`)에 분산돼 있습니다. 타입을 찾을 때 두 곳 모두 확인하세요.
- 파일명 규칙이 혼재합니다(`coverLetterApiType.ts` 단수, `interviewApiTypes.ts` 복수, `coporateResearch.ts` 오타).
- `scheduleTypes.ts`는 UI 상수(색상 매핑)를 포함하므로 순수 타입 파일이 아닙니다.
- 서버 DTO와 수동으로 맞춘 타입이라(코드 생성 없음) 백엔드 변경 시 여기와 `api/`를 함께 수정해야 합니다.
