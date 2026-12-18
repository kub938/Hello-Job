## 원인
작성 상태 쿼리(`useGetContentStatus`)의 queryKey가 `["cover-letter-status"]`로 고정이라 자기소개서 간 캐시가 공유되고, 저장(`useSaveCoverLetter`) 후 이 쿼리를 무효화하지 않아 이전 상태가 계속 보였음.

## 수정
`frontend/src/hooks/coverLetterHooks.ts`
- queryKey에 `coverLetterId` 추가 → `["cover-letter-status", coverLetterId]`
- `useSaveCoverLetter`에 `onSuccess`로 `["cover-letter-status"]` 무효화(`useQueryClient`) 추가

## 승인 기준
- 저장 성공 시 상태 쿼리가 refetch되어 새로고침 없이 갱신됨.
- 키에 coverLetterId가 포함되어 다른 자기소개서의 상태가 섞이지 않음.
