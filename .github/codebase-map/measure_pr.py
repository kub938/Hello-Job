"""PR이 머지되면 해결된 이슈 1건의 측정 결과 1행을 만든다.

- 해결 기록: 이슈와 머지 시각 (월별 해결 수 집계에 사용)
- 열람 여부: PR 작성자가 머지 '이전'에 HTML을 열었는가
- 정확도: HTML manifest 파일 목록 vs PR 변경 파일
"""
from __future__ import annotations

import json
import os

from metrics import accuracy, first_view_before, issue_key_from_pr, parse_time


def build_result(pr: dict, files: list, views: list, manifest_rows: list,
                 cfg: dict, votes: list | None = None) -> dict:
    author = pr["user"]["login"]
    issue = issue_key_from_pr(pr, cfg)
    merged_at = parse_time(pr["merged_at"]) if pr.get("merged_at") else None
    notes = []

    # --- 열람 여부 (머지 전에 PR 작성자가 열었는가)
    viewed_at = first_view_before(views, author, merged_at)
    if viewed_at is None and first_view_before(views, author, None) is not None:
        notes.append("머지 이후에만 열람 - 해결에 쓰이지 않은 것으로 간주")

    # --- 정확도 (manifest가 여러 번 올라왔으면 가장 최근 것)
    acc = None
    if manifest_rows:
        latest = max(manifest_rows, key=lambda r: parse_time(str(r["received_at"])))
        predicted = latest["files"]
        if isinstance(predicted, str):
            predicted = json.loads(predicted)
        changed = [f["filename"] for f in files]
        acc = accuracy(predicted, changed, cfg["module_depth"], cfg["ignore_patterns"])
    else:
        notes.append("HTML manifest 없음(도입 전 이슈?) - 정확도 계산 불가")

    # --- PR 작성자 본인의 투표 (다른 사람 투표는 vote 시트에서 따로 집계)
    author_vote = next((v["vote"] for v in (votes or [])
                        if str(v.get("viewer", "")).lower() == author.lower()), "")

    file_acc = (acc or {}).get("file", {})
    mod_acc = (acc or {}).get("module", {})
    return {
        "type": "result",
        "issue": issue,
        "pr_number": pr["number"],
        "pr_url": pr["html_url"],
        "author": author,
        "merged_at": pr.get("merged_at") or "",
        "html_viewed": viewed_at is not None,
        "first_viewed_at": viewed_at.isoformat() if viewed_at else "",
        "author_vote": author_vote,
        "has_manifest": acc is not None,
        "file_precision": file_acc.get("precision"),
        "file_recall": file_acc.get("recall"),
        "file_f1": file_acc.get("f1"),
        "module_precision": mod_acc.get("precision"),
        "module_recall": mod_acc.get("recall"),
        "module_f1": mod_acc.get("f1"),
        "top3_hit": (acc or {}).get("top3_hit"),
        "missed_files": json.dumps(file_acc.get("missed", []), ensure_ascii=False),
        "extra_files": json.dumps(file_acc.get("extra", []), ensure_ascii=False),
        "notes": " / ".join(notes),
    }


def to_summary_md(r: dict) -> str:
    def pct(x):
        return "-" if x is None else f"{x * 100:.0f}%"
    missed = json.loads(r["missed_files"])
    extra = json.loads(r["extra_files"])
    return "\n".join([
        f"## 코드베이스 맵 측정 · {r['issue']} 해결 (PR #{r['pr_number']})",
        "",
        "| 항목 | 값 |", "|---|---|",
        f"| 작성자 | {r['author']} |",
        f"| HTML 열람(머지 전) | {'예' if r['html_viewed'] else '아니오'} |",
        f"| 작성자 투표 | {r['author_vote'] or '-'} |",
        f"| 파일 정확도 P / R | {pct(r['file_precision'])} / {pct(r['file_recall'])} |",
        f"| 모듈 정확도 P / R | {pct(r['module_precision'])} / {pct(r['module_recall'])} |",
        f"| 상위 3개 적중 | {r['top3_hit']} |",
        "",
        f"**HTML이 놓친 파일:** {', '.join(missed) or '없음'}",
        f"**HTML에만 있던 파일:** {', '.join(extra) or '없음'}",
        "",
        f"_비고: {r['notes'] or '-'}_",
    ])


def main():
    from sink import gh_paginate, load_config, sink_get, sink_post

    event = json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))
    pr = event["pull_request"]
    if not pr.get("merged"):
        print("머지되지 않은 PR - 건너뜀")
        return

    cfg = load_config()
    issue = issue_key_from_pr(pr, cfg)
    if not issue:
        print(f"연결된 이슈 없음(PR 본문 Closes #번호 확인) - 건너뜀: {pr['head']['ref']}")
        return

    repo = os.environ["GITHUB_REPOSITORY"]
    files = gh_paginate(f"/repos/{repo}/pulls/{pr['number']}/files")
    views = sink_get(cfg, "view", issue=issue)
    manifests = sink_get(cfg, "manifest", issue=issue)
    votes = sink_get(cfg, "vote", issue=issue)

    result = build_result(pr, files, views, manifests, cfg, votes)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(sink_post(cfg, result))

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(to_summary_md(result) + "\n")


if __name__ == "__main__":
    main()
