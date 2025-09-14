#!/bin/bash
# batch_parse.sh
# Iterates over stats files in ../outputs/{ll,pat} and parses them into CSVs

# Path to your parser script
PARSER=./parse-stats-csv.py

# Input/output base directory
BASE=../src/outputs

for sys in ll pat; do
	indir="$BASE/$sys"
	echo "Processing directory: $indir"

	for file in "$indir"/stats-*.txt; do
		[ -e "$file" ] || continue    # skip if no matches
		base=$(basename "$file" .txt) # e.g., stats-output22
		out_csv="$indir/$base.csv"
		echo "  -> Parsing $file to $out_csv"
		python3 "$PARSER" --input "$file" --output "$out_csv"
	done
done
