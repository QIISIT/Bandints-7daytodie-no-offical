#!/bin/sh
# Make both deliverables from the same, uninterrupted 720-frame edit.
set -eu
cd "$(dirname "$0")"
frames=${FRAME_DIR:-frames}
dest=${OUT_DIR:-.}
mkdir -p "$dest"
test -s dialogue.ass
python3 - "$frames" <<'PY'
from pathlib import Path
import sys, wave
with wave.open('88.7.wav', 'rb') as wav:
    if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()) != (2, 2, 48000, 1440000):
        raise SystemExit('Expected a 30 s, 48 kHz stereo PCM16 master')
for n in range(1, 721):
    path = Path(sys.argv[1]) / f'{n:04d}.png'
    if not path.is_file() or not path.stat().st_size:
        raise SystemExit(f'Missing frame {path}')
PY

for target in ${TARGETS:-mp4 webm}; do
    case "$target" in
        mp4)
            name='RedMile-Intro.mp4'
            set -- -c:v libx264 -preset slow -crf 16 -threads 8 -movflags +faststart \
                -map 1:a:0 -c:a aac -b:a 224k -ar 48000 -ac 2
            ;;
        webm)
            name='RedMile.webm'
            set -- -c:v libvpx -deadline good -cpu-used 2 -threads 8 -auto-alt-ref 1 \
                -lag-in-frames 16 -crf 9 -b:v 12M -maxrate 18M -bufsize 36M -g 48
            case "${WEBM_AUDIO:-1}" in
                1)
                    # The muxer accounts for a 3 ms Vorbis pre-roll. Drop just
                    # the final 144 silent samples to end on the last picture.
                    set -- "$@" -map 1:a:0 -af atrim=end_sample=1439856 \
                        -c:a libvorbis -q:a 6 -ar 48000 -ac 2
                    ;;
                0) set -- "$@" -an ;;
                *) echo "WEBM_AUDIO must be 0 or 1" >&2; exit 2 ;;
            esac
            ;;
        *) echo "Unknown target $target" >&2; exit 2 ;;
    esac
    temp="$dest/.$$.partial.$target"
    trap 'rm -f "$temp"' EXIT
    ffmpeg -y -nostdin -hide_banner -loglevel warning -xerror -threads 6 \
        -framerate 24 -start_number 1 -i "$frames/%04d.png" -i 88.7.wav \
        -map 0:v:0 -map_metadata -1 -map_chapters -1 \
        -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,ass=dialogue.ass,fade=t=in:s=0:n=9,fade=t=out:s=704:n=15' \
        -t 30 -pix_fmt yuv420p -colorspace bt709 -color_trc bt709 -color_primaries bt709 \
        "$@" "$temp"
    test "$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 "$temp")" = 720
    test "$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$temp")" = 30.000000
    mv -f "$temp" "$dest/$name"
    trap - EXIT
    echo "$dest/$name"
done
