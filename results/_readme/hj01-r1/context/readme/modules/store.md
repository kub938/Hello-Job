# store (`frontend/src/store/`)

## 역할
zustand로 만든 클라이언트 전역 상태. 서버 데이터는 react-query가 담당하고, 여기에는 로그인 플래그, 다단계 폼 입력값, 면접 선택값, 장치 선택값처럼 화면 간 공유되는 값만 둡니다.

## 핵심 파일
| 파일 | export | 내용 |
|---|---|---|
| `frontend/src/store/userStore.ts` | `useAuthStore` | `isLoggedIn`, `userName`, `isLoginAlert` + setter. `App.tsx`가 채우고 `api/instance.ts`가 `getState()`로 갱신 |
| `frontend/src/store/coverLetterStore.ts` | `useCoverLetterStore` | AI 챗 `chatLog`. `setChatLog`는 항상 맨 앞에 멘토 인사 메시지를 붙임. `addUserMessage`, `addAiMessage` |
| | `useCoverLetterInputStore` | 자소서 생성 입력(`inputData`: 기업분석/직무분석 id, 제목, `contents[]`). `addQuestion`은 10개 초과 시 경고 토스트, `resetAllInputs` |
| `frontend/src/store/coverLetterAnalysisStore.ts` | `useSelectCompanyStore` | 선택 기업(`companyId` 기본값 `-1`이 "미선택") + `resetSelectCompany` |
| | `useSelectJobStore` | `jobRoleCategory` 문자열, `JobRole` 타입 |
| `frontend/src/store/interviewStore.ts` | `useInterviewStore` | `selectCategory`, `selectInterviewType`(`"question"`/`"practice"`/`null`), `selectCoverLetterId` |
| `frontend/src/store/deviceStore.ts` | `useCameraDeviceStore`, `useAudioDeviceStore`, `useSpeakerDeviceStore` | 장치 목록과 선택된 `deviceId` |
| `frontend/src/store/scheduleStore.ts` | `useScheduleStore` | 일정 생성/수정 폼 값 |

## 다른 모듈과의 관계
- 쓰는 곳: `pages/CoverLetterAnalysis/*`, `pages/CoverLetter/*`, `pages/Interview/*`, `pages/Mypage/components/Schedule*`, `hooks/stepValidationHook.ts`, `components/Common/Header.tsx`, `App.tsx`
- 타입은 `types/coverLetterStoreTypes.ts`, `types/scheduleTypes.ts`, `types/interviewApiTypes.ts` 등에서 가져옴
- `api/instance.ts`가 `useAuthStore`를 import합니다(api → store).

## 주의할 점
- `useCoverLetterInputStore`의 초기값 객체가 스토어 초기화와 `resetAllInputs`에 복붙돼 있어 필드를 추가하면 두 곳을 같이 고쳐야 합니다.
- 자소서 생성 성공 후 `InputQuestion.tsx`가 `resetAllInputs`, `resetSelectCompany`, `resetJobRoleCategory`를 수동으로 호출합니다. 새 스토어를 마법사에 추가하면 이 리셋 목록도 갱신해야 합니다.
- 스토어는 새로고침 시 사라집니다(persist 없음). `useInterviewStore`에 의존하는 `PreparePage`는 새로고침하면 유형이 `null`이 되어 `/interview/select`로 돌려보내는 분기(`alert`)를 탑니다.
- 면접 질문 목록 등 응답 데이터는 스토어가 아니라 router location state로 전달됩니다.
- `coverLetterStore.ts`의 `setChatLog`에 `console.log`가 있고 `addQuestion`은 스토어 안에서 토스트를 호출합니다(UI 부수효과가 스토어에 있음).
