#!/bin/sh
# Isolated native Synthea experiment. Keep the original population untouched.
set -eu
cd "$(dirname "$0")"
root=$PWD
mkdir -p data/adjustment_trial
cat config/synthea.properties config/rcm.properties > data/adjustment_trial/trial.properties
cd upstream/synthea
test "$(git rev-parse HEAD)" = 0857400eacbbecc5a67c7d05740efa227d22db39
export TZ=UTC
./run_synthea -c "$root/data/adjustment_trial/trial.properties" -s 42 -cs 42 -p 100 -a 18-85 \
  -r 20251231 -e 20251231 --exporter.baseDirectory="$root/data/adjustment_trial" Massachusetts
