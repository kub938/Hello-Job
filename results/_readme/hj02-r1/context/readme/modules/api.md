# api

- **경로**: `frontend/src/api/`
- **역할**: axios 인스턴스와 도메인별 엔드포인트 함수. UI/React에 의존하지 않는 순수 호출 계층.

## 핵심 파일
| 파일 | 내용 |
|---|---|
| `frontend/src/api/instance.ts` | `plainApi`, `authApi`(withCredentials) + 응답 인터셉터(401 → `/api/v1/auth/refresh` 후 재시도) |
| `frontend/src/api/api.ts` | 별도 `api` 인스턴스(dev는 baseURL `""`, 401이면 alert 후 `/login` 이동). 현재 `jobRoleAnalysisApi.ts`의 북마크 조회에서만 사용 |
| `frontend/src/api/userAuth.ts` | `getLoginUserInfo`(`GET /api/v1/auth/login`), `logout` |
| `frontend/src/api/coverLetterApi.ts` | 자소서 생성/조회/채팅/저장/완료/삭제 (`/api/v1/cover-letter`, `/cover-letter-content/...`) |
| `frontend/src/api/interviewApi.ts` | 질문 조회/생성/저장, 카테고리 선택, 연습 질문 확정, 영상·음성 업로드(FormData), 결과 |
| `frontend/src/api/companyApi.ts`, `corporateReport.ts` | 기업 검색/상세, 기업분석 목록·상세·생성·삭제 |
| `frontend/src/api/jobRoleAnalysisApi.ts` | 직무분석 조회/생성/수정/삭제/북마크 |
| `frontend/src/api/experienceApi.ts`, `projectApi.ts` | 경험/프로젝트 CRUD (`/api/v1/experience`, `/api/v1/project`) |
| `frontend/src/api/scheduleApi.ts` | 일정 CRUD, 상태 변경 |
| `frontend/src/api/mypageApi.ts` | 마이페이지용 자소서 목록/상세/삭제, 내 경험·프로젝트, 북마크/내 분석, 토큰(`/api/v1/user/token`) |

## 관계
- 호출자: `frontend/src/hooks/*`(주로), 일부 페이지/유틸 직접 호출(`utils/sseAckHandler.ts`, `App.tsx`, `Mypage.tsx`, `Interview/components/CoverLetterSelectionPanel.tsx`).
- 의존: `frontend/src/types/*`(타입), `frontend/src/store/userStore.ts`(인터셉터에서 `useAuthStore.getState()`로 로그인 상태 변경).

## 주의할 점
- 인증 필요 API는 반드시 `authApi`. `plainApi`로 401이 나면 alert + `/` 이동까지 발생.
- 인터셉터의 에러 로깅은 `plainApi`/`authApi`/`api` 3곳에 거의 같은 코드가 복제돼 있어 정책 변경 시 모두 확인 필요.
- 인터뷰 미디어 업로드는 `interviewAnswerId`를 `application/json` Blob으로 FormData에 넣는 방식(`completeQuestion`) — 서버 계약에 맞춰져 있으므로 임의로 바꾸지 말 것.
