# pages/CoverLetterAnalysis (자소서 생성 입력 단계)

- **경로**: `frontend/src/pages/CoverLetterAnalysis/`
- **역할**: `/cover-letter` 화면. 자소서를 만들기 전에 기업/직무 → 기업분석 → 직무분석 → 문항 입력을 단계(step)로 진행하고 서버에 자소서를 생성.

## 핵심 파일
| 파일 | 역할 |
|---|---|
| `frontend/src/pages/CoverLetterAnalysis/CoverLetterAnalysis.tsx` | `nowStep`(0~3) state 관리. 0: `JobCompanyForm`, 1·2: `ReportList`, 3: `InputQuestion`. (함수 이름은 `CoverLetter`지만 export는 이 파일) |
| `.../components/CoverLetterAnalysisLayout.tsx`, `LetterStep.tsx` | 단계별 제목/부제목, 스텝 표시 |
| `.../components/NavigateButton.tsx` | 이전/다음 버튼, 마지막 단계에서 생성 모달 오픈 |
| `.../components/JobCompanyForm.tsx` | 기업·직무 선택 폼 (`SearchInputModal/CompanySearch.tsx`, `JobSearch.tsx`) |
| `.../components/ReportList.tsx` | 기업분석/직무분석 선택 목록 (`SelectModal/`, `AddModal/AddAnalysisModal.tsx`) |
| `.../InputQuestion/InputQuestion.tsx`, `QuestionItem.tsx` | 문항·경험·프로젝트 입력, `useCreateCoverLetter` 후 `navigate(`${coverLetterId}`)` |

## 관계
- 상태: `frontend/src/store/coverLetterAnalysisStore.ts`(선택 기업/직무), `frontend/src/store/coverLetterStore.ts`의 `useCoverLetterInputStore`(최종 요청 데이터).
- 검증: `frontend/src/hooks/stepValidationHook.ts`(0단계 기업 선택, 1단계 기업분석 선택 검증).
- API: `hooks/coverLetterHooks.ts` → `api/coverLetterApi.ts`. 경험/프로젝트 선택은 `pages/Resume/ExperienceForm.tsx`, `ProjectForm.tsx` 재사용.
- 결과 화면은 `pages/CoverLetter`(`/cover-letter/:id`).
- 번들: `cover-letter-analysis` 청크.

## 주의할 점
- 단계 이동이 URL이 아니라 state이므로 새로고침하면 0단계로 돌아감(스토어도 비영속). 라우트에 선언된 `select-job` 등 자식 경로는 실제 사용되지 않음.
- 이 폴더 경로를 `vite.config.ts` manualChunks가 문자열로 비교함. 폴더 이름을 바꾸면 청크 분리가 조용히 깨짐.
- 문항은 최대 10개(스토어에서 제한).
- 주석 처리된 URL 기반 단계 로직이 남아 있음.
