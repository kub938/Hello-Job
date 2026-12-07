"""측정 로직 (순수 함수만 모아둔 파일 - 네트워크 호출 없음, 테스트 대상).

- 근무시간 기준 리드타임 계산
- HTML 열람 여부 판정 (첫 커밋 '이전'에 PR 작성자가 열람했는가)
- HTML 정확도 계산 (HTML이 가리킨 파일 vs 최종 PR 변경 파일)
- 난이도 결정 (이슈 라벨)
- 이슈 키 추출 (브랜치 / PR 본문)
"""
from __future__ import annotations

import fnmatch
import re
from datetime import datetime, timedelta, timezone


# ---------------------------------------------------------------- 시간 ----

def parse_time(value: str) -> datetime:
    """ISO 8601 문자열 -> timezone-aware datetime (UTC)."""
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def business_hours_between(start: datetime, end: datetime, cfg: dict) -> float:
    """start~end 사이의 '근무시간'만 시간 단위로 합산한다.

    cfg 예: {"utc_offset_hours": 9, "start_hour": 10, "end_hour": 19,
             "weekdays": [0,1,2,3,4]}   # 0=월요일
    퇴근 후·주말에 비어 있던 시간이 리드타임을 부풀리지 않게 하기 위함.
    """
    if end <= start:
        return 0.0
    tz = timezone(timedelta(hours=cfg.get("utc_offset_hours", 9)))
    s, e = start.astimezone(tz), end.astimezone(tz)
    total = timedelta()
    day = s.replace(hour=0, minute=0, second=0, microsecond=0)
    while day <= e:
        if day.weekday() in cfg.get("weekdays", [0, 1, 2, 3, 4]):
            work_start = day.replace(hour=cfg.get("start_hour", 10))
            work_end = day.replace(hour=cfg.get("end_hour", 19))
            lo, hi = max(s, work_start), min(e, work_end)
            if hi > lo:
                total += hi - lo
        day += timedelta(days=1)
    return round(total.total_seconds() / 3600, 2)


def wall_hours_between(start: datetime, end: datetime) -> float:
    return round((end - start).total_seconds() / 3600, 2)


# ------------------------------------------------------------- 이슈 키 ----

def extract_issue_key(branch: str, cfg: dict) -> str | None:
    """브랜치 이름 -> 이슈 키.  12-fix-login, feature/12-fix, issue-12 -> GH-12
    (GitHub 이슈 사이드바의 'Create a branch'는 '12-제목' 형식으로 만든다)"""
    m = re.search(cfg["branch_issue_pattern"], branch or "")
    return f"{cfg['issue_key_prefix']}{m.group(1)}" if m else None


CLOSING_RE = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s*:?\s+#(\d+)", re.I)


def issue_key_from_pr(pr: dict, cfg: dict) -> str | None:
    """PR 본문의 'Closes #12'가 우선, 없으면 브랜치 이름."""
    m = CLOSING_RE.search(pr.get("body") or "")
    if m:
        return f"{cfg['issue_key_prefix']}{m.group(1)}"
    return extract_issue_key(pr["head"]["ref"], cfg)


def issue_number(key: str, cfg: dict) -> int:
    return int(key[len(cfg["issue_key_prefix"]):])


# ---------------------------------------------------------- 열람 여부 ----

def first_view_before(views: list[dict], viewer: str, deadline: datetime | None) -> datetime | None:
    """viewer(GitHub 아이디)가 deadline(첫 커밋) 이전에 처음 열람한 시각.

    첫 커밋 '이후'의 열람은 파악에 쓰였다고 볼 수 없으므로 제외한다.
    deadline이 없으면(커밋 정보 없음) 모든 열람을 인정한다.
    """
    viewer = (viewer or "").strip().lower()
    times = []
    for v in views:
        if (v.get("viewer") or "").strip().lower() != viewer:
            continue
        t = parse_time(v["viewed_at"])
        if deadline is None or t <= deadline:
            times.append(t)
    return min(times) if times else None


# ------------------------------------------------------------ 정확도 ----

def is_ignored(path: str, patterns: list[str]) -> bool:
    for pat in patterns:
        if fnmatch.fnmatch(path, pat):
            return True
        # "**/x" 패턴이 루트 경로의 x 에도 걸리도록
        if pat.startswith("**/") and fnmatch.fnmatch(path, pat[3:]):
            return True
    return False


def normalize_path(path: str) -> str:
    path = path.strip().replace("\\", "/")
    while path.startswith("./"):
        path = path[2:]
    return path.lstrip("/")


def to_module(path: str, depth: int) -> str:
    """src/order/service/OrderService.ts, depth=2 -> src/order
    depth=0 이면 파일이 들어 있는 폴더 (Java라면 패키지) -> src/order/service
    파일 하나 수준에서는 빗나갔어도 '같은 모듈'을 가리켰는지 보기 위함."""
    parts = path.split("/")
    if depth <= 0:
        return "/".join(parts[:-1]) or parts[0]
    if len(parts) <= depth:  # 파일이 depth보다 얕으면 디렉터리 부분만
        return "/".join(parts[:-1]) or parts[0]
    return "/".join(parts[:depth])


def _prf(predicted: set, actual: set) -> dict:
    hit = predicted & actual
    precision = len(hit) / len(predicted) if predicted else None
    recall = len(hit) / len(actual) if actual else None
    if precision and recall:
        f1 = 2 * precision * recall / (precision + recall)
    else:
        f1 = 0.0 if (precision == 0 or recall == 0) else None
    r = lambda x: None if x is None else round(x, 3)
    return {
        "precision": r(precision),
        "recall": r(recall),
        "f1": r(f1),
        "hit": sorted(hit),
        "missed": sorted(actual - predicted),   # PR에서 바뀌었는데 HTML엔 없던 것
        "extra": sorted(predicted - actual),    # HTML엔 있는데 PR에서 안 바뀐 것
    }


def accuracy(predicted_files: list[str], changed_files: list[str],
             module_depth: int, ignore_patterns: list[str], top_k: int = 3) -> dict:
    """HTML이 가리킨 파일 vs 최종 PR 변경 파일.

    - file 수준: 정확히 같은 파일을 짚었는가
    - module 수준: 같은 모듈(디렉터리)을 짚었는가
    - top_k_hit: HTML 관련도 상위 k개 안에 실제 변경 파일이 하나라도 있는가
      (predicted_files는 관련도 순으로 정렬돼 있다고 가정)
    """
    pred = [normalize_path(p) for p in predicted_files if p and p.strip()]
    actual = [normalize_path(p) for p in changed_files]
    actual = [p for p in actual if not is_ignored(p, ignore_patterns)]

    pred_set, actual_set = set(pred), set(actual)
    file_level = _prf(pred_set, actual_set)
    module_level = _prf({to_module(p, module_depth) for p in pred_set},
                        {to_module(p, module_depth) for p in actual_set})

    top = pred[:top_k]
    return {
        "predicted_count": len(pred_set),
        "changed_count": len(actual_set),
        "file": file_level,
        "module": module_level,
        f"top{top_k}_hit": (any(p in actual_set for p in top) if top and actual_set else None),
    }


# ------------------------------------------------------------ 난이도 ----

def difficulty_bucket(labels: list[str], cfg: dict) -> str | None:
    """이슈/PR 라벨 difficulty:S|M|L -> S|M|L"""
    prefix = cfg.get("label_prefix", "difficulty:")
    for label in labels or []:
        if label.lower().startswith(prefix.lower()):
            return label[len(prefix):].strip().upper() or None
    return None
