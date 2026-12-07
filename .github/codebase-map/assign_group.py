"""이슈를 A/B 그룹에 배정한다. HTML 생성 파이프라인이 이슈마다 맨 처음 호출한다.

사용법
  CODEBASE_MAP_SINK_URL=... CODEBASE_MAP_TOKEN=... python assign_group.py KAN-4
출력 (stdout 마지막 줄)
  html     -> HTML을 생성해서 이슈에 첨부
  control  -> 이슈에 첨부하지 않음 (정확도 비교용으로 manifest만 몰래 생성·전송 가능)

배정은 저장소(Apps Script)가 블록 랜덤화로 하므로 html/control 수가 항상 반반으로 유지되고,
같은 이슈로 다시 호출해도 처음 배정된 그룹이 그대로 나온다.
"""
import sys

from sink import load_config, sink_post


def main():
    if len(sys.argv) != 2:
        sys.exit("사용법: python assign_group.py <이슈키>")
    res = sink_post(load_config(), {"type": "assign", "issue": sys.argv[1]})
    if not res.get("ok"):
        sys.exit(f"배정 실패: {res}")
    print(res["group"])


if __name__ == "__main__":
    main()
