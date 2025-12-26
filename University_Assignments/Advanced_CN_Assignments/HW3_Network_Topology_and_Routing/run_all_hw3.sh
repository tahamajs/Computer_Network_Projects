#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"
mkdir -p results

echo "=== Running Part C scenarios sequentially ==="
for C in PartC/C1 PartC/C2 PartC/C3; do
  echo "-- Scenario $C --"
  pushd "$C" > /dev/null
  # start servers for hosts listed in ip_config.txt (H1,R1,R2,R3,R4,H2)
  for H in H1 R1 R2 R3 R4 H2; do
    LOG="$ROOT_DIR/results/${C##*/}-$H.log"
    echo "Starting server for $H (log: $LOG)"
    python3 server.py $H > "$LOG" 2>&1 &
    sleep 0.5
  done
  # wait a bit for servers to initialize
  sleep 2
  # run a short local check: list processes
  ps aux | rg "server.py|python3" || true
  popd > /dev/null
  echo "Running PartA and PartB against scenario ${C##*/}"
  # Run PartA noninteractive
  echo "PartA: running..."
  (cd PartA && sudo -E python3 run_noninteractive.py) > "results/${C##*/}_PartA.log" 2>&1 || echo "PartA run had errors (see log)"
  # Run PartB noninteractive
  echo "PartB: running..."
  (cd PartB && sudo -E python3 start_noninteractive.py) > "results/${C##*/}_PartB.log" 2>&1 || echo "PartB run had errors (see log)"
  echo "Stopping servers for $C"
  pkill -f "server.py" || true
  sleep 1
done

echo "=== Completed runs. Results in results/ ==="






















