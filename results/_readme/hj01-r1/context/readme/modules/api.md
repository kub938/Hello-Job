# api (`frontend/src/api/`)

## 역할
axios 인스턴스 정의와 백엔드 엔드포인트별 호출 함수 모음. 컴포넌트/훅은 axios를 직접 쓰지 않고 이 폴더의 함수를 호출합니다(예외: `frontend/src/utils/sseAckHandler.ts`는 `authApi`를 직접 사용).

## 핵심 파일
| 파일 | 내용 |
|---|---|
| `frontend/src/api/instance.ts` | `authApi`(쿠키 포함, 401 시 `POST /api/v1/auth/refresh` 후 1회 재시도), `plainApi`(쿠키 없음) |
| `frontend/src/api/api.ts` | 별도 `api` 인스턴스. DEV면 baseURL `""`, 아니면 `https://k12b105.p.ssafy.io`. 401이면 `alert` 후 `/login` |
| `frontend/src/api/userAuth.ts` | `getLoginUserInfo`(`GET /api/v1/auth/login`), `logout` |
| `frontend/src/api/coverLetterApi.ts` | 자소서 생성/조회/챗/저장/완료/삭제 (`/api/v1/cover-letter*`, `/api/v1/cover-letter-content/*`) |
| `frontend/src/api/interviewApi.ts` | `interviewApi`(질문 조회·생성·저장, 면접 시작, 답변 업로드, 메모)와 `interviewResultApi`(결과 목록/상세/삭제) |
| `frontend/src/api/corporateReport.ts` | `corporateListApi`(기업 검색), `corporateReportApi`(기업분석 목록/상세/북마크/생성) |
| `frontend/src/api/companyApi.ts` | 기업 검색·상세·북마크 조회 |
| `frontend/src/api/jobRoleAnalysisApi.ts` | 직무분석 CRUD, 북마크 (`api` 인스턴스와 `authApi`를 혼용) |
| `frontend/src/api/mypageApi.ts` | 마이페이지 자소서 목록/상세, 프로젝트·경험 목록/상세/수정/삭제, 내 분석, 북마크 전체 조회, 토큰(`getToken`) |
| `frontend/src/api/experienceApi.ts`, `projectApi.ts` | 경험/프로젝트 등록·조회 |
| `frontend/src/api/scheduleApi.ts` | `/api/v1/schedule` CRUD |

## 인증 동작
1. `authApi` 응답 인터셉터가 401을 받으면 `_retry` 플래그를 세우고 `POST /api/v1/auth/refresh` 호출 → 성공 시 원 요청 재실행.
2. 재발급 실패나 재시도 후 401은 `useAuthStore.getState()`로 `isLoggedIn=false`, `isLoginAlert=true` 설정 → `App.tsx`가 토스트와 `/login` 이동 처리.
3. 400/403/404/413/422 등은 `console.error`만 하고 에러를 그대로 reject합니다. 에러 UI는 호출한 훅/페이지(`onError` 토스트 등)나 react-query의 `throwOnError`(에러 바운더리)가 맡습니다.

## 다른 모듈과의 관계
- 사용자: `hooks/*`(주로), 일부 `pages/*`(직접 import — `CorporateResearch`, `JobResearch`, `Mypage` 하위, `CorporateSearch`, `Interview/components/CoverLetterSelectionPanel.tsx`), `utils/sseAckHandler.ts`
- 요청/응답 타입은 `frontend/src/types/*`에서 import. `experienceApi.ts`의 `GetExperienceResponse`, `PostExperienceRequest`는 페이지가 `@/api/experienceApi`에서 직접 가져다 씁니다.
- 인증 실패 시 `store/userStore.ts`를 갱신합니다(단방향 의존 `api → store`).

## 주의할 점
- `instance.ts`의 `baseURL`은 `import.meta.env.BASE_URL`(보통 `/`)입니다. 로컬은 `vite.config.ts`의 `/api` 프록시에 의존하므로 `/api`가 아닌 경로(`/sse/*`)는 프록시되지 않습니다. SSE URL은 `hooks/sse.ts`에 절대 URL로 하드코딩돼 있습니다.
- `plainApi`는 `instance.ts` 밖에서 사용처가 발견되지 않았고, `api.ts`의 `api`는 `jobRoleAnalysisApi.ts`에서만 import됩니다. 새 코드는 `authApi`를 쓰는 것이 기존 다수 관례입니다.
- 401 처리가 인스턴스마다 다릅니다(`authApi`: 재발급+스토어 플래그, `api`: alert+강제 이동, `plainApi`: alert+`/`). 직무분석 일부 호출이 `api`를 쓰므로 그쪽에서 만료가 나면 UX가 다르게 보입니다.
- `interviewApi.ts` 하단의 주석 처리된 `getInterview` 블록은 죽은 코드입니다.
- `interviewApi.completeQuestion`은 `FormData`를 직접 구성하며 `interviewAnswerId`를 `application/json` Blob으로 넣습니다. 서버 스펙과 맞물려 있으니 변경에 주의하세요.
- `interviewApi.addCoverLetterMemo`는 본문을 `{ memoData }`로 한 번 더 감쌉니다. 의도인지 확인 후 수정하세요.
