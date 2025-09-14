#!/usr/bin/env python3
# make_dense_prefix.py
import argparse
import csv
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(
        description="Rewrite EZI_ADD to share a dense common prefix."
    )
    ap.add_argument("--input", required=True, help="Input CSV")
    ap.add_argument("--output", required=True, help="Output CSV")
    ap.add_argument(
        "--prefix",
        required=True,
        help='Common prefix to impose, e.g. "230 GRATTAN STREET PARKVILLE"',
    )
    ap.add_argument(
        "--keep-tail-tokens",
        type=int,
        default=1,
        help="Copy this many trailing tokens from original EZI_ADD (default: 1)",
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

        count = 0
        for row in rdr:
            if args.max_rows is not None and count >= args.max_rows:
                break

            ezi = row[1]
            tail_tokens = ezi.split()[-args.keep_tail_tokens :] if ezi else []
            # Build dense-prefix key: <prefix> + " " + tail tokens (if any)
            new_ezi = args.prefix.strip()
            if tail_tokens:
                new_ezi = new_ezi + " " + " ".join(tail_tokens)

            row[1] = new_ezi
            wtr.writerow(row)
            count += 1


if __name__ == "__main__":
    main()
