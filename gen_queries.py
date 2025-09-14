#!/usr/bin/env python3
# gen_queries.py
import argparse
import csv
import random
import string
from pathlib import Path


def typo_one(s: str) -> str:
    if not s:
        return s
    pos = random.randrange(len(s))
    alphabet = string.ascii_uppercase + string.ascii_lowercase + string.digits + " "
    new_ch = random.choice(alphabet)
    return s[:pos] + new_ch + s[pos + 1 :]


def main():
    ap = argparse.ArgumentParser(
        description="Generate queries: exact, partial, misspelled, and not-found."
    )
    ap.add_argument("--input", required=True, help="Input CSV with header")
    ap.add_argument("--output", required=True, help="Output queries file")
    ap.add_argument("--exact", type=int, default=20, help="Number of exact queries")
    ap.add_argument("--partial", type=int, default=20, help="Number of partial queries")
    ap.add_argument(
        "--misspell", type=int, default=20, help="Number of misspelled queries"
    )
    ap.add_argument(
        "--notfound", type=int, default=10, help="Number of not-found queries"
    )
    ap.add_argument("--seed", type=int, default=42, help="RNG seed")
    args = ap.parse_args()

    random.seed(args.seed)

    rows = []
    with Path(args.input).open("r", newline="", encoding="utf-8") as fin:
        rdr = csv.reader(fin)
        header = next(rdr, None)
        for row in rdr:
            rows.append(row)

    keys = [r[1] for r in rows if len(r) > 1 and r[1]]
    if not keys:
        raise SystemExit("No EZI_ADD keys found in input.")

    out_lines = []

    # Exact
    for k in random.sample(keys, min(args.exact, len(keys))):
        out_lines.append(k)

    # Partial (prefix truncations)
    for k in random.sample(keys, min(args.partial, len(keys))):
        cut = max(3, len(k) // 3)
        out_lines.append(k[:cut])

    # Misspell (single-character perturbation)
    for k in random.sample(keys, min(args.misspell, len(keys))):
        out_lines.append(typo_one(k))

    # Not found (random strings)
    alphabet = string.ascii_uppercase + string.digits
    for _ in range(args.notfound):
        ln = random.randint(6, 14)
        out_lines.append("NF_" + "".join(random.choice(alphabet) for _ in range(ln)))

    with Path(args.output).open("w", encoding="utf-8") as fout:
        for line in out_lines:
            fout.write(line + "\n")


if __name__ == "__main__":
    main()
