#!/bin/sh
set -eu
cd "$(dirname "$0")"
root=$PWD
rev=0857400eacbbecc5a67c7d05740efa227d22db39
mkdir -p upstream data
if [ ! -d upstream/synthea ]; then
  git init upstream/synthea
  git -C upstream/synthea remote add origin https://github.com/synthetichealth/synthea.git
  git -C upstream/synthea fetch --depth=1 origin "$rev"
  git -C upstream/synthea checkout --detach FETCH_HEAD
fi
cd upstream/synthea
test "$(git rev-parse HEAD)" = "$rev" && git diff --quiet HEAD || {
  echo "Expected unmodified Synthea $rev" >&2; exit 1;
}
test -f LICENSE && test -f NOTICE
export TZ=UTC
./run_synthea -c "$root/config/synthea.properties" -s 42 -cs 42 -p 100 -a 18-85 \
  -r 20251231 -e 20251231 --exporter.baseDirectory="$root/data/baseline" Massachusetts
