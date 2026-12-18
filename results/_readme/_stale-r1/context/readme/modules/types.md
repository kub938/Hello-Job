# `frontend/src/types/`

## 역할
API 요청/응답과 스토어 상태의 TypeScript 타입 모음. 런타임 코드는 없습니다.

## 핵심 파일
- `frontend/src/types/coverLetterTypes.ts` — 자소서 생성 요청(`CoverLetterPostRequest`, `CoverLetterRequestContent`), 문항 ID 목록 응답, 기업/직무 북마크 응답(`CompanyBookMarkResponse`, `JobBookMarkResponse`), `ReportListProps`.
- `frontend/src/types/coverLetterApiType.ts` — 문항 상태(`ContentQuestionStatusType`: `COMPLETED | IN_PROGRESS | PENDING`), 상태/문항 조회 응답, `SaveCoverLetterRequest`, 채팅 로그 타입.
- `frontend/src/types/coverLetterStoreTypes.ts` — `ChatStore`, `CoverLetterInputStoreType`, `CompanyState`, `SelectCompanyState`.
- `frontend/src/types/coporateResearch.ts` — 기업 검색/리포트/북마크 요청·응답 (파일명 `coporate` 오타 그대로).
- `frontend/src/types/jobResearch.ts` — 직무분석 목록/상세/생성/북마크 타입.
- `frontend/src/types/projectApiTypes.ts` — 프로젝트 요청/응답.
- `frontend/src/types/errorTypes.ts` — `RenderErrorHandlerProps`, `ErrorPageProps`.

## 다른 모듈과의 관계
`api/`, `hooks/`, `store/`, `pages/`, `components/Error/`가 `@/types/...`로 import 합니다.

## 주의할 점
- 경험(Experience) 타입은 이 폴더가 아니라 `frontend/src/api/experienceApi.ts`에 정의되어 있습니다.
- `GetProjectsResponse`가 `types/projectApiTypes.ts`와 `hooks/projectHooks.ts` 두 곳에 있어 import 출처가 화면마다 다릅니다(`QuestionItem.tsx`는 훅 쪽, `SelectModal.tsx`는 types 쪽).
- 백엔드 응답 필드명이 바뀌면 이 폴더, 해당 `api/`, 그리고 응답을 매핑하는 화면(예: `CorporateSearch.tsx`, `JobResearch.tsx`, `ReportList.tsx`의 `adaptData`)을 함께 확인해야 합니다.
