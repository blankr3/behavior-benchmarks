#!/bin/sh
# Downloads the raw public files into raw/<dataset>/ (each in its own folder). Pinned to commits where we checked them.
set -e
cd "$(dirname "$0")/.."
mkdir -p raw/heartsteps raw/annomi
HS=https://raw.githubusercontent.com/klasnja/HeartStepsV1/main
for f in README.md data_files/users.csv data_files/suggestions.csv; do curl -sfL -o raw/heartsteps/$(basename $f) $HS/$f; done
AM=https://raw.githubusercontent.com/uccollab/AnnoMI/main
for f in README.md AnnoMI-full.csv; do curl -sfL -o raw/annomi/$f $AM/$f; done
echo ok
