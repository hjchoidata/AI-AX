"""PostToolUse 훅: pipelines/ 스크립트 실행 기록을 .harness/run-log.jsonl 에 남긴다.

프로젝트에 .harness/ 폴더가 있을 때만 기록한다 (/data-harness:setup 이 만든 폴더).
기록은 나중에 "자동화 후 몇 번 돌렸고, 언제 실패했는지"를 보여주는 성과 자료가 된다.
"""
import json
import sys
from datetime import datetime
from pathlib import Path


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)

    cmd = str((data.get("tool_input") or {}).get("command", ""))
    if "pipelines/" not in cmd.replace("\\", "/"):
        sys.exit(0)

    log_dir = Path(data.get("cwd") or ".") / ".harness"
    if not log_dir.is_dir():
        sys.exit(0)

    resp = data.get("tool_response") or {}
    if isinstance(resp, dict):
        failed = bool(resp.get("interrupted")) or "Traceback" in str(resp.get("stderr", ""))
    else:
        failed = "Traceback" in str(resp)

    entry = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "command": cmd,
        "ok": not failed,
    }
    with open(log_dir / "run-log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    sys.exit(0)


if __name__ == "__main__":
    main()
