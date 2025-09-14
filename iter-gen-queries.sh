#!/bin/bash

# Directory containing the input files
INPUT_DIR="../datasets/tests"
# Output directory (same as input in your case)
OUTPUT_DIR="../datasets/tests"

# List of dataset files to iterate over
FILES=("synth_dense.csv" "synth_dupes.csv" "synth_long_keys.csv" "synth_short_keys.csv" "synth_sparse_keys.csv")

for FILE in "${FILES[@]}"; do
	INPUT_PATH="$INPUT_DIR/$FILE"

	if [ -f "$INPUT_PATH" ]; then
		# Strip extension (.csv) from file name if present
		BASENAME=$(basename "$FILE")
		BASENAME_NOEXT="${BASENAME%%.csv}"

		OUTPUT_PATH="$OUTPUT_DIR/queries_${BASENAME_NOEXT}.in"

		echo "Processing $INPUT_PATH -> $OUTPUT_PATH"
		python3 gen_queries.py \
			--input "$INPUT_PATH" \
			--output "$OUTPUT_PATH" \
			--exact 30 \
			--partial 30 \
			--misspell 30 \
			--notfound 10 \
			--seed 1
	else
		echo "Warning: File not found -> $INPUT_PATH"
	fi
done
