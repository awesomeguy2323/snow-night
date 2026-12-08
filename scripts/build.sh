#!/usr/bin/env bash
# Build the whole film from nothing. Run from the repository root:  bash scripts/build.sh
# Needs the recordings in samples/ for the sound (see samples/README.md).
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
mkdir -p bg cache out audio preview
PY=${PYTHON:-python3}

# 1. layouts: plain 3D renders that only exist to be painted over
$PY src/ext.py 100 48
$PY src/room.py s2 100 32 tabledonabe
$PY src/room.py s3 100 32 "tabledonabe,=daikon,=leaf,=spicebox,=spice,=egg,=wicker,=basket,=mug,=ohitsu"
$PY src/room.py s4 100 32 donabe,donabelid,tabledonabe
$PY src/room.py s5 100 32 tabledonabe,donabelid,fire
$PY src/room.py s6 100 32 tabledonabe
$PY src/room.py s8 100 32 tabledonabe,table
$PY src/room.py s9 100 32 donabe,donabelid,tabledonabe

# 2. backgrounds: repaint every layout in gouache strokes
$PY src/outside.py
$PY src/s1_paint.py
$PY src/s1_plates.py
$PY src/bgfin.py s2 s3 s4 s5 s6 s8 s9

# 3. the nine shots
for s in s1 s2 s3 s4 s5 s6 s7 s8 s9; do $PY src/$s.py render; done

# 4. score, sound and mix
$PY src/music.py
$PY src/sfx.py

# 5. join and encode
: > out/list.txt
for s in s1 s2 s3 s4 s5 s6 s7 s8 s9; do echo "file '${s}_0000.mp4'" >> out/list.txt; done
ffmpeg -y -loglevel error -f concat -safe 0 -i out/list.txt -c copy out/picture.mp4
ffmpeg -y -loglevel error -i out/picture.mp4 -i audio/mix.wav -map 0:v -map 1:a -map_metadata -1 \
  -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -x264-params keyint=48 -c:a aac -b:a 320k -movflags +faststart -fflags +bitexact -flags:v +bitexact -flags:a +bitexact "out/Snow Night.mp4"
