"""외부 호출 모음: 데이터 저장소(Google Apps Script), GitHub API.
표준 라이브러리만 사용 (pip 설치 불필요)."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

CONFIG_PATH = Path(__file__).with_name("config.json")


def load_config() -> dict:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    # 시크릿에 넣었다면 그쪽이 우선
    cfg["sink_url"] = os.environ.get("CODEBASE_MAP_SINK_URL") or cfg["sink_url"]
    return cfg


def _request(url: str, method: str = "GET", body: dict | None = None,
             headers: dict | None = None) -> dict | list:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    if data is not None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as res:
        raw = res.read().decode()
    return json.loads(raw) if raw else {}


# -------------------------------------------------- 저장소 (Apps Script) ----

def sink_post(cfg: dict, payload: dict) -> dict:
    payload = {**payload, "token": os.environ["CODEBASE_MAP_TOKEN"]}
    # Apps Script는 POST 후 302 리다이렉트로 응답 -> urllib가 GET으로 따라가며 결과를 받음
    return _request(cfg["sink_url"], "POST", payload)


def sink_get(cfg: dict, sheet: str, **filters) -> list[dict]:
    params = {"sheet": sheet, "token": os.environ["CODEBASE_MAP_TOKEN"], **filters}
    url = cfg["sink_url"] + "?" + urllib.parse.urlencode(params)
    res = _request(url)
    if not res.get("ok"):
        raise RuntimeError(f"sink 조회 실패: {res}")
    return res["rows"]


# ------------------------------------------------------------ GitHub ----

def gh_paginate(path: str) -> list:
    repo_api = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    headers = {
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github+json",
    }
    out, page = [], 1
    while True:
        sep = "&" if "?" in path else "?"
        items = _request(f"{repo_api}{path}{sep}per_page=100&page={page}", headers=headers)
        out.extend(items)
        if len(items) < 100:
            return out
        page += 1


def gh_get(path: str) -> dict:
    repo_api = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    return _request(f"{repo_api}{path}", headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github+json",
    })
