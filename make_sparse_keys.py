#!/usr/bin/env python3
# make_sparse_keys.py
import argparse
import csv
import string
from pathlib import Path

ALPH = string.ascii_uppercase + string.digits


def make_prefix(i: int, width: int) -> str:
    # Deterministic pseudo-randomish prefix based on index
    base = []
    x = i
    for _ in range(width):
        base.append(ALPH[x % len(ALPH)])
        x = (x * 131 + 17) % 1000003
    return "".join(base)


def main():
    ap = argparse.ArgumentParser(
        description="Rewrite EZI_ADD to have highly diverse leading characters."
    )
    ap.add_argument("--input", required=True, help="Input CSV")
    ap.add_argument("--output", required=True, help="Output CSV")
    ap.add_argument(
        "--lead-chars",
        type=int,
        default=3,
        help="Number of leading chars to diversify (default: 3)",
    )
    ap.add_argument(
        "--max-rows",
        type=int,
        default=None,
        help="Optional: limit number of data rows written",
    )
    args = ap.parse_args()

    inf = Path(args.input)
    ouf = Path(args.output)

    with (
        inf.open("r", newline="", encoding="utf-8") as fin,
        ouf.open("w", newline="", encoding="utf-8") as fout,
    ):
        rdr = csv.reader(fin)
        wtr = csv.writer(fout)

        header = next(rdr, None)
        if header:
            wtr.writerow(header)

        for idx, row in enumerate(rdr):
            if args.max_rows is not None and idx >= args.max_rows:
                break

            ezi = row[1]
            rest = ""
            if ezi:
                # Drop original leading part, keep a tail so records differ
                parts = ezi.split()
                rest = " ".join(parts[1:]) if len(parts) > 1 else ezi

            prefix = make_prefix(idx, args.lead_chars)
            new_ezi = f"{prefix} {rest}".strip()
            row[1] = new_ezi
            wtr.writerow(row)


if __name__ == "__main__":
    main()
