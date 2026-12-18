# pages/Interview (면접)

- **경로**: `frontend/src/pages/Interview/`
- **역할**: 모의 면접 전체 플로우 — 유형/카테고리 선택 → 질문 선택 → 장치 점검 → 녹화 진행 → 완료. 라우트는 `/interview/*`(`DefaultLayout`).

## 핵심 파일
| 파일 | 역할 |
|---|---|
| `frontend/src/pages/Interview/pages/InterviewLayoutPage.tsx` | `<Outlet/>`만 렌더하는 부모 라우트 |
| `frontend/src/pages/Interview/pages/TypeSelectPage.tsx` | 면접 유형 선택 → `useInterviewStore.setSelectInterviewType` |
| `frontend/src/pages/Interview/components/CategorySelectModal.tsx` (+`CategorySelectModalLayout.tsx`) | 카테고리 선택, `useSelectCategory` 호출 후 `/interview/:category` 또는 `/interview/cover-letter`로 이동 |
| `frontend/src/pages/Interview/pages/SelectQuestionPage.tsx` | `cs`/`personality` 등 질문 목록 조회·선택 후 `/interview/prepare`로 `state` 전달 |
| `frontend/src/pages/Interview/pages/CoverLetterQuestionPage.tsx` | 자소서 기반 질문 생성/저장/선택 (`CoverLetterSelectionPanel`, `CreateCoverLetterQuestionModal` 사용) |
| `frontend/src/pages/Interview/pages/PreparePage.tsx` (560줄, 가장 큼) | 카메라·마이크·스피커 선택/점검, `useStartInterview` 후 `/interview/practice`로 이동 |
| `frontend/src/pages/Interview/pages/PracticeInterviewPage.tsx` | 질문 진행, 영상·음성 녹화, 질문별 `useCompleteQuestion` 업로드, 종료 시 `InterviewCompleteModal` |
| `frontend/src/pages/Interview/pages/ResultPage.tsx`, `ResultList.tsx` | 결과 화면. `ResultList`는 `<div>ResultList</div>` 스텁 |
| `frontend/src/pages/Interview/hooks/cameraStream.ts`, `useAudioStream.ts` | `getUserMedia` 기반 카메라/오디오 스트림·`MediaRecorder` 훅 |
| `frontend/src/pages/Interview/components/Timer.tsx`, `VideoDisplay.tsx`, `InterviewPreparationModal.tsx`, `InterviewCompleteModal.tsx` | 타이머, 영상 표시, 안내/종료 모달 |
| `frontend/src/pages/Interview/util/validRouteCategory.ts` | `:category` 검증 loader (`cs`, `cover-letter`, `personality`) |

## 관계
- 상태: `frontend/src/store/interviewStore.ts`(카테고리·유형·자소서 ID), `frontend/src/store/deviceStore.ts`(장치 선택).
- 서버: `frontend/src/hooks/interviewHooks.ts` → `frontend/src/api/interviewApi.ts`. 자소서 목록은 `api/mypageApi.ts`의 `getCoverLetterList`.
- 결과/영상 보기는 `pages/Mypage`의 `InterviewVideos.tsx`, `MyInterviewDetail.tsx` (`hooks/interviewResultHook.ts`).
- 분석 완료 알림은 `hooks/sse.ts`(`interview-feedback-completed/failed`).
- 번들: `vite.config.ts`에서 `interview` 청크.

## 주의할 점
- 페이지 간 데이터가 **store + `navigate(..., { state })` 혼합**으로 전달됨. `/interview/prepare`·`/interview/practice`로 직접 진입하면 state가 없어 `PreparePage`가 `/interview/select`로 돌려보내는 분기가 있음(`PreparePage.tsx` 190~220행 부근).
- `CategorySelectModal.tsx`에 `navigate("interview/prepare", ...)`처럼 **앞에 `/`가 없는 상대 경로** 호출이 있음 — 현재 위치에 따라 경로가 달라질 수 있으니 수정 시 확인.
- 브라우저 권한(카메라/마이크)·HTTPS 환경 의존. 로컬 디버깅 시 권한 거부 케이스 확인.
- 영상/음성은 `File`로 만들어 FormData 업로드(`api/interviewApi.ts` `completeQuestion`).
