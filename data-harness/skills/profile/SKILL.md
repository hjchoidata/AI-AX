---
name: profile
description: >
  This skill should be used when the user says "데이터 프로파일링", "이 파일 어떻게 생겼는지 봐줘",
  "profile this data", "데이터 상태 점검", or before writing any pipeline for a CSV/Excel file
  in data/raw. It produces a markdown profile report (rows, columns, types, missing values,
  duplicates, sample values).
argument-hint: "[파일 경로, 예: data/raw/sales.xlsx]"
---

# 데이터 프로파일링

목표: 파이프라인을 짜기 전에 데이터가 실제로 어떻게 생겼는지 "사실"을 확보한다.
에이전트가 데이터를 짐작으로 처리하지 않게 하는 하네스의 첫 단계다.

## 순서

1. 대상 파일을 정한다. 인자(`$ARGUMENTS`)가 있으면 그 파일, 없으면 `data/raw/`의 파일 목록을 보여주고 고르게 한다.
2. 프로파일 스크립트를 실행한다.
   ```bash
   sh "${CLAUDE_PLUGIN_ROOT}/scripts/py.sh" "${CLAUDE_PLUGIN_ROOT}/scripts/profile_data.py" <파일경로> --out reports/
   ```
   - pandas가 없다는 오류가 나면 `pip install pandas openpyxl`을 안내하고 사용자 동의 후 설치한다.
   - 엑셀 파일에 시트가 여러 개면 스크립트가 시트별로 리포트를 만든다.
3. 생성된 `reports/profile_<파일명>.md`를 읽고, 사용자에게 핵심만 쉬운 말로 요약한다.
   - 행/열 수
   - 결측치가 많은 컬럼 (10% 이상)
   - 중복 행 수
   - 숫자여야 할 것 같은데 문자로 읽힌 컬럼 (예: "1,200원")
   - 날짜 형식이 섞인 컬럼
4. 이 결과를 바탕으로 "파이프라인에서 정해야 할 것" 목록을 만든다 (예: 결측치 처리 방법, 중복 처리 기준). 각 항목은 사용자에게 묻고, 답은 `task-spec.md`의 결정 기록에 추가한다.
5. 다음 단계 안내: `/data-harness:pipeline`.

## 지킬 것

- 원본 파일은 읽기만 한다.
- 리포트에 나온 숫자만 말한다. 추측한 내용은 "추측"이라고 표시한다.
- 개인정보로 보이는 컬럼(이름, 전화번호, 이메일, 주민번호 형식)이 있으면 리포트 상단 경고를 사용자에게 먼저 전한다.
