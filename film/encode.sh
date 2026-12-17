#!/bin/sh
# Encode the browser/player master and the optional Unity client movie.
set -eu
cd "$(dirname "$0")"
test -f frames/0720.png
test -f 88.7.wav
mkdir -p ../build/4-RedMileIntro
for target in mp4 webm; do
    if [ "$target" = "mp4" ];then
        set -- -c:v libx264 -preset slow -crf 16 -threads 8 -c:a aac -b:a 224k -movflags +faststart RedMile-Intro.mp4
    else
        set -- -c:v libvpx -deadline good -cpu-used 2 -threads 8 -auto-alt-ref 1 -lag-in-frames 16 -crf 9 -b:v 12M -maxrate 18M -bufsize 36M -g 48 -c:a libvorbis -q:a 6 ../build/4-RedMileIntro/RedMile.webm
    fi
    ffmpeg -y -nostdin -hide_banner -loglevel warning -xerror -threads 6 -framerate 24 -start_number 1 \
       -i 'frames/%04d.png' -i 88.7.wav -map 0:v:0 -map 1:a:0 -map_metadata -1 -map_chapters -1 \
       -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,fade=t=in:s=0:n=9,fade=t=out:s=704:n=15' \
       -t 30 -pix_fmt yuv420p -colorspace bt709 -color_trc bt709 -color_primaries bt709 -ar 48000 -ac 2 "$@"
done
