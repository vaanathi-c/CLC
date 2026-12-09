#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"

STEPS=(
  acquire
  profile_data
  assess_quality
  clean
  integrate
  assess_integration
  analyze
  visualize
)

for step in "${STEPS[@]}"; do
  echo ""
  echo "=== ${step} ==="
  "$PYTHON" "scripts/${step}.py"
done

echo ""
echo "Done. Results are in outputs/tables and outputs/figures."
