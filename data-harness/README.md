# data-harness

데이터 처리 자동화를 위한 Claude Code 하네스 플러그인. 입문자가 "에이전트 = 모델 + 하네스" 구조를 직접 만져 보면서, 실제 업무 하나를 안전하게 자동화하도록 돕는다.

## 하네스 부품과 이 플러그인의 대응

| 하네스 부품 | 이 플러그인에서 | 파일 |
| --- | --- | --- |
| 지시서 | 프로젝트 규칙 CLAUDE.md, 업무 명세서 task-spec.md | `skills/setup/templates/` |
| 도구 | 프로파일링·비교 파이썬 스크립트 | `scripts/` |
| 작업 절차 | setup → profile → pipeline → verify 4단계 스킬 | `skills/*/SKILL.md` |
| 안전장치 | 원본(data/raw) 수정 차단 훅, 실행 기록 훅 | `hooks/` |
| 검증 | 만든 과정과 분리된 검증 에이전트 | `agents/data-validator.md` |

## 필요한 것
- Claude Code (유료 플랜 계정)
- Python 3 + `pip install pandas openpyxl`
- Windows라면 Git Bash가 설치된 환경 (Claude Code 기본 요구사항)

## 설치 (로컬 폴더로 바로 쓰기)
압축을 푼 폴더 경로를 넣어 Claude Code를 실행한다.
```bash
claude --plugin-dir ./data-harness
```
실행 후 `/` 를 입력해 `data-harness:` 로 시작하는 스킬이 보이면 성공.

## 사용 순서
1. `/data-harness:setup <업무이름>` — 폴더 구조, CLAUDE.md, task-spec.md 생성 후 질문으로 명세 채우기
2. 원본 파일을 `data/raw/`에 넣기
3. `/data-harness:profile` — 데이터 상태 리포트
4. `/data-harness:pipeline <이름>` — 재사용 가능한 파이썬 스크립트 생성·실행
5. 사람이 만든 정답을 `data/reference/`에 넣고 `/data-harness:verify` — 독립 검증

## 연습 데이터
`examples/practice-sales/` 에 함정이 들어간 가짜 매출 데이터와 정답 파일이 있다. 회사 데이터 전에 이것으로 한 바퀴 돌려 본다.

## 한계 (알고 쓰기)
- 원본 보호 훅은 흔한 명령(rm, mv, 덮어쓰기, sed -i 등)을 글자로 찾아 막는 방식이라 모든 우회를 막지는 못한다. 원본은 별도 백업을 둔다.
- 회사 데이터를 외부 AI에 넣어도 되는지는 반드시 회사 정책을 먼저 확인한다.
