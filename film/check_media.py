"""Decode both exports and compare their edits and audio against 88.7.wav."""
import argparse
import json
from pathlib import Path
import subprocess
import wave

import numpy as np

RATE = 48000
FRAMES = 720
CUTS = (61, 121, 166, 256, 301, 376, 406, 451, 481, 541, 649)


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def decode(path, *args):
    return subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i', str(path),
        *args, 'pipe:1',
    ])


def master(path):
    with wave.open(str(path), 'rb') as source:
        params = (source.getframerate(), source.getnchannels(), source.getsampwidth(),
                  source.getnframes())
        require(params == (RATE, 2, 2, 30 * RATE), f'Unexpected PCM format {params}')
        pcm = np.frombuffer(source.readframes(30 * RATE), '<i2').reshape(-1, 2)
    require(pcm.shape == (30 * RATE, 2), 'Truncated PCM')
    require(np.abs(pcm.astype(float)).max() < 32767, 'PCM clips')
    require(np.any(pcm[:, 0] != pcm[:, 1]), 'Expected stereo master')
    return pcm.astype(float) / 32768


def check_sound(path, reference):
    buf = decode(path, '-map', '0:a:0', '-vn', '-f', 'f32le')
    snd = np.frombuffer(buf, '<f4').reshape(-1, 2)
    # AAC and Vorbis may return a short padding block at the end.
    require(abs(len(snd) - len(reference)) <= 1024, 'Missing audio at the end')
    offsets, scores = [], []
    for sec in (1, 7, 9, 17, 20, 23, 28):
        span = slice(sec * RATE, (sec + 1) * RATE)
        a = reference[span].mean(axis=1)
        b = snd[span].mean(axis=1)
        spectrum = np.conj(np.fft.rfft(a)) * np.fft.rfft(b)
        corr = np.fft.irfft(spectrum) / np.sqrt(np.sum(a * a) * np.sum(b * b))
        delay = int(corr.argmax())
        offsets.append(delay if delay < RATE // 2 else delay - RATE)
        scores.append(corr.max())
    print(f'  Audio offsets in samples {offsets}, minimum correlation {min(scores):.4f}')
    require(max(map(abs, offsets)) <= 192 and min(scores) > .90,
            f'{path.name} does not follow the PCM master')


def check_movie(path, vcodec, acodec, height, reference):
    print(path.name, flush=True)
    info = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)
    ]))
    streams = info['streams']
    expected = [vcodec, acodec] if acodec else [vcodec]
    require([s['codec_name'] for s in streams] == expected, 'Unexpected codecs')
    require(float(info['format']['duration']) == 30, 'Expected 30 seconds')
    require(all(float(s['start_time']) == 0 for s in streams), 'Unexpected stream offset')
    v = streams[0]
    require((v['width'], v['height']) == (height * 16 // 9, height), 'Unexpected resolution')
    require(v['r_frame_rate'] == '24/1' and v['pix_fmt'] == 'yuv420p', 'Unexpected timing or pixel format')
    buf = decode(path, '-map', '0:v:0', '-an', '-vf', 'scale=96:54:flags=area,format=gray',
                 '-fps_mode', 'passthrough', '-pix_fmt', 'gray', '-f', 'rawvideo')
    frames = np.frombuffer(buf, np.uint8).reshape(-1, 96 * 54).astype(np.float32)
    require(len(frames) == FRAMES, 'Expected 720 decoded frames')
    require(frames[[0, -1]].max() < 8, 'Missing fade to black')
    require(frames[10:-17].std(axis=1).min() > 8, 'Unexpected blank frame')
    delta = np.abs(np.diff(frames, axis=0)).mean(axis=1)
    require(np.all(delta > .01), 'Duplicate frame')
    for frame in CUTS:
        require(delta[frame - 2] > 15, f'Missing edit at frame {frame}')
    print(f"  {v['width']} × {height}, 24 fps, 30 s, 720 frames, no adjacent duplicates, 12 shots")
    if acodec:
        a = streams[1]
        require(a['channels'] == 2 and int(a['sample_rate']) == RATE, 'Expected stereo 48 kHz')
        check_sound(path, reference)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--height', type=int, default=1080)
    parser.add_argument('--silent-webm', action='store_true')
    args = parser.parse_args()
    mix = master(Path(__file__).with_name('88.7.wav'))
    check_movie(args.directory / 'RedMile-Intro.mp4', 'h264', 'aac', args.height, mix)
    check_movie(args.directory / 'RedMile.webm', 'vp8',
                None if args.silent_webm else 'vorbis', args.height, mix)
