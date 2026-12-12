"""PreToolUse 훅: data/raw/ 안의 원본 파일을 고치거나 지우는 도구 호출을 막는다.

Claude Code가 도구 호출 정보를 JSON으로 stdin에 넣어준다.
종료 코드 2 + stderr 메시지 = 차단 (메시지는 Claude에게 전달되어 다른 방법을 찾게 함).
종료 코드 0 = 통과.
"""
import json
import re
import sys

RAW = re.compile(r"(^|[\\/\s\"'])data[\\/]raw([\\/]|\s|$|[\"'])")
# Bash 명령 중 파일을 바꾸거나 지우는 동작
DANGEROUS = re.compile(
    r"\brm\b|\bmv\b|\bdel\b|\berase\b|\btruncate\b|\bsed\s+-i|\bperl\s+-i|"
    r"(?<![<>])>{1,2}\s*\S*data[\\/]raw|\bcp\b.*data[\\/]raw\S*\s*$|to_csv\(.*data[\\/]raw|to_excel\(.*data[\\/]raw|"
    r"Remove-Item|Set-Content|Out-File"
)


def block(msg: str) -> None:
    print(msg, file=sys.stderr)
    sys.exit(2)


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)  # 입력을 못 읽으면 방해하지 않는다

    tool = data.get("tool_name", "")
    inp = data.get("tool_input", {}) or {}

    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        path = str(inp.get("file_path") or inp.get("notebook_path") or "")
        if RAW.search(" " + path.replace("\\", "/")):
            block(
                f"[data-harness] 원본 보호: {path} 는 data/raw/ 안의 원본이라 수정할 수 없습니다. "
                "결과는 data/processed/ 에 새 파일로 저장하세요."
            )

    if tool == "Bash":
        cmd = str(inp.get("command", ""))
        if RAW.search(" " + cmd) and DANGEROUS.search(cmd):
            block(
                "[data-harness] 원본 보호: data/raw/ 의 파일을 바꾸거나 지우는 명령으로 보여 막았습니다. "
                "원본은 읽기만 하고, 결과는 data/processed/ 에 쓰세요. "
                "정말 필요하면 사용자가 직접 실행하도록 안내하세요."
            )

    sys.exit(0)


if __name__ == "__main__":
    main()
