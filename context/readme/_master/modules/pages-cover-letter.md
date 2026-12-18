# frontend/src/pages/CoverLetter, CoverLetterAnalysis — 자기소개서

## 역할
- `CoverLetterAnalysis` (`/cover-letter`): 자기소개서 생성 전 단계형 입력. 직무 선택 → 기업 선택 → 문항 입력(`components/LetterStep`, `NavigateButton`, `JobCompanyForm`, `InputQuestion`, `ReportList`)
- `CoverLetter` (`/cover-letter/:id`): 생성된 자기소개서 편집. 문항 단계 이동(`components/QuestionStep.tsx`, 문항별 작성 상태 표시), 편집기(`CoverLetterEditor.tsx`), AI 첨삭 채팅(`InputChat.tsx`)

## 관계
- 의존: `hooks/coverLetterHooks.ts`(조회·저장·채팅·상태), `store/coverLetterAnalysisStore.ts`, `store/coverLetterStore.ts`, `api/coverLetterApi.ts`

## 주의할 점
- 분석 단계 선택값은 zustand 스토어라 새로고침 시 사라집니다.
