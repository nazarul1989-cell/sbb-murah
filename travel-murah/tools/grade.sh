#!/bin/bash
# Premium travel grade. Re-run after tools/build.py (it rewrites index.html).
set -e
cd "$(dirname "$0")/.."
DAY='{"intensity":0.9,"adjust":{"contrast":0.10,"highlights":-0.20,"shadows":0.07,"whites":0.02,"blacks":-0.05,"vibrance":0.14,"saturation":-0.02,"temperature":0.03},"details":{"vignette":0.2,"grain":0.03}}'
WARM='{"intensity":0.9,"adjust":{"exposure":0.03,"contrast":0.08,"highlights":-0.16,"shadows":0.08,"blacks":-0.04,"vibrance":0.06,"saturation":-0.06,"temperature":-0.07},"details":{"vignette":0.2,"grain":0.03}}'
NIGHT='{"preset":"night-lift","intensity":0.85,"adjust":{"contrast":0.06,"vibrance":0.08},"details":{"vignette":0.22,"grain":0.035}}'
hyperframes media-treatment --selector "video.day" --grading "$DAY" --apply --json | python3 -c "import json,sys;d=json.load(sys.stdin);print('day',d.get('ok'),d.get('count'))"
hyperframes media-treatment --selector "video.warm" --grading "$WARM" --apply --json | python3 -c "import json,sys;d=json.load(sys.stdin);print('warm',d.get('ok'),d.get('count'))"
hyperframes media-treatment --selector "video.night" --grading "$NIGHT" --apply --json | python3 -c "import json,sys;d=json.load(sys.stdin);print('night',d.get('ok'),d.get('count'))"
