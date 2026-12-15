"""측정 결과 집계 리포트.

사용법
  # 구글 시트의 result, vote 탭을 CSV로 내려받은 경우
  python report.py --result-csv result.csv --vote-csv vote.csv
  # 저장소에서 바로 가져오는 경우
  CODEBASE_MAP_SINK_URL=... CODEBASE_MAP_TOKEN=... python report.py

리포트 구성
  1. 월별 해결 이슈 수 (주 지표): 도입 전 vs 도입 후
  2. 주별 HTML 사용률 (해결된 이슈 중 PR 작성자가 머지 전에 HTML을 연 비율)
  3. 사용자 투표 (도움됨 / 도움 안 됨 / 분석 오류), 주별 추이
  4. HTML 정확도
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import statistics
import sys
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime

from metrics import month_kst

VOTE_LABELS = {"helpful": "도움됨", "not_helpful": "도움 안 됨", "wrong": "분석 오류"}


# --------------------------------------------------------------- 입력 ----

def load(sheet: str, csv_path: str | None) -> list[dict]:
    if csv_path:
        with open(csv_path, encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))
    if not os.environ.get("CODEBASE_MAP_SINK_URL"):
        return []
    url = os.environ["CODEBASE_MAP_SINK_URL"] + "?" + urllib.parse.urlencode(
        {"sheet": sheet, "token": os.environ["CODEBASE_MAP_TOKEN"]})
    return json.loads(urllib.request.urlopen(url).read().decode())["rows"]


def to_bool(v) -> bool:
    return str(v).strip().lower() in ("true", "1", "yes", "예")


def to_float(v):
    try:
        return None if v in (None, "", "None") else float(v)
    except (TypeError, ValueError):
        return None


def week_of(ts: str) -> str | None:
    if not ts:
        return None
    dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    y, w, _ = dt.isocalendar()
    return f"{y}-W{w:02d}"


def fmt(x, unit="", digits=1):
    return "-" if x is None else f"{x:.{digits}f}{unit}"


def resolved_by_month(results: list[dict]) -> dict[str, int]:
    """이슈 하나는 한 번만 센다. PR 여러 개로 나눠 머지했으면 가장 이른 머지 월."""
    first = {}
    for r in results:
        m = month_kst(str(r.get("merged_at") or ""))
        if m and r.get("issue"):
            first[r["issue"]] = min(first.get(r["issue"], m), m)
    return dict(Counter(first.values()))


def after_intro(results: list[dict], cfg: dict) -> list[dict]:
    start = cfg.get("introduced_on") or ""
    if not start:
        return results
    return [r for r in results if month_kst(str(r.get("merged_at") or "")) and
            str(r.get("merged_at"))[:10] >= start]


# ------------------------------------------------------------- 섹션들 ----

def section_resolved(results, cfg) -> str:
    before = {str(k): int(v) for k, v in (cfg.get("baseline_monthly_resolved") or {}).items()}
    after = resolved_by_month(after_intro(results, cfg))
    sample = cfg.get("baseline_is_sample", True)

    out = ["## 1. 월별 해결 이슈 수 (주 지표)"]
    if before and sample:
        out.append("> ⚠️ **도입 전 수치는 가짜 샘플 데이터다.** 파이프라인 확인용이며, 이 비교를 실제 효과로 "
                   "보고하면 안 된다. 실제 도입 전 수치로 바꾼 뒤 config의 `baseline_is_sample`을 false로 둘 것.")
    out += ["", "| 월 | 구분 | 해결 수 | 출처 |", "|---|---|---|---|"]
    for m in sorted(before):
        out.append(f"| {m} | 도입 전 | {before[m]} | {'가짜 샘플' if sample else 'config 입력'} |")
    for m in sorted(after):
        out.append(f"| {m} | 도입 후 | {after[m]} | 실측 (PR 머지) |")
    if not before and not after:
        out.append("| (데이터 없음) | | | |")

    if before and after:
        b = statistics.mean(before.values())
        a = statistics.mean(after.values())
        change = (a - b) / b * 100 if b else None
        out.append(f"\n도입 전 월평균 **{b:.1f}건** → 도입 후 월평균 **{a:.1f}건** "
                   f"({'+' if a >= b else ''}{a - b:.1f}건, {fmt(change, '%')})"
                   f"{'  ← 가짜 샘플 기준' if sample else ''}")
    out.append("\n> 해결 = `Closes #번호`로 이슈에 연결된 PR이 머지된 것. 한 이슈는 한 번만 센다. "
               "월별 해결 수는 그달 들어온 이슈 양·인원·휴가에도 흔들리므로, 2~4장(실제로 쓰였는지, 맞았는지)과 "
               "함께 읽어야 HTML 효과라고 말할 수 있다.")
    return "\n".join(out)


def section_usage(results) -> str:
    html = results
    weekly = defaultdict(lambda: [0, 0])
    for r in html:
        w = week_of(r.get("merged_at", ""))
        if w:
            weekly[w][0] += 1
            weekly[w][1] += to_bool(r.get("html_viewed"))
    out = ["\n## 2. 주별 HTML 사용률 (도입 후 해결된 이슈, 머지 주 기준)",
           "| 주 | 해결 이슈 | 머지 전 열람 | 미열람 | 사용률 |", "|---|---|---|---|---|"]
    for w in sorted(weekly):
        n, v = weekly[w]
        out.append(f"| {w} | {n} | {v} | {n - v} | {v / n * 100:.0f}% |")
    if not weekly:
        out.append("| (데이터 없음) | | | | |")
    total = len(html)
    if total:
        v = sum(to_bool(r.get("html_viewed")) for r in html)
        out.append(f"\n전체 사용률: {v}/{total} ({v / total * 100:.0f}%). "
                   "사용률이 떨어질 때 투표·정확도도 같이 나빠지면 효과가 없다는 신호이고, "
                   "투표·정확도는 그대로인데 열람만 줄면 코드에 익숙해져 덜 필요해진 것일 수 있다.")
    return "\n".join(out)


def section_votes(votes) -> str:
    out = ["\n## 3. 사용자 투표 (1인 1이슈 1표)"]
    if not votes:
        out.append("(데이터 없음)")
        return "\n".join(out)
    c = Counter(v["vote"] for v in votes)
    n = sum(c.values())
    out.append("| 투표 | 수 | 비율 |")
    out.append("|---|---|---|")
    for k in ["helpful", "not_helpful", "wrong"]:
        out.append(f"| {VOTE_LABELS[k]} | {c.get(k, 0)} | {c.get(k, 0) / n * 100:.0f}% |")
    out.append(f"\n투표한 이슈 {len({v['issue'] for v in votes})}개 · 투표한 사람 {len({v['viewer'] for v in votes})}명")

    weekly = defaultdict(Counter)
    for v in votes:
        weekly[week_of(v.get("received_at", ""))][v["vote"]] += 1
    out.append("\n| 주 | 도움됨 | 도움 안 됨 | 분석 오류 | 도움됨 비율 |")
    out.append("|---|---|---|---|---|")
    for w in sorted(k for k in weekly if k):
        wc = weekly[w]
        t = sum(wc.values())
        out.append(f"| {w} | {wc['helpful']} | {wc['not_helpful']} | {wc['wrong']} "
                   f"| {wc['helpful'] / t * 100:.0f}% |")

    reasons = [(v["issue"], v["reason"]) for v in votes if v["vote"] == "wrong" and v.get("reason")]
    if reasons:
        out.append("\n최근 '분석 오류' 사유:")
        out += [f"- {i}: {r}" for i, r in reasons[-5:]]
    return "\n".join(out)


def section_accuracy(results) -> str:
    with_m = [r for r in results if to_bool(r.get("has_manifest"))]

    def avg(rows, col):
        vs = [v for v in (to_float(r.get(col)) for r in rows) if v is not None]
        return (statistics.mean(vs) * 100 if vs else None), len(vs)

    out = ["\n## 4. HTML 정확도 (manifest가 있는 모든 이슈, 열람 여부 무관)",
           "| 지표 | 평균 | n |", "|---|---|---|"]
    for col, name in [("file_recall", "파일 Recall (실제 변경 중 HTML이 짚은 비율)"),
                      ("file_precision", "파일 Precision (HTML이 짚은 것 중 실제 변경 비율)"),
                      ("module_recall", "모듈 Recall"),
                      ("module_precision", "모듈 Precision")]:
        v, n = avg(with_m, col)
        out.append(f"| {name} | {fmt(v, '%')} | {n} |")
    hits = [to_bool(r["top3_hit"]) for r in with_m if r.get("top3_hit") not in ("", None, "None")]
    out.append(f"| 상위 3개 적중률 | {fmt(sum(hits) / len(hits) * 100 if hits else None, '%')} | {len(hits)} |")

    missed = Counter()
    for r in with_m:
        missed.update(json.loads(r.get("missed_files") or "[]"))
    if missed:
        out.append("\n자주 놓친 파일: " + ", ".join(f"`{f}`({c})" for f, c in missed.most_common(5)))
    return "\n".join(out)


def build_report(results, votes, cfg) -> str:
    after = after_intro(results, cfg)
    return "\n".join([
        "# 코드베이스 맵 측정 리포트\n",
        section_resolved(results, cfg),
        section_usage(after),
        section_votes(votes),
        section_accuracy(after),
        "\n> 표본이 적은 칸(n<5)은 경향 확인용으로만 해석할 것.",
    ]) + "\n"


def main():
    from sink import load_config
    ap = argparse.ArgumentParser()
    ap.add_argument("--result-csv", "--csv", dest="result_csv")
    ap.add_argument("--vote-csv")
    args = ap.parse_args()
    results = load("result", args.result_csv)
    votes = load("vote", args.vote_csv)
    sys.stdout.write(build_report(results, votes, load_config()))


if __name__ == "__main__":
    main()
