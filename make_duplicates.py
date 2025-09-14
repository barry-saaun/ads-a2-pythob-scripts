#!/usr/bin/env python3
# make_duplicates.py
import argparse
import csv
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(
        description="Replicate rows to create duplicate-heavy datasets."
    )
    ap.add_argument("--input", required=True, help="Input CSV")
    ap.add_argument("--output", required=True, help="Output CSV")
    ap.add_argument(
        "--dupe-factor",
        type=int,
        default=5,
        help="Replicate each data row this many times (default: 5)",
    )
    ap.add_argument(
        "--subset",
        type=float,
        default=1.0,
        help="Use only this fraction of rows to duplicate (0..1, default 1.0)",
    )
    ap.add_argument(
        "--max-rows",
        type=int,
        default=None,
        help="Optional: limit number of input data rows read",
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

        rows = []
        for idx, row in enumerate(rdr):
            if args.max_rows is not None and idx >= args.max_rows:
                break
            rows.append(row)

        cutoff = int(len(rows) * args.subset)
        for i, row in enumerate(rows):
            if i < cutoff:
                for _ in range(args.dupe_factor):
                    wtr.writerow(row)
            else:
                wtr.writerow(row)


if __name__ == "__main__":
    main()
