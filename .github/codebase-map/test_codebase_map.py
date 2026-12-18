"""측정 로직 테스트 (네트워크 없음). 실행: python .github/codebase-map/test_codebase_map.py"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from measure_pr import build_result  # noqa: E402
from metrics import month_kst  # noqa: E402
from report import build_report, resolved_by_month  # noqa: E402

CFG = json.load(open(os.path.join(os.path.dirname(__file__), "config.json"), encoding="utf-8"))
P = CFG["issue_key_prefix"]  # 저장소마다 다른 이슈 키 접두사 (예: GH-, HJ-)


def pr(n, issue, merged_at, author="alice"):
    return {"number": n, "html_url": f"https://example/pr/{n}", "head": {"ref": f"{issue}-x"},
            "user": {"login": author}, "body": f"Closes #{issue}", "merged_at": merged_at, "labels": []}


def test_view_before_merge_and_accuracy():
    views = [{"viewer": "Alice", "received_at": "2026-12-14T02:00:00Z"}]
    manifest = [{"received_at": "2026-12-14T01:00:00Z",
                 "files": json.dumps(["frontend/src/a.ts", "frontend/src/b.ts"])}]
    files = [{"filename": "frontend/src/a.ts"}, {"filename": "frontend/package-lock.json"}]
    r = build_result(pr(1, 12, "2026-12-15T03:00:00Z"), files, views, manifest, CFG)
    assert r["issue"] == f"{P}12" and r["html_viewed"] is True
    assert r["file_recall"] == 1.0 and r["file_precision"] == 0.5   # lock 파일은 제외

    late = [{"viewer": "alice", "received_at": "2026-12-16T00:00:00Z"}]
    r = build_result(pr(1, 12, "2026-12-15T03:00:00Z"), files, late, [], CFG)
    assert r["html_viewed"] is False and "머지 이후에만 열람" in r["notes"]
    assert r["has_manifest"] is False


def test_month_is_kst_and_issue_counted_once():
    assert month_kst("2026-12-31T16:00:00Z") == "2027-01"     # 한국 시간 1/1 01시
    rows = [{"issue": f"{P}1", "merged_at": "2027-01-05T00:00:00Z"},
            {"issue": f"{P}1", "merged_at": "2027-02-01T00:00:00Z"},   # 같은 이슈 두 번째 PR
            {"issue": f"{P}2", "merged_at": "2027-02-02T00:00:00Z"}]
    assert resolved_by_month(rows) == {"2027-01": 1, "2027-02": 1}


def test_report_with_fake_baseline():
    cfg = {**CFG, "introduced_on": "2027-01-01",
           "baseline_monthly_resolved": {"2026-11": 6, "2026-12": 8}, "baseline_is_sample": True}
    rows = []
    for i in range(22):
        month = "2027-01" if i < 10 else "2027-02"
        rows.append({"issue": f"{P}{i}", "merged_at": f"{month}-{(i % 20) + 5:02d}T03:00:00Z",
                     "html_viewed": i % 3 != 0, "has_manifest": True, "file_recall": 0.8,
                     "file_precision": 0.4, "module_recall": 0.9, "module_precision": 0.6,
                     "top3_hit": True, "missed_files": "[]"})
    rows.append({"issue": f"{P}99", "merged_at": "2026-12-20T03:00:00Z"})  # 도입 전 실측은 제외
    votes = [{"issue": f"{P}1", "viewer": "alice", "vote": "helpful", "received_at": "2027-01-06T00:00:00Z"}]
    md = build_report(rows, votes, cfg)
    assert "가짜 샘플 데이터" in md
    assert "| 2027-01 | 도입 후 | 10 |" in md and "| 2027-02 | 도입 후 | 12 |" in md
    assert "도입 전 월평균 **7.0건** → 도입 후 월평균 **11.0건**" in md
    print(md)


def test_inject_twice_is_same():
    from inject_snippet import MARK_START, inject
    h = "<html><body><p>x</p></body></html>"
    m = {"issue": f"{P}3", "generated_at": "t", "files": ["src/App.tsx"]}
    once = inject(h, m, "https://sink")
    assert inject(once, m, "https://sink") == once      # 'explain' 라벨로 다시 돌려도 블록이 겹치지 않음
    assert once.count(MARK_START) == 1 and once.index(MARK_START) < once.index("</body>")


if __name__ == "__main__":
    test_inject_twice_is_same()
    test_view_before_merge_and_accuracy()
    test_month_is_kst_and_issue_counted_once()
    test_report_with_fake_baseline()
    print("ALL TESTS PASSED")
