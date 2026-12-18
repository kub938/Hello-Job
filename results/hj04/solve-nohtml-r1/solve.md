## 원인
PreparePage.tsx 의 로딩 모달이 `startInterviewMutation.isPending` 만 조건으로 써서, 면접 유형(카테고리)과 상관없이 시작 요청 중이면 "자기소개서 기반 질문을 생성중 입니다"가 떴습니다.

## 수정
`frontend/src/pages/Interview/pages/PreparePage.tsx`: 로딩 모달 조건을 `isPending && selectCategory === "cover-letter"` 로 바꿨습니다.

## 승인 기준
- CS·인성 등 다른 유형: category 가 "cover-letter" 가 아니라 모달이 뜨지 않습니다.
- 자기소개서 기반: category 가 "cover-letter" 이고 요청 중이라 모달이 뜹니다.

실행·테스트는 하지 않았고 코드만 확인했습니다.
