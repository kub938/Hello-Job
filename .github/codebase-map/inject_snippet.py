"""Claude가 만든 HTML에 manifest + 피드백 버튼 + 열람 기록 스크립트를 넣고,
manifest를 저장소로 보낸다.

사용법
  python inject_snippet.py <이슈키> <claude가 만든 html> <claude가 만든 manifest.json> <최종 html 경로>

측정용 코드를 Claude에게 붙여넣게 하지 않고 여기서 기계적으로 넣는 이유:
생성할 때마다 빠지거나 바뀌면 데이터가 깨지기 때문.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from metrics import normalize_path
from sink import load_config, sink_post

HERE = Path(__file__).parent
MAX_FILES = 15


def build_manifest(issue: str, manifest_path: Path) -> dict:
    raw = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    files = raw.get("files", raw if isinstance(raw, list) else [])
    seen, clean = set(), []
    for f in files:
        p = normalize_path(str(f))
        # 실제로 존재하는 파일만 (환각 경로 제거) - 워크플로는 저장소 루트에서 실행됨
        if p and p not in seen and Path(p).is_file():
            seen.add(p)
            clean.append(p)
    return {
        "issue": issue,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "files": clean[:MAX_FILES],
    }


def inject(html: str, manifest: dict, sink_url: str) -> str:
    snippet = (HERE / "snippet.html").read_text(encoding="utf-8")
    # </script> 가 JSON 안에 들어가 스크립트를 끊지 않도록 '/' 이스케이프
    manifest_json = json.dumps(manifest, ensure_ascii=False).replace("</", "<\\/")
    snippet = snippet.replace("__MANIFEST_JSON__", manifest_json).replace("__SINK_URL__", sink_url)
    idx = html.lower().rfind("</body>")
    if idx == -1:
        return html + "\n" + snippet
    return html[:idx] + snippet + "\n" + html[idx:]


def main():
    issue, html_path, manifest_path, out_path = sys.argv[1:5]
    cfg = load_config()
    manifest = build_manifest(issue, Path(manifest_path))
    html_file = Path(html_path)
    if not html_file.exists():
        sys.exit(f"Claude가 HTML을 만들지 못함: {html_path}")
    html = inject(html_file.read_text(encoding="utf-8"), manifest, cfg["sink_url"])
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(html, encoding="utf-8")
    print(f"manifest 파일 {len(manifest['files'])}개: {manifest['files']}")
    # 정확도 계산용 - html/control 그룹 모두 전송
    print(sink_post(cfg, {"type": "manifest", **manifest}))


if __name__ == "__main__":
    main()
