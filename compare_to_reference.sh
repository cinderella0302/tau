#!/usr/bin/env bash
# Compare a saved solution tree to the mined reference checkout for each task.
# Output: workspace/tasks/task<N>/comparisons/<SOLUTION>--vs--reference/compare.json
# Same changed-line LCS metric as: tau compare --task ... --solutions A B
#
# Usage:
#   ./compare_to_reference.sh [SOLUTION_NAME] [FIRST_TASK] [LAST_TASK]
# Defaults: Grit-Agent34, 1, 33

for i in {1..33}; do
  echo "=== task$i / Agent34_style_detection vs reference ==="
  tau compare --task "task$i" --solution Grit-Agent34_style_detection --vs-reference
done
