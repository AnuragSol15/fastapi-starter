from typing import List, Optional, Dict
import pandas as pd
import io


def read_csv_bytes(file_bytes: bytes, encoding: str = "utf-8") -> pd.DataFrame:
    return pd.read_csv(io.BytesIO(file_bytes), encoding=encoding)


def standardize_headers(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]
    return df


def trim_strings(df: pd.DataFrame) -> pd.DataFrame:
    for c in df.select_dtypes(include=["object"]).columns:
        df[c] = df[c].astype(str).str.strip()
    return df


def lowercase_strings(df: pd.DataFrame, cols: Optional[List[str]] = None) -> pd.DataFrame:
    cols = cols or df.select_dtypes(include=["object"]).columns.tolist()
    for c in cols:
        df[c] = df[c].astype(str).str.lower()
    return df


def parse_dates(df: pd.DataFrame, date_cols: List[str]) -> pd.DataFrame:
    for c in date_cols:
        if c in df.columns:
            df[c] = pd.to_datetime(df[c], errors="coerce")
    return df


def to_numeric(df: pd.DataFrame, num_cols: List[str]) -> pd.DataFrame:
    for c in num_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def fill_missing(df: pd.DataFrame, strategies: Dict[str, object]) -> pd.DataFrame:
    for col, val in strategies.items():
        if col in df.columns:
            df[col] = df[col].fillna(val)
    return df


def dedupe(df: pd.DataFrame, subset: Optional[List[str]] = None) -> pd.DataFrame:
    return df.drop_duplicates(subset=subset)


def scale_column_minmax(df: pd.DataFrame, col: str) -> pd.DataFrame:
    if col in df.columns:
        s = df[col]
        df[col] = (s - s.min()) / (s.max() - s.min())
    return df


def normalize_pipeline(
    df: pd.DataFrame,
    date_cols: Optional[List[str]] = None,
    num_cols: Optional[List[str]] = None,
    missing_strategies: Optional[Dict[str, object]] = None,
    dedupe_on: Optional[List[str]] = None,
    lowercase_cols: Optional[List[str]] = None,
    scale_cols: Optional[List[str]] = None,
) -> pd.DataFrame:
    df = standardize_headers(df)
    df = trim_strings(df)
    df = lowercase_strings(df, cols=lowercase_cols)
    if date_cols:
        df = parse_dates(df, date_cols)
    if num_cols:
        df = to_numeric(df, num_cols)
    if missing_strategies:
        df = fill_missing(df, missing_strategies)
    if dedupe_on:
        df = dedupe(df, subset=dedupe_on)
    if scale_cols:
        for c in scale_cols:
            df = scale_column_minmax(df, c)
    return df


def dataframe_to_csv_bytes(df: pd.DataFrame, index: bool = False) -> bytes:
    buf = io.BytesIO()
    df.to_csv(buf, index=index, encoding="utf-8")
    buf.seek(0)
    return buf.read()
