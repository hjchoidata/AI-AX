---
name: setup
description: >
  This skill should be used when the user says "하네스 세팅", "자동화 프로젝트 시작",
  "data harness setup", "새 데이터 자동화 폴더 만들어줘", or starts a new
  data-processing automation task and no CLAUDE.md / data/raw folder exists yet.
  It scaffolds the project folder, the rules file (CLAUDE.md) and the task spec.
argument-hint: "[업무 이름, 예: 주간매출집계]"
---

# 하네스 세팅 (프로젝트 뼈대 만들기)

목표: 데이터 자동화 작업이 늘 같은 구조와 규칙 안에서 돌아가도록 프로젝트 뼈대를 만든다.
사용자는 AI 엔지니어링 입문자이므로, 각 단계에서 "왜 이걸 만드는지" 한 줄씩 쉬운 말로 설명한다.

## 순서

1. 현재 작업 폴더를 확인한다. 이미 `CLAUDE.md`나 `data/raw/`가 있으면 덮어쓰지 말고, 무엇이 있는지 보여준 뒤 빠진 것만 만들지 묻는다.
2. 아래 폴더를 만든다.
   ```
   data/raw/        # 원본. 절대 수정하지 않음 (훅이 막아줌)
   data/processed/  # 파이프라인 결과물
   data/reference/  # 사람이 손으로 만든 "정답" 결과 (검증용)
   pipelines/       # 자동화 파이썬 스크립트
   reports/         # 프로파일링, 검증 리포트
   .harness/        # 실행 로그 (자동 기록)
   ```
3. `${CLAUDE_PLUGIN_ROOT}/skills/setup/templates/CLAUDE.md`를 읽어 프로젝트 루트에 `CLAUDE.md`로 복사한다. `{{TASK_NAME}}`은 인자(`$ARGUMENTS`)로 받은 업무 이름으로 바꾼다. 인자가 없으면 업무 이름을 묻는다.
4. `${CLAUDE_PLUGIN_ROOT}/skills/setup/templates/task-spec.md`를 `task-spec.md`로 복사한다.
5. 사용자와 함께 `task-spec.md`를 채운다. 한 번에 하나씩 질문한다.
   - 지금 이 업무를 사람이 어떻게 하는지 (단계별로)
   - 입력 파일이 무엇이고 어디서 오는지
   - 결과물이 어떤 모양이어야 하는지 (컬럼, 정렬, 파일 형식)
   - 사람이 하면 몇 분 걸리는지 (성과 측정용 기준값)
   - 회사 데이터를 AI에 넣어도 되는지, 개인정보가 있는지
6. 개인정보나 외부 반출 불가 데이터가 있다고 하면, 실제 데이터 대신 익명화 샘플이나 가짜 데이터로 진행하자고 제안하고 진행을 멈춘다.
7. 마지막에 다음 단계를 안내한다: 원본 파일을 `data/raw/`에 넣고 `/data-harness:profile`을 실행.

## 지킬 것

- 사용자가 준 정보만 task-spec.md에 적는다. 모르는 칸은 "미정"으로 남긴다.
- 전문용어를 쓰면 괄호로 쉬운 설명을 붙인다.
