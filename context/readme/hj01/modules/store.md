# frontend/src/store — 클라이언트 상태 (zustand)

## 역할
여러 화면이 함께 쓰는 선택 상태와 로그인 상태를 보관합니다. 서버 데이터는 여기 두지 않고 TanStack Query 캐시를 씁니다.

## 핵심 파일
- `userStore.ts`: `isLoggedIn`, `userName`, `isLoginAlert`(로그아웃 안내 트리거)
- `interviewStore.ts`: 면접 `selectCategory`(CS·인성·자기소개서 등), `selectInterviewType`(question / practice), `selectCoverLetterId`
- `coverLetterAnalysisStore.ts`, `coverLetterStore.ts`: 자기소개서 분석 단계의 선택값, 작성 중 상태
- `scheduleStore.ts`, `deviceStore.ts`: 일정 관리 상태, 면접용 카메라·마이크 장치 선택

## 관계
- 사용처: `App.tsx`, `components/Common/Header.tsx`, `api/instance.ts`, `pages/Interview/*`, `pages/CoverLetterAnalysis/*`, `pages/Mypage/*`

## 주의할 점
- 새로고침하면 초기화됩니다(영속화 없음). 단계형 흐름 중간 화면에 직접 들어오면 선택값이 비어 있을 수 있습니다.
