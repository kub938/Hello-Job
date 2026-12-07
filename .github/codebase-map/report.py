"""측정 결과 집계 리포트.

사용법
  # 구글 시트의 result, vote 탭을 CSV로 내려받은 경우
  python scripts/report.py --result-csv result.csv --vote-csv vote.csv
  # 저장소에서 바로 가져오는 경우
  CODEBASE_MAP_SINK_URL=... CODEBASE_MAP_TOKEN=... python scripts/report.py

리포트 구성
  1. 데이터 개요 + A/B 배정 균형 확인
  2. A/B 비교: 브랜치 생성 → 첫 커밋 (control vs html 전체 vs html 열람 vs html 미열람)
  3. 주별 HTML 사용 추이 (html 그룹 이슈 중 첫 커밋 전에 열람한 비율)
  4. 사용자 투표 (도움됨 / 도움 안 됨 / 분석 오류), 주별 추이
  5. HTML 정확도
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import random
import statistics
import sys
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime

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


# --------------------------------------------------------------- 통계 ----

def pctl(values: list[float], q: float):
    if not values:
        return None
    s = sorted(values)
    k = (len(s) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def permutation_p(a: list[float], b: list[float], n_iter: int = 10000, seed: int = 0):
    """두 그룹 중앙값 차이가 우연히 나올 확률(양측). 표본이 작아도 쓸 수 있는 방법."""
    if len(a) < 2 or len(b) < 2:
        return None
    rng = random.Random(seed)
    observed = abs(statistics.median(a) - statistics.median(b))
    pooled, na, hits = a + b, len(a), 0
    for _ in range(n_iter):
        rng.shuffle(pooled)
        if abs(statistics.median(pooled[:na]) - statistics.median(pooled[na:])) >= observed:
            hits += 1
    return hits / n_iter


def fmt(x, unit="", digits=1):
    return "-" if x is None else f"{x:.{digits}f}{unit}"


def leads(rows):
    return [v for v in (to_float(r.get("lead_hours_business")) for r in rows) if v is not None]


# ------------------------------------------------------------- 섹션들 ----

def ab_arms(results: list[dict]) -> dict[str, list[dict]]:
    html = [r for r in results if r.get("ab_group") == "html"]
    return {
        "control (HTML 없음)": [r for r in results if r.get("ab_group") == "control"],
        "html 전체": html,
        "html · 열람": [r for r in html if to_bool(r.get("html_viewed"))],
        "html · 미열람": [r for r in html if not to_bool(r.get("html_viewed"))],
    }


def section_overview(results, assignments) -> str:
    out = ["## 1. 데이터 개요"]
    by_group = Counter(r.get("ab_group", "미배정") for r in results)
    out.append(f"측정 완료 이슈 {len(results)}건 · " +
               " · ".join(f"{k} {v}건" for k, v in sorted(by_group.items())))
    if assignments:
        a = Counter(r["group"] for r in assignments)
        out.append(f"배정된 이슈 {len(assignments)}건 · html {a.get('html', 0)} / control {a.get('control', 0)}")
    h, c = by_group.get("html", 0), by_group.get("control", 0)
    if h + c >= 10 and min(h, c) / max(h, c) < 0.7:
        out.append("> ⚠️ 측정 완료 건수가 한쪽으로 치우침. 배정은 반반인데 한 그룹만 PR이 덜 머지됐다면 "
                   "그 자체가 차이일 수 있으니 미완료 이슈를 확인할 것.")
    return "\n".join(out)


def section_ab(results) -> str:
    arms = ab_arms(results)
    out = ["\n## 2. A/B 비교: 브랜치 생성 → 첫 커밋 (근무시간)",
           "| 그룹 | n | 중앙값 | p75 |", "|---|---|---|---|"]
    for name, rows in arms.items():
        vs = leads(rows)
        out.append(f"| {name} | {len(vs)} | {fmt(statistics.median(vs) if vs else None, 'h')} "
                   f"| {fmt(pctl(vs, .75), 'h')} |")

    c, h = leads(arms["control (HTML 없음)"]), leads(arms["html 전체"])
    p = permutation_p(c, h)
    if p is not None:
        diff = statistics.median(c) - statistics.median(h)
        out.append(f"\ncontrol 대비 html 전체 중앙값 차이: **{fmt(diff, 'h')}** "
                   f"(순열검정 p={p:.3f}{', 우연일 가능성 낮음' if p < 0.05 else ', 아직 우연과 구분 어려움'})")
    out.append("\n> 주 비교는 **control vs html 전체**. 무작위 배정이 지켜지는 비교라 공정하다. "
               "'html · 열람'은 열어본 사람만 고른 집단이라 효과가 부풀려질 수 있으니 참고용으로 본다.")

    out.append("\n### 레벨 × 난이도별 중앙값 (n)")
    groups = sorted({(r.get("level", "미분류"), r.get("difficulty", "미분류")) for r in results})
    out.append("| 레벨 · 난이도 | control | html 전체 | html · 열람 |")
    out.append("|---|---|---|---|")
    for lv, df in groups:
        cells = []
        for name in ["control (HTML 없음)", "html 전체", "html · 열람"]:
            vs = leads([r for r in arms[name] if r.get("level") == lv and r.get("difficulty") == df])
            cells.append(f"{fmt(statistics.median(vs), 'h')} ({len(vs)})" if vs else "-")
        out.append(f"| {lv} · {df} | " + " | ".join(cells) + " |")

    out.append("\n### 사람별 중앙값 (n) — 같은 사람 안에서 비교")
    out.append("| 사람 | control | html 전체 |")
    out.append("|---|---|---|")
    for person in sorted({r.get("author", "") for r in results}):
        cells = []
        for name in ["control (HTML 없음)", "html 전체"]:
            vs = leads([r for r in arms[name] if r.get("author") == person])
            cells.append(f"{fmt(statistics.median(vs), 'h')} ({len(vs)})" if vs else "-")
        out.append(f"| {person} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def section_usage(results) -> str:
    html = [r for r in results if r.get("ab_group") == "html"]
    weekly = defaultdict(lambda: [0, 0])
    for r in html:
        w = week_of(r.get("merged_at", ""))
        if w:
            weekly[w][0] += 1
            weekly[w][1] += to_bool(r.get("html_viewed"))
    out = ["\n## 3. 주별 HTML 사용 추이 (html 그룹, 머지 주 기준)",
           "| 주 | 해결 이슈 | 첫 커밋 전 열람 | 미열람 | 사용률 |", "|---|---|---|---|---|"]
    for w in sorted(weekly):
        n, v = weekly[w]
        out.append(f"| {w} | {n} | {v} | {n - v} | {v / n * 100:.0f}% |")
    if not weekly:
        out.append("| (데이터 없음) | | | | |")
    total = len(html)
    if total:
        v = sum(to_bool(r.get("html_viewed")) for r in html)
        out.append(f"\n전체 사용률: {v}/{total} ({v / total * 100:.0f}%). "
                   "사용률이 주마다 오르면 팀이 HTML을 쓸모 있다고 느낀다는 신호, 떨어지면 신호 반대.")
    return "\n".join(out)


def section_votes(votes) -> str:
    out = ["\n## 4. 사용자 투표 (1인 1이슈 1표)"]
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

    out = ["\n## 5. HTML 정확도 (manifest가 있는 모든 이슈, 그룹·열람 무관)",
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


def build_report(results, votes, assignments) -> str:
    return "\n".join([
        "# 코드베이스 맵 측정 리포트\n",
        section_overview(results, assignments),
        section_ab(results),
        section_usage(results),
        section_votes(votes),
        section_accuracy(results),
        "\n> 표본이 적은 칸(n<5)은 경향 확인용으로만 해석할 것.",
    ]) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--result-csv", "--csv", dest="result_csv")
    ap.add_argument("--vote-csv")
    ap.add_argument("--assignment-csv")
    args = ap.parse_args()
    results = load("result", args.result_csv)
    votes = load("vote", args.vote_csv)
    assignments = load("assignment", args.assignment_csv)
    sys.stdout.write(build_report(results, votes, assignments))


if __name__ == "__main__":
    main()
