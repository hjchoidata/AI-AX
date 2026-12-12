"""파이프라인 결과와 사람이 만든 정답 파일을 비교한다.

사용법: python compare_outputs.py <결과> <정답> [--key 컬럼] [--out reports/]
"""
import argparse
import sys
from pathlib import Path

try:
    import pandas as pd
except ImportError:
    sys.exit("pandas가 필요합니다: pip install pandas openpyxl")


def read(path: Path) -> pd.DataFrame:
    if path.suffix.lower() in (".xlsx", ".xlsm", ".xls"):
        return pd.read_excel(path)
    for enc in ("utf-8-sig", "cp949"):
        try:
            return pd.read_csv(path, encoding=enc)
        except UnicodeDecodeError:
            continue
    sys.exit(f"읽을 수 없습니다: {path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("result")
    ap.add_argument("reference")
    ap.add_argument("--key", default=None)
    ap.add_argument("--out", default="reports")
    a = ap.parse_args()

    res, ref = read(Path(a.result)), read(Path(a.reference))
    lines = [f"# 비교 리포트: {Path(a.result).name} vs {Path(a.reference).name}", ""]
    problems = 0

    # 1) 모양
    lines += [f"- 결과 행/열: {res.shape}", f"- 정답 행/열: {ref.shape}"]
    if res.shape[0] != ref.shape[0]:
        problems += 1
        lines.append(f"- **행 수 불일치: {res.shape[0] - ref.shape[0]:+d}**")

    # 2) 컬럼
    only_res = [c for c in res.columns if c not in ref.columns]
    only_ref = [c for c in ref.columns if c not in res.columns]
    if only_res or only_ref:
        problems += 1
        lines.append(f"- **컬럼 차이** 결과에만: {only_res} / 정답에만: {only_ref}")
    common = [c for c in ref.columns if c in res.columns]

    # 3) 값
    if a.key and a.key in common:
        res_i, ref_i = res.set_index(a.key), ref.set_index(a.key)
        missing = ref_i.index.difference(res_i.index)
        extra = res_i.index.difference(ref_i.index)
        if len(missing) or len(extra):
            problems += 1
            lines.append(f"- **키 차이** 결과에 없음 {len(missing)}개, 결과에만 있음 {len(extra)}개 "
                         f"(예: {list(missing[:5])} / {list(extra[:5])})")
        both = ref_i.index.intersection(res_i.index)
        res_c, ref_c = res_i.loc[both, [c for c in common if c != a.key]], ref_i.loc[both, [c for c in common if c != a.key]]
    else:
        n = min(len(res), len(ref))
        res_c, ref_c = res[common].iloc[:n].reset_index(drop=True), ref[common].iloc[:n].reset_index(drop=True)
        if not a.key:
            lines.append("- (키 컬럼 없이 행 순서대로 비교함)")

    lines += ["", "| 컬럼 | 다른 칸 수 | 예시(결과 / 정답) |", "| --- | --- | --- |"]
    for col in res_c.columns:
        r, f = res_c[col], ref_c[col]
        if pd.api.types.is_numeric_dtype(r) and pd.api.types.is_numeric_dtype(f):
            diff = ~((r - f).abs() <= 1e-6) & ~(r.isna() & f.isna())
        else:
            diff = (r.astype(str) != f.astype(str))
        k = int(diff.sum())
        if k:
            problems += 1
            idx = diff[diff].index[0]
            lines.append(f"| {col} | {k} | {r.loc[idx]} / {f.loc[idx]} |")
        else:
            lines.append(f"| {col} | 0 | - |")

    verdict = "통과" if problems == 0 else f"불일치 {problems}건"
    lines.insert(2, f"**판정: {verdict}**\n")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    target = out / f"compare_{Path(a.result).stem}.md"
    target.write_text("\n".join(lines), encoding="utf-8")
    print(f"판정: {verdict} / 리포트: {target}")


if __name__ == "__main__":
    main()
