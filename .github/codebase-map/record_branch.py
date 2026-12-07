"""브랜치가 원격에 처음 생성될 때(create 이벤트) 생성 시각을 기록한다.

git은 브랜치 생성 시각을 저장하지 않기 때문에, 생성되는 순간 직접 남겨야 한다.
이슈 사이드바의 Create a branch 나 로컬에서 만든 브랜치를 push하는 순간 = 착수 시각.
"""
import json
import os
from datetime import datetime, timezone

from metrics import extract_issue_key
from sink import load_config, sink_post


def main():
    event = json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))
    if event.get("ref_type") != "branch":
        print("브랜치 생성이 아님 - 건너뜀")
        return

    cfg = load_config()
    branch = event["ref"]
    issue = extract_issue_key(branch, cfg)
    if not issue:
        print(f"이슈 키 없는 브랜치 - 건너뜀: {branch}")
        return

    row = {
        "type": "branch",
        "issue": issue,
        "branch": branch,
        "created_by": event.get("sender", {}).get("login", ""),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    print(sink_post(cfg, row))


if __name__ == "__main__":
    main()
