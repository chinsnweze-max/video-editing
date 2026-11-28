#!/usr/bin/env bash
# Final audio pass: optional music bed ducked under the voice, then loudness to TikTok/Reels level.
# Usage: finish_audio.sh IN.mp4 OUT.mp4 [MUSIC.mp3] [MUSIC_DB=-20] [LUFS=-14]
# Ref A target: ~-14 LUFS integrated, LRA ~2 (heavily compressed), music bed ~6 dB under voice
# between words. Ref B: voice only, no bed. Video is stream-copied.
set -euo pipefail
IN="$1"; OUT="$2"; MUSIC="${3:-}"; MDB="${4:--20}"; LUFS="${5:--14}"
VOICE="highpass=f=80,acompressor=threshold=-20dB:ratio=4:attack=5:release=80:makeup=4dB"
if [[ -n "$MUSIC" ]]; then
  ffmpeg -v error -y -i "$IN" -stream_loop -1 -i "$MUSIC" -filter_complex \
    "[0:a]$VOICE,asplit=2[v][sc];[1:a]volume=${MDB}dB[m];\
[m][sc]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=300[md];\
[v][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=${LUFS}:LRA=4:TP=-1[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest "$OUT"
else
  ffmpeg -v error -y -i "$IN" -af "$VOICE,loudnorm=I=${LUFS}:LRA=4:TP=-1" \
    -c:v copy -c:a aac -b:a 192k "$OUT"
fi
echo "-> $OUT"
