"""<업무 이름> 자동화 파이프라인

실행: python pipelines/<이름>.py
입력: data/raw/...
출력: data/processed/<이름>_<날짜>.csv
"""
from datetime import date
from pathlib import Path

import pandas as pd

# ===== 설정 블록: 경로와 바뀔 수 있는 값은 여기에만 둔다 =====
RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/processed")
INPUT_FILES = ["input.csv"]          # data/raw 안의 파일 이름
OUTPUT_NAME = "result"
# ========================================================


def log(step: str, before: int, after: int) -> None:
    """단계마다 행 수 변화를 남긴다. 검증과 디버깅의 기본 재료."""
    diff = after - before
    print(f"[{step}] {before:,}행 -> {after:,}행 ({diff:+,})")


def load() -> pd.DataFrame:
    frames = [pd.read_csv(RAW_DIR / f) for f in INPUT_FILES]
    df = pd.concat(frames, ignore_index=True)
    print(f"[load] {len(df):,}행 읽음")
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates()        # 결정 기록에 따라 수정
    log("clean: 중복 제거", before, len(df))
    return df


def transform(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    # 예: df = df.groupby("부서", as_index=False)["금액"].sum()
    log("transform", before, len(df))
    return df


def save(df: pd.DataFrame) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"{OUTPUT_NAME}_{date.today():%Y-%m-%d}.csv"
    df.to_csv(path, index=False, encoding="utf-8-sig")   # 엑셀에서 한글 안 깨지게
    print(f"[save] {path} ({len(df):,}행)")
    return path


if __name__ == "__main__":
    save(transform(clean(load())))
