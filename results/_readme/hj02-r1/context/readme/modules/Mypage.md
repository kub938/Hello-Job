# pages/Mypage (마이페이지)

- **경로**: `frontend/src/pages/Mypage/`
- **역할**: `/mypage/*`(`BlankLayout`, 자체 사이드바). 일정, 자소서, 북마크, 내 분석, 경험/프로젝트, 면접 영상, 계정.

## 핵심 파일
| 파일 | 역할 |
|---|---|
| `frontend/src/pages/Mypage/Mypage.tsx` | 사이드 메뉴(일정 관리, 자기소개서 목록, 기업/직무 분석 즐겨찾기, 나의 기업/직무 분석, 나의 프로젝트/경험, 모의 면접 영상, 계정 설정) + `<Outlet/>`. 로그아웃(`userAuthApi.logout`) 처리 |
| `.../components/ScheduleManager.tsx` + `Schedule/Calendar.tsx`, `ScheduleCard.tsx`, `ScheduleModal.tsx`, `ScheduleStepCard.tsx` | 일정/채용 단계 관리 (`/mypage`, `/mypage/schedule` 기본 화면) |
| `.../components/CoverLetterList.tsx`, `ReadCoverLetter.tsx` | 자소서 목록/열람 (→ `/cover-letter/:id`) |
| `.../components/BookmarkedCompanies.tsx`, `BookmarkedJobs.tsx`, `MyCompanies.tsx`, `MyJobs.tsx` | 북마크/내 분석 |
| `.../components/MyExperience/*`, `MyProject/*` | 경험·프로젝트 목록/상세/편집 (`pages/Resume/ExperienceForm.tsx`, `ProjectForm.tsx` 재사용) |
| `.../components/InterviewVideos.tsx`, `MyInterviewDetail.tsx` | 면접 영상 목록/상세 (`hooks/interviewResultHook.ts`) |
| `.../components/Account.tsx`, `MypageHeader.tsx` | 계정, 상단 헤더 |

## 관계
- API/훅: `hooks/scheduleHooks.ts`, `mypageHooks.ts`, `experienceHooks.ts`, `projectHooks.ts`, `interviewResultHook.ts` → `api/scheduleApi.ts`, `mypageApi.ts` 등.
- 상태: `store/scheduleStore.ts`(일정 입력 폼).
- 면접 완료 모달과 SSE 토스트가 `/mypage/interviews-videos`로 이동시킴.
- 번들: `mypage` 청크. 경험/프로젝트 페이지만 `routes.tsx`에서 lazy.

## 주의할 점
- 라우트 매핑은 `frontend/src/routes/routes.tsx`와 `Mypage.tsx`의 메뉴 배열 두 곳에서 관리됨. 메뉴 추가 시 둘 다 수정.
- 메뉴 배열에 `interview-detail`은 없음(상세는 목록에서 진입).
- `ScheduleManager.tsx`는 `useQueryClient`를 직접 사용하므로, 일정 쿼리 키를 바꿀 때 `hooks/scheduleHooks.ts`와 함께 확인.
