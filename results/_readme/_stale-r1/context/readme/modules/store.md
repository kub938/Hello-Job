# `frontend/src/store/`

## 역할
Zustand 기반 클라이언트 전역 상태. 서버 데이터가 아니라 "화면 간에 유지해야 하는 선택/입력/인증 플래그"를 담습니다.

## 핵심 파일
- `frontend/src/store/userStore.ts` — `useAuthStore`: `isLoggedIn`, `userName`, `isLoginAlert` + setter.
- `frontend/src/store/coverLetterAnalysisStore.ts`
  - `useSelectCompanyStore`: 선택한 기업(`companyId`, `companyName`, `companyLocation`, `companySize`), 초기 `companyId: 0`.
  - `useSelectJobStore`: `jobRoleCategory`. `JobRole` 유니온 타입도 여기서 export.
- `frontend/src/store/coverLetterStore.ts`
  - `useCoverLetterStore`: `chatLog`(초기에 AI 인사 메시지 1개), `addUserMessage`, `addAiMessage`.
  - `useCoverLetterInputStore`: `inputData`(`companyAnalysisId`, `jobRoleAnalysisId`, `coverLetterTitle`, `contents[]`) + 각 setter, `addQuestion`(10개 초과 시 `toast.warning`), `setAllQuestions`.

## 다른 모듈과의 관계
- 타입: `frontend/src/types/coverLetterStoreTypes.ts`, `coverLetterTypes.ts`(`CoverLetterRequestContent`).
- `useAuthStore` 사용처: `frontend/src/App.tsx`, `components/Common/Header.tsx`, `pages/Mypage/Mypage.tsx`, `api/instance.ts`(`getState()`).
- 자소서 스토어 사용처: `pages/CoverLetterAnalysis/*`(`JobCompanyForm`, `CompanySearch`, `ReportList`, `InputQuestion`, `QuestionItem`, `SelectModal`, `CoverLetterAnalysisLayout`), `pages/CoverLetter/CoverLetter.tsx`, `InputChat.tsx`.
- `inputData`는 `InputQuestion.tsx`의 `handleComplete`에서 `POST /api/v1/cover-letter` 요청 본문으로 쓰입니다.

## 주의할 점
- 스토어에 영속화(persist)가 없어 새로고침하면 선택한 기업/분석/문항이 모두 초기화됩니다.
- `useCoverLetterStore.chatLog`는 자소서 ID/문항별로 분리되어 있지 않습니다. `getCoverLetterResponse`에는 `contentChatLog`가 있으나 `CoverLetter.tsx`에서 `chatLog` 스토어로 채워 넣는 코드는 확인하지 못했습니다.
- `addQuestion`의 10개 제한이 `InputQuestion.tsx`의 `handleAddQuestion`에도 중복 구현되어 있고, 컴포넌트가 `localContents` 로컬 상태와 스토어 `inputData.contents`를 병행해서 씁니다 — 두 상태가 어긋날 수 있으므로 문항 관련 버그는 둘 다 확인하세요.
- `coverLetterAnalysisStore.ts`는 `zustand/react`에서, 나머지는 `zustand`에서 `create`를 import 합니다.
- 인증 관련 변경은 `isLoginAlert` 흐름(스토어 → `App.tsx` 토스트)을 같이 확인하세요.
