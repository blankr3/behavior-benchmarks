#!/bin/sh
# Downloads the raw public files into raw/<dataset>/ (each in its own folder). Pinned to commits where we checked them.
set -e
cd "$(dirname "$0")/.."
mkdir -p raw/heartsteps raw/annomi
HS=https://raw.githubusercontent.com/klasnja/HeartStepsV1/main
for f in README.md data_files/users.csv data_files/suggestions.csv; do curl -sfL -o raw/heartsteps/$(basename $f) $HS/$f; done
AM=https://raw.githubusercontent.com/uccollab/AnnoMI/main
for f in README.md AnnoMI-full.csv; do curl -sfL -o raw/annomi/$f $AM/$f; done
# ESConv (CC BY-NC 4.0) and UIC health-coaching SMS (CC BY-NC 4.0): research use only, so fetched, not committed
mkdir -p raw/esconv raw/uic
EC=https://raw.githubusercontent.com/thu-coai/Emotional-Support-Conversation/main
for f in ESConv.json strategy.json LICENSE; do curl -sfL -o raw/esconv/$f $EC/$f; done
curl -sfL -o raw/uic/uic.zip https://codeload.github.com/uic-nlp-lab/virtualcoachdata/zip/a054c1f01ac9bb6c466df0a32907fb0d9a5429a1
(cd raw/uic && unzip -q -o uic.zip && rm uic.zip)
# LifeSnaps (CC BY 4.0, Zenodo 10.5281/zenodo.7229547, 615 MB)
mkdir -p raw/lifesnaps
[ -d raw/lifesnaps/unz ] || (curl -sfL -o raw/lifesnaps/rais_anonymized.zip https://zenodo.org/api/records/7229547/files/rais_anonymized.zip/content && cd raw/lifesnaps && unzip -q -o rais_anonymized.zip -d unz)
echo ok
