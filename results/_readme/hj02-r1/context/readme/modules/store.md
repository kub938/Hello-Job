# store

- **경로**: `frontend/src/store/`
- **역할**: Zustand 기반 클라이언트(UI/플로우) 상태.

## 핵심 파일
| 파일 | 스토어 | 용도 |
|---|---|---|
| `frontend/src/store/userStore.ts` | `useAuthStore` | `isLoggedIn`, `userName`, `isLoginAlert` |
| `frontend/src/store/coverLetterStore.ts` | `useCoverLetterStore`, `useCoverLetterInputStore` | AI 채팅 로그(첫 메시지는 멘토 인사말 자동 삽입) / 자소서 생성 입력(제목, 기업·직무분석 ID, 문항 배열, 문항 최대 10개 제한과 경고 토스트) |
| `frontend/src/store/coverLetterAnalysisStore.ts` | `useSelectCompanyStore` 등 | 자소서 단계 1에서 선택한 기업(`companyId` 기본 -1), 직무 선택 |
| `frontend/src/store/interviewStore.ts` | `useInterviewStore` | 선택 카테고리/면접 유형(`question`\|`practice`)/자소서 ID |
| `frontend/src/store/deviceStore.ts` | `useCameraDeviceStore`, `useAudioDeviceStore`, `useSpeakerDeviceStore` | 장치 목록과 선택값 |
| `frontend/src/store/scheduleStore.ts` | `useScheduleStore` | 일정 입력 폼 |

## 관계
- `api/instance.ts` 인터셉터가 `useAuthStore.getState()`로 직접 갱신 → `App.tsx`가 구독해 로그인 안내.
- 타입은 `frontend/src/types/coverLetterStoreTypes.ts`, `scheduleTypes.ts`, `interviewApiTypes.ts` 등에 정의.
- 사용처: `pages/CoverLetterAnalysis`, `pages/CoverLetter`, `pages/Interview`, `pages/Mypage/Schedule`, `components/Common/Header.tsx`.

## 주의할 점
- 스토어는 영속화(persist)되지 않음. 새로고침하면 초기화.
- `useCoverLetterInputStore.resetAllInputs`와 초기값이 코드에 중복되어 있어 초기 구조를 바꾸면 두 곳을 같이 수정.
- 일부 스토어가 `zustand/react`에서 import(`coverLetterAnalysisStore.ts`, `interviewStore.ts`), 나머지는 `zustand` — 동작은 같지만 일관성 없음.
