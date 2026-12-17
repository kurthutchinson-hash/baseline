#!/bin/sh
# From the Baseline release root. No exposed job endpoint.
set -eu
part=${2:-c2}
case "$part" in
 ab) file=bench/eff_ab.py;quality=;;
 split1) file=eff/ablate.py;quality=;;
 c1) file=eff/fit.py;quality=;;
 c2) file=eff/fit.py;quality=1;;
 *) echo 'Choose ab, split1, c1 or c2';exit 2;;
esac
name=baseline-eff-$part
[ "$part" != ab ] || name=baseline-eff-ab1
case "${1:-status}" in
 status)
 docker inspect --format '{{.State.Status}} exit={{.State.ExitCode}}' "$name"
 docker logs --tail 8 "$name"
 docker exec baseline_worker_1 python -c "from pathlib import Path;print([(p.name,len(list(p.glob('*.json')))) for p in Path('/models/bench').glob('EFF-*')])"
 ;;
 start)
 if docker container inspect "$name" >/dev/null 2>&1;then
  if [ "$(docker inspect --format '{{.State.Running}}' "$name")" != true ];then docker start "$name";fi
 else
  docker run -d --name "$name" --network none --memory 730m --cpus .65 -e QUALITY="$quality" -v "$PWD:/app:ro" -v baseline_models:/models baseline:1 python "$file"
 fi
 ;;
 *) echo 'Use start or status';exit 2;;
esac
