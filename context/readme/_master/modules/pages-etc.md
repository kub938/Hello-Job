# frontend/src/pages — 기타 화면

## 화면
- `Home`: 랜딩
- `Login`: 소셜 로그인
- `CorporateSearch`: 기업 검색, 분석 요청 모달
- `CorporateResearch`, `JobResearch`: 기업·직무 분석 보고서 상세
- `Mypage`: `components/` 아래 ScheduleManager(일정), CoverLetterList, BookmarkedCompanies/Jobs, InterviewVideos, Account, MyCompanies, MyJobs, MyExperience, MyProject, MyInterviewDetail
- `Resume`: 인적사항. `ExperienceForm.tsx`, `ProjectForm.tsx` 입력 폼 모달

## 공통 패턴
- 화면 전용 컴포넌트는 `pages/<화면>/components`에 둡니다.

## 그 밖의 폴더
- `frontend/src/mocks`: MSW 핸들러(개발 모드에서만)
- `frontend/src/utils`, `frontend/src/lib`: 쿠키, 날짜, className 유틸
- `frontend/src/index.css`: 전역 스타일, 폰트(@font-face), 모달 공통 클래스
- `frontend/index.html`: 폰트 preload, 메타 태그
