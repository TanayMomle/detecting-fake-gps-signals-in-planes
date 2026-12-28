"""Compares two files of the same day.

    python src/compare.py data/check/2025-11-02.parquet data/2025-11-02.parquet
"""
import sys

import pandas as pd


def compare(one, two):
    """one line of text for each check"""
    lines = [f"rows: {len(one)} and {len(two)}", f"planes: {one.icao.nunique()} and {two.icao.nunique()}"]
    if len(one) != len(two):
        return lines + ["The number of rows is different, so the columns were not compared."]
    for column in one.columns:
        a, b = one[column], two[column]
        if column in ("icao", "type"):
            lines.append(f"{column}: {(a != b).sum()} different")
        else:
            lines.append(f"{column}: {((a != b) & (a.notna() | b.notna())).sum()} different, "
                         f"largest difference {(a - b).abs().max():g}, empty in only one file {(a.isna() != b.isna()).sum()}")
    return lines


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Write it like this: python src/compare.py data/check/2025-11-02.parquet data/2025-11-02.parquet")
    print("\n".join(compare(*(pd.read_parquet(path).astype({"icao": str, "type": str}) for path in sys.argv[1:]))))
