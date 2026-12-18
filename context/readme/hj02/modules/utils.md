# utils

- **경로**: `frontend/src/utils/` (참고: `frontend/src/lib/utils.ts`)
- **역할**: 프레임워크 비의존 소형 유틸.

## 파일
- `frontend/src/utils/addCookies.ts`: 개발 모드에서 `VITE_DEV_ACCESS_TOKEN`/`VITE_DEV_REFRESH_TOKEN`을 쿠키에 설정. 이름과 달리 내부에서 `useEffect`를 쓰므로 컴포넌트 렌더 중(`App.tsx`)에서만 호출 가능.
- `frontend/src/utils/formatDate.ts`: 날짜 포맷(오늘 기준 상대 비교 포함).
- `frontend/src/utils/sseAckHandler.ts`: `POST /sse/ack`(`authApi`)로 알림 수신 확인 전송, 실패는 `console.warn`만.
- `frontend/src/lib/utils.ts`: `cn(...)` (clsx + tailwind-merge). shadcn 스타일 컴포넌트가 사용(`frontend/components.json` 참고).

## 관계
- `App.tsx`(addCookies), `hooks/sse.ts`(sseAckHandler)에서 사용. `api/instance.ts`에 의존.

## 주의할 점
- 개발용 토큰은 `.env`에서 읽으므로 로컬 로그인 문제 시 환경변수 확인.
