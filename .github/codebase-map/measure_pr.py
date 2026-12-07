"""PR이 머지되면 한 이슈의 측정 결과 1행을 만든다.

- 리드타임: 브랜치 생성 -> 첫 커밋 (author date 기준, 근무시간/전체시간)
- 열람 여부: PR 작성자가 첫 커밋 '이전'에 HTML을 열었는가
- 정확도: HTML manifest 파일 목록 vs PR 변경 파일
- 분류: 사람, 레벨(신입/주니어/시니어), 난이도
"""
from __future__ import annotations

import json
import os

from metrics import (accuracy, business_hours_between, difficulty_bucket,
                     first_view_before, issue_key_from_pr, parse_time,
                     wall_hours_between)


def build_result(pr: dict, commits: list, files: list, branch_rows: list,
                 views: list, manifest_rows: list, issue_labels: list, cfg: dict,
                 assignments: list | None = None, votes: list | None = None) -> dict:
    branch = pr["head"]["ref"]
    author = pr["user"]["login"]
    issue = issue_key_from_pr(pr, cfg)
    notes = []

    # --- 첫 커밋: PR에 포함된 커밋 중 author date가 가장 이른 것
    #     (rebase/amend를 하면 committer date는 바뀌지만 author date는 유지됨)
    #     PR commits API는 squash merge 이후에도 원래 커밋 목록을 돌려준다.
    commit_times = [parse_time(c["commit"]["author"]["date"]) for c in commits]
    first_commit = min(commit_times) if commit_times else None

    # --- 브랜치 생성 시각 (같은 브랜치가 여러 번 생성됐으면 가장 이른 것)
    created = [parse_time(r["created_at"]) for r in branch_rows if r.get("branch") == branch]
    branch_created = min(created) if created else None
    if branch_created is None:
        notes.append("브랜치 생성 기록 없음(워크플로 도입 전 생성?)")

    lead_wall = lead_biz = None
    if branch_created and first_commit:
        if first_commit < branch_created:
            notes.append("첫 커밋이 브랜치 생성보다 이름(로컬에서 먼저 커밋 후 push) - 리드타임 제외")
        else:
            lead_wall = wall_hours_between(branch_created, first_commit)
            lead_biz = business_hours_between(branch_created, first_commit, cfg["business_hours"])

    # --- 열람 여부
    viewed_at = first_view_before(views, author, first_commit)
    viewed_after_only = viewed_at is None and first_view_before(views, author, None) is not None
    if viewed_after_only:
        notes.append("첫 커밋 이후에만 열람 - 파악에 쓰이지 않은 것으로 간주")

    # --- 정확도 (manifest가 여러 번 올라왔으면 가장 최근 것)
    acc = None
    if manifest_rows:
        latest = max(manifest_rows, key=lambda r: parse_time(r["received_at"]))
        predicted = latest["files"]
        if isinstance(predicted, str):
            predicted = json.loads(predicted)
        changed = [f["filename"] for f in files]
        acc = accuracy(predicted, changed, cfg["module_depth"], cfg["ignore_patterns"])
    else:
        notes.append("HTML manifest 없음 - 정확도 계산 불가")

    # --- A/B 그룹 (배정 기록이 없으면 A/B 테스트 시작 전 이슈)
    ab_group = (assignments or [{}])[0].get("group") or "미배정"
    if ab_group == "control" and viewed_at is not None:
        notes.append("control 그룹인데 열람 기록 있음(HTML 유출?) - 확인 필요")

    # --- PR 작성자 본인의 투표 (다른 사람 투표는 vote 시트에서 따로 집계)
    author_vote = next((v["vote"] for v in (votes or [])
                        if str(v.get("viewer", "")).lower() == author.lower()), "")

    labels = list(issue_labels or []) + [l["name"] for l in pr.get("labels", [])]
    file_acc = (acc or {}).get("file", {})
    mod_acc = (acc or {}).get("module", {})

    return {
        "type": "result",
        "issue": issue,
        "ab_group": ab_group,
        "pr_number": pr["number"],
        "pr_url": pr["html_url"],
        "author": author,
        "level": cfg["members"].get(author, "미분류"),
        "difficulty": difficulty_bucket(labels, cfg["difficulty"]) or "미분류",
        "merged_at": pr.get("merged_at") or "",
        "html_viewed": viewed_at is not None,
        "author_vote": author_vote,
        "first_viewed_at": viewed_at.isoformat() if viewed_at else "",
        "branch_created_at": branch_created.isoformat() if branch_created else "",
        "first_commit_at": first_commit.isoformat() if first_commit else "",
        "lead_hours_business": lead_biz,
        "lead_hours_wall": lead_wall,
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
        f"## 코드베이스 맵 측정 · {r['issue']} (PR #{r['pr_number']})",
        "",
        "| 항목 | 값 |", "|---|---|",
        f"| A/B 그룹 | {r['ab_group']} |",
        f"| 작성자 / 레벨 / 난이도 | {r['author']} / {r['level']} / {r['difficulty']} |",
        f"| HTML 열람(첫 커밋 전) | {'예' if r['html_viewed'] else '아니오'} |",
        f"| 작성자 투표 | {r['author_vote'] or '-'} |",
        f"| 브랜치 생성 → 첫 커밋 | 근무 {r['lead_hours_business']}h (전체 {r['lead_hours_wall']}h) |",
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
    from metrics import issue_number
    from sink import gh_get, gh_paginate, load_config, sink_get, sink_post

    event = json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))
    pr = event["pull_request"]
    if not pr.get("merged"):
        print("머지되지 않은 PR - 건너뜀")
        return

    cfg = load_config()
    issue = issue_key_from_pr(pr, cfg)
    if not issue:
        print(f"연결된 이슈 없음(본문 Closes #번호 / 브랜치 이름 확인) - 건너뜀: {pr['head']['ref']}")
        return

    repo = os.environ["GITHUB_REPOSITORY"]
    n = pr["number"]
    commits = gh_paginate(f"/repos/{repo}/pulls/{n}/commits")
    files = gh_paginate(f"/repos/{repo}/pulls/{n}/files")
    branch_rows = sink_get(cfg, "branch", issue=issue)
    views = sink_get(cfg, "view", issue=issue)
    manifests = sink_get(cfg, "manifest", issue=issue)
    assignments = sink_get(cfg, "assignment", issue=issue)
    votes = sink_get(cfg, "vote", issue=issue)
    try:
        gh_issue = gh_get(f"/repos/{repo}/issues/{issue_number(issue, cfg)}")
        issue_labels = [l["name"] for l in gh_issue.get("labels", [])]
    except Exception as exc:
        print(f"[warn] 이슈 라벨 조회 실패: {exc}")
        issue_labels = []

    result = build_result(pr, commits, files, branch_rows, views, manifests, issue_labels, cfg,
                          assignments, votes)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(sink_post(cfg, result))

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(to_summary_md(result) + "\n")


if __name__ == "__main__":
    main()
