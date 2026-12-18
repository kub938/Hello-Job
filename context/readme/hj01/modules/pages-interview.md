# frontend/src/pages/Interview — AI 모의 면접

## 역할
면접 유형 선택부터 녹화 답변, 결과 확인까지의 흐름입니다.

## 핵심 파일
- `pages/InterviewLayoutPage.tsx`: `/interview` 하위 공통 레이아웃
- `pages/TypeSelectPage.tsx` + `components/CategorySelectModal.tsx`: 유형(CS, 인성, 자기소개서) · 방식(질문 선택 / 실전) 선택 → `interviewStore`
- `pages/SelectQuestionPage.tsx`: 카테고리별 질문 선택
- `pages/CoverLetterQuestionPage.tsx` + `components/CoverLetterSelectionPanel.tsx`, `CreateCoverLetterQuestionModal.tsx`: 자기소개서 선택(무한 스크롤 목록), 자기소개서 기반 질문 생성
- `pages/PreparePage.tsx` + `components/InterviewPreparationModal.tsx`: 장치 확인, 면접 시작 요청(`useStartInterview`), 시작 중 로딩 표시
- `pages/PracticeInterviewPage.tsx` + `components/VideoDisplay.tsx`, `Timer.tsx`, `QuestionItem.tsx`: 질문별 녹화·답변 진행
- `pages/ResultPage.tsx`, `components/InterviewReview.tsx`: 결과
- `hooks/cameraStream.ts`, `hooks/useAudioStream.ts`: 카메라·마이크 스트림

## 관계
- 의존: `hooks/interviewHooks.ts`, `hooks/coverLetterHooks.ts`, `store/interviewStore.ts`, `store/deviceStore.ts`, `api/interviewApi.ts`
