"""데이터 파일(CSV/Excel)의 기본 상태를 마크다운 리포트로 만든다.

사용법: python profile_data.py <파일경로> [--out reports/]
"""
import argparse
import re
import sys
from pathlib import Path

try:
    import pandas as pd
except ImportError:
    sys.exit("pandas가 필요합니다: pip install pandas openpyxl")

PII_PATTERNS = {
    "전화번호": re.compile(r"01[016789]-?\d{3,4}-?\d{4}"),
    "이메일": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "주민번호 형식": re.compile(r"\d{6}-?[1-4]\d{6}"),
}
DATE_FORMATS = {
    "YYYY-MM-DD": re.compile(r"^\d{4}-\d{1,2}-\d{1,2}$"),
    "YYYY.MM.DD": re.compile(r"^\d{4}\.\d{1,2}\.\d{1,2}$"),
    "YYYY/MM/DD": re.compile(r"^\d{4}/\d{1,2}/\d{1,2}$"),
    "YYYYMMDD": re.compile(r"^(19|20)\d{6}$"),
}
NUMBER_LIKE = re.compile(r"^\s*-?[\d,]+(\.\d+)?\s*(원|%|개|건)?\s*$")


def read_any(path: Path) -> dict:
    """파일을 읽어 {시트이름: DataFrame}으로 돌려준다."""
    suffix = path.suffix.lower()
    if suffix in (".xlsx", ".xlsm", ".xls"):
        return pd.read_excel(path, sheet_name=None)
    if suffix in (".csv", ".txt"):
        for enc in ("utf-8-sig", "cp949", "euc-kr"):
            try:
                return {"csv": pd.read_csv(path, encoding=enc)}
            except UnicodeDecodeError:
                continue
        sys.exit(f"인코딩을 알 수 없습니다: {path}")
    sys.exit(f"지원하지 않는 형식입니다: {suffix} (csv, xlsx만 지원)")


def column_rows(df: pd.DataFrame) -> list:
    rows = []
    n = len(df)
    for col in df.columns:
        s = df[col]
        missing = int(s.isna().sum())
        sample = ", ".join(str(v) for v in s.dropna().astype(str).unique()[:3])
        note = []
        if s.dtype == object or pd.api.types.is_string_dtype(s):
            non_null = s.dropna().astype(str)
            fmts = {name for name, pat in DATE_FORMATS.items() if non_null.str.match(pat).any()}
            if len(fmts) > 1:
                note.append("날짜 형식 섞임(" + ", ".join(sorted(fmts)) + ")")
            if len(non_null) and non_null.str.match(NUMBER_LIKE).mean() > 0.9:
                note.append("숫자인데 문자로 읽힘")
            for label, pat in PII_PATTERNS.items():
                if len(non_null) and non_null.head(200).str.contains(pat).any():
                    note.append(f"개인정보 의심({label})")
        rows.append(
            f"| {col} | {s.dtype} | {missing} ({missing / n:.0%}) | {s.nunique(dropna=True)} | "
            f"{sample.replace('|', '/')[:60]} | {', '.join(note)} |"
            if n else f"| {col} | {s.dtype} | - | - | - | 빈 데이터 |"
        )
    return rows


def profile(df: pd.DataFrame, name: str, source: Path) -> str:
    cols = column_rows(df)
    dup = int(df.duplicated().sum())
    pii = [r for r in cols if "개인정보 의심" in r]
    lines = [f"# 프로파일: {source.name} / {name}", ""]
    if pii:
        lines += ["> **경고: 개인정보로 보이는 컬럼이 있습니다. 외부 AI 사용 전 확인하세요.**", ""]
    lines += [
        f"- 행 수: {len(df):,}",
        f"- 열 수: {df.shape[1]}",
        f"- 완전히 같은 중복 행: {dup:,}",
        "",
        "| 컬럼 | 타입 | 결측(비율) | 고유값 수 | 예시 값 | 메모 |",
        "| --- | --- | --- | --- | --- | --- |",
        *cols,
        "",
    ]
    num = df.select_dtypes("number")
    if not num.empty:
        desc = num.describe().T.round(2)
        lines += ["## 숫자 컬럼 요약", "", "| 컬럼 | " + " | ".join(desc.columns) + " |",
                  "| --- " * (len(desc.columns) + 1) + "|"]
        lines += [f"| {idx} | " + " | ".join(str(v) for v in row) + " |" for idx, row in desc.iterrows()]
        lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--out", default="reports")
    args = ap.parse_args()

    path = Path(args.path)
    if not path.exists():
        sys.exit(f"파일이 없습니다: {path}")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    sheets = read_any(path)
    parts = [profile(df, name, path) for name, df in sheets.items()]
    target = out / f"profile_{path.stem}.md"
    target.write_text("\n\n".join(parts), encoding="utf-8")
    print(f"리포트 저장: {target}")


if __name__ == "__main__":
    main()
