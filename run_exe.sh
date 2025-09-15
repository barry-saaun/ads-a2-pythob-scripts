#!/bin/bash

# Usage: ./run.sh <arg1> <integer> [--part]
# arg1 = first argument (e.g., "2")
# arg2 = integer to replace "22"
# arg3 = optional flag (--part) to choose testpart vs test
#        or --help to display usage information

show_help() {
	cat <<EOF
Usage: $0 <stage_num> <integer> [--part]

Arguments:
  <stage_num>      The stage level (e.g., "2")
  <dataset>    Number of test input from the dataset "22"
  --part       Optional flag to use testpart instead of test
  --help       Show this help message

Examples:
  $0 2 5
     Runs ./dict2 with arg1=2, dataset_5.csv, test5.in, and output5.txt

  $0 2 5 --part
     Runs ./dict2 with arg1=2, dataset_5.csv, testpart5.in, and outputpart5.txt
EOF
}

# Check for --help flag
if [ "$1" == "--help" ] || [ "$2" == "--help" ] || [ "$3" == "--help" ]; then
	show_help
	exit 0
fi

if [ $# -lt 2 ]; then
	echo "Error: Missing required arguments."
	show_help
	exit 1
fi

STAGE_NUM=$1
DATASET_NUM=$2
FLAG=$3

DATASET="../datasets/tests/dataset_${DATASET_NUM}.csv"

# Decide which test file and output file to use
if [ "$FLAG" == "--part" ]; then
	TESTFILE="../datasets/tests/testpart${DATASET_NUM}.in"
	OUTPUT="./outputs/outputpart${DATASET_NUM}.txt"
else
	TESTFILE="../datasets/tests/test${DATASET_NUM}.in"
	OUTPUT="./outputs/output${DATASET_NUM}.txt"
fi

# Ensure outputs directory exists
mkdir -p ./outputs

# Check if dataset exists
if [ ! -f "$DATASET" ]; then
	echo "Error: Dataset file not found: $DATASET"
	exit 1
fi

# Check if test input exists
if [ ! -f "$TESTFILE" ]; then
	echo "Error: Test input file not found: $TESTFILE"
	exit 1
fi

# Run the command
./dict2 "$STAGE_NUM" "$DATASET" "$OUTPUT" <"$TESTFILE"
