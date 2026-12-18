# types

- **경로**: `frontend/src/types/`
- **역할**: API 요청/응답, 스토어, 에러 UI의 TypeScript 타입 모음 (런타임 코드 없음).

## 파일
- `frontend/src/types/coverLetterTypes.ts`, `coverLetterApiType.ts`, `coverLetterStoreTypes.ts`: 자소서 생성 요청, 문항, API 응답, 채팅/입력 스토어 타입
- `frontend/src/types/interviewApiTypes.ts`: `InterviewCategory`(`null | "cover-letter" | "cs" | "personality"`), 질문/시작 응답 등
- `frontend/src/types/interviewResult.ts`, `interviewType.ts`: 면접 결과 목록·상세
- `frontend/src/types/coporateResearch.ts`(파일명 오타 그대로), `jobResearch.ts`: 기업/직무 분석
- `frontend/src/types/mypage.ts`, `projectApiTypes.ts`, `scheduleApiTypes.ts`, `scheduleTypes.ts`: 마이페이지, 프로젝트, 일정
- `frontend/src/types/errorTypes.ts`: `RenderErrorHandlerProps`, `ErrorPageProps`

## 관계
- `api/*`, `hooks/*`, `store/*`, `pages/*`가 import. 다른 모듈에 의존하지 않음(단방향).

## 주의할 점
- 자소서 관련 타입이 3개 파일로 나뉘어 있음. 새 타입은 용도(요청/응답/스토어)에 맞는 파일에 추가.
- 파일명 `coporateResearch.ts`는 오타지만 import 경로가 이 이름이므로 변경 시 전체 수정 필요.
