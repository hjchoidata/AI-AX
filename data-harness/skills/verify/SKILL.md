---
name: verify
description: >
  This skill should be used when the user says "검증해줘", "결과 맞는지 확인", "verify the output",
  "정답이랑 비교해줘", or after a pipeline has produced a file in data/processed. It checks the
  result against a human-made reference file and basic sanity rules, using an independent
  validator agent.
argument-hint: "[결과 파일 경로] [정답 파일 경로(선택)]"
---

# 결과 검증

목표: 만든 사람(에이전트)이 스스로 채점하지 않도록, 별도의 검증 담당이 결과를 확인한다.
자동화의 신뢰는 "사람이 손으로 만든 정답과 똑같이 나오는가"에서 생긴다.

## 순서

1. 검증 대상을 정한다. 인자가 없으면 `data/processed/`의 가장 최근 파일을 쓴다.
2. 정답 파일을 찾는다. `data/reference/`에 사람이 만든 결과가 있으면 그것을 쓴다. 없으면 사용자에게 "한 번은 사람이 직접 만든 결과를 `data/reference/`에 넣어 달라"고 요청한다. 정답이 끝내 없으면 규칙 검사(4번)만 하고, 리포트에 "정답 비교 없음"을 분명히 적는다.
3. 정답이 있으면 비교 스크립트를 실행한다.
   ```bash
   sh "${CLAUDE_PLUGIN_ROOT}/scripts/py.sh" "${CLAUDE_PLUGIN_ROOT}/scripts/compare_outputs.py" <결과파일> <정답파일> --out reports/
   ```
   키 컬럼이 있으면 `--key 컬럼명`을 붙인다 (행 순서가 달라도 비교 가능).
4. `data-validator` 에이전트에게 검증을 맡긴다. 전달할 것: 결과 파일 경로, 정답 파일 경로(있으면), `task-spec.md`, 비교 리포트 경로. 파이프라인 코드를 만든 과정이나 이 대화의 추론은 넘기지 않는다 (선입견 없이 보게 하기 위해).
5. 에이전트가 준 판정(통과 / 불일치 / 확인 필요)을 사용자에게 그대로 전하고, 불일치 항목은 원인 후보와 함께 보여준다.
6. 통과하면 성과 측정을 제안한다: task-spec.md의 "사람이 하면 걸리는 시간"과 파이프라인 실행 시간을 나란히 적어 `reports/result_summary.md`에 남긴다.
