#!/usr/bin/env python3
# parse_stats.py
import re, argparse, csv

# Match lines of the form:
# QUERY --> X records found - comparisons: bNNN nNNN sNNN
line_re = re.compile(
    r"^(.*?)\s*-->\s*\d+\s*records found\s*-\s*comparisons:\s*b(\d+)\s+n(\d+)\s+s(\d+)"
)


def main():
    ap = argparse.ArgumentParser(
        description="Parse comparison stats (ignore NOTFOUND) to CSV."
    )
    ap.add_argument("--input", required=True, help="Input stats .txt")
    ap.add_argument("--output", required=True, help="Output CSV")
    args = ap.parse_args()

    rows = []
    with open(args.input, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            # skip lines that are just "QUERY --> NOTFOUND"
            if line.endswith("NOTFOUND"):
                continue
            m = line_re.match(line)
            if m:
                query, b, n, s = m.groups()
                rows.append([query.strip(), int(b), int(n), int(s)])

    with open(args.output, "w", newline="", encoding="utf-8") as fout:
        w = csv.writer(fout)
        w.writerow(["query", "bitCmps", "nodeAccess", "strCmps"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
