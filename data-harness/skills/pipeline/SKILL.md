---
name: pipeline
description: >
  This skill should be used when the user says "파이프라인 만들어줘", "이 작업 자동화해줘",
  "build the pipeline", "스크립트로 만들어줘", or wants a repeatable Python script that turns
  files in data/raw into the result described in task-spec.md.
argument-hint: "[파이프라인 이름, 예: weekly_sales]"
---

# 파이프라인 만들기

목표: 사람이 손으로 하던 데이터 처리를 "언제 돌려도 같은 결과가 나오는" 파이썬 스크립트로 만든다.
에이전트가 대화 중에 즉석으로 데이터를 고치는 것이 아니라, 재사용 가능한 코드를 남기는 것이 핵심이다.

## 시작 전 확인 (하나라도 없으면 멈추고 안내)

- `task-spec.md`가 채워져 있는가 → 없으면 `/data-harness:setup`
- `reports/profile_*.md`가 있는가 → 없으면 `/data-harness:profile`
- task-spec.md의 결정 기록에 결측치·중복 처리 기준이 있는가 → 없으면 먼저 묻는다

## 순서

1. task-spec.md의 "지금 사람이 하는 방식"을 단계 목록으로 다시 적어 사용자에게 보여주고 맞는지 확인받는다. (계획을 사람이 먼저 검토)
2. `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/templates/pipeline_template.py`를 읽고, 그 구조를 따라 `pipelines/<이름>.py`를 작성한다.
   - 단계마다 함수 하나 (`load`, `clean`, `transform`, `save`)
   - 각 단계가 끝날 때 행 수 변화를 `log()`로 출력
   - 입력·출력 경로는 맨 위 설정 블록에만 둔다
   - 원본(`data/raw/`)에는 절대 쓰지 않는다
3. 스크립트를 실행한다.
   ```bash
   sh "${CLAUDE_PLUGIN_ROOT}/scripts/py.sh" pipelines/<이름>.py
   ```
4. 오류가 나면 원인을 쉬운 말로 설명하고 고친 뒤 다시 실행한다. 같은 오류로 3번 실패하면 멈추고 사용자에게 상황을 설명한다.
5. 실행 로그(단계별 행 수 변화)를 사용자에게 보여준다. 예상보다 행이 많이 줄었으면 이유를 짚는다.
6. 다음 단계 안내: `/data-harness:verify`. 검증 전에는 "완료"라고 하지 않는다.

## 지킬 것

- 처리 규칙이 애매하면 코드에 임의로 넣지 말고 묻는다.
- 하드코딩한 값(예: 특정 날짜, 특정 부서명)은 설정 블록으로 빼고 주석을 단다.
- 사용 라이브러리는 pandas, openpyxl 정도로 제한한다. 새 라이브러리가 필요하면 먼저 묻는다.
