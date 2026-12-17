#!/bin/sh
# Run from the release directory on Labs. No host ports or network.
set -eu
name=baseline-archive-wf3
case "${1:-start}" in
 status)
 docker inspect --format '{{.State.Status}} exit={{.State.ExitCode}}' "$name"
 docker logs --tail 4 "$name"
 docker exec baseline_worker_1 python -c "from pathlib import Path;print(len(list(Path('/models/bench/WF-3-50000').glob('*-*-?.json'))),'of 1408 standard and sensitivity simulations saved')"
 ;;
 start)
 if docker container inspect "$name" >/dev/null 2>&1; then
   docker start "$name"
 else
   g++ -std=c++17 -fPIC -O3 -shared -static-libstdc++ -static-libgcc bench/sim.cpp -o bench/sim-next.so
   mv bench/sim-next.so bench/sim.so
   docker run -d --name "$name" --network none --memory 790m --cpus .85 -v "$PWD:/app:ro" -v baseline_models:/models baseline:1 python bench/engine.py @20181022 @20181101 @20181110 @20181118 @20181125 @20181218 @20190101 @20190123 @20190130 @20190205 @20190206 @20190214 @20241031 @20241114 @20241214 @20250102 @20250202 @20250304 @20251030 @20251109 @20251120 @20251211 @20251222 @20260101 @20260128 @20260204 @20260218 @20260302
 fi
 ;;
 publish)
 docker exec baseline_worker_1 python bench/test_study.py
 docker exec baseline_worker_1 python bench/report.py
 docker exec baseline_worker_1 python bench/publish_study.py
 ;;
 *) echo 'Use start, status or publish'; exit 2;;
esac
