# pages/CoverLetter (자소서 작성/AI 채팅)

- **경로**: `frontend/src/pages/CoverLetter/`
- **역할**: `/cover-letter/:id` 화면(`StandardLayout`). 생성된 자소서의 문항별 에디터와 AI 멘토 채팅.

## 핵심 파일
| 파일 | 역할 |
|---|---|
| `frontend/src/pages/CoverLetter/CoverLetter.tsx` | `useParams`의 `id`(coverLetterId)로 `useGetFirstCoverLetter`, `useGetContentStatus` 조회. 선택 문항, 입력값, 글자수 state 관리, 메시지 전송(`useSendMessage`)/저장(`useSaveCoverLetter`) |
| `frontend/src/pages/CoverLetter/components/CoverLetterEditor.tsx` | 본문 편집, 완료(`useCompleteCoverLetter`) |
| `frontend/src/pages/CoverLetter/components/InputChat.tsx` | 채팅 입력창 |
| `frontend/src/pages/CoverLetter/components/QuestionStep.tsx` | 문항 탭/스텝 (`QuestionStepProps`는 `types/coverLetterTypes.ts`) |

## 관계
- 상태: `frontend/src/store/coverLetterStore.ts`의 `useCoverLetterStore`(chatLog, 첫 AI 인사말 자동 삽입).
- API: `frontend/src/hooks/coverLetterHooks.ts` → `frontend/src/api/coverLetterApi.ts`(`/api/v1/cover-letter-content/{id}`, `.../chat`, `/cover-letter/status/{id}`).
- 진입: `pages/CoverLetterAnalysis/InputQuestion/InputQuestion.tsx`(생성 후 이동), `pages/Mypage/components/ReadCoverLetter.tsx`(목록에서 열기).
- 응답 렌더링에 `react-markdown`, 로딩 표시에 `react-spinners` 사용. `useIsMutating({ mutationKey: ["send-message"] })`로 전송 중 상태 확인 — 이 mutationKey를 바꾸면 로딩 표시가 깨짐.
- 번들: `cover-letter` 청크.

## 주의할 점
- 문항 선택은 `selectQuestionNumber`(인덱스)로 `contentIds[인덱스]`를 가져오는 연쇄 쿼리 구조.
- `useGetFirstCoverLetter`/`CoverLetter.tsx`에 디버깅용 `console.log`가 있음.
- 채팅 로그는 전역 스토어라 다른 자소서로 이동할 때 `setChatLog`로 재설정되는지 확인 필요.
