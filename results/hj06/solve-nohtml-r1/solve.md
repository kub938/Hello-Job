## 원인
입력 폼(기업/직무 분석 생성 등)을 띄우는 공통 컴포넌트 `DetailModal`이 오버레이(배경) 클릭 시 `onClose()`를 호출했습니다. 그래서 바깥을 누르면 입력 중이던 내용이 사라졌습니다.

## 수정
`frontend/src/components/Common/DetailModal.tsx`
- 오버레이 클릭 닫기 핸들러(`handleOverlayClick`)와 `onClick` 연결을 제거했습니다.
- children을 `relative` 래퍼로 감싸고 오른쪽 위에 X(`✕`, aria-label "닫기") 버튼을 추가했습니다. 이 버튼이 `onClose`를 호출합니다.

## 승인 기준
- 바깥(어두운 배경)을 눌러도 닫히지 않습니다. 오버레이에 클릭 핸들러가 없습니다.
- 모달 오른쪽 위 X 버튼으로 닫을 수 있습니다.

## 참고
DetailModal을 쓰는 모든 모달(상세 보기 포함)에 같은 동작이 적용됩니다. 확인/취소형 `components/Modal.tsx`는 건드리지 않았습니다. 빌드와 테스트는 실행하지 않았습니다.
