## 원인
204 응답 시 `response.data`가 빈 문자열("")이 되는데, 자소서 분석 화면의 `ReportList.tsx`가 `if (!data) return;`으로 falsy 값을 로딩과 구분하지 못해 화면이 통째로 비어 보였다. (이슈에 화면이 특정되지 않아, 204가 올 수 있는 이 목록 화면에서 처리함)

## 수정
`frontend/src/pages/CoverLetterAnalysis/components/ReportList.tsx`
- 가드를 `data === undefined`(로딩 중)일 때만 return 하도록 변경 → 204("")는 `adaptData`에서 빈 배열로 처리됨.
- 목록이 비어 있으면 "데이터가 없습니다" 안내 표시.

## 승인 기준
- 204: 에러 없이 '데이터가 없습니다' 상태와 추가 버튼이 보임.
- 200: 데이터가 있으면 기존 렌더링 그대로.
