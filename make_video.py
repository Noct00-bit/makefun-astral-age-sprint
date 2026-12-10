#!/usr/bin/env python3
"""Build "The Lantern That Became a Star" — a 48-second vertical 80s New Age
space magic fantasy pilot for the make.fun Astral Age Sprint bounty.

The eight shot stills in assets/ are original artwork generated for this
entry. This program:
  1. normalizes each still to 1080x1920 and animates it with a slow
     alternating zoom/pan (6 seconds per shot, 30 fps),
  2. joins the shots with short crossfades,
  3. synthesizes an original synth-pad + arpeggio soundtrack (stdlib only),
  4. muxes H.264 video + AAC audio into video.mp4,
  5. builds keyframes.jpg with the bounty official ffmpeg commands.

Run: python3 make_video.py   (requires ffmpeg/ffprobe on PATH)
"""
import math
import os
import struct
import subprocess
import sys
import wave

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
WORK = os.path.join(ROOT, "build")
SHOTS = [os.path.join(ASSETS, f"shot-{i}.png") for i in range(1, 9)]
FPS = 30
SHOT_SECONDS = 6
FADE = 0.6
W, H = 1080, 1920


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def find_shot(path):
    if os.path.exists(path):
        return path
    for ext in (".jpg", ".jpeg", ".webp"):
        alt = path.rsplit(".", 1)[0] + ext
        if os.path.exists(alt):
            return alt
    raise FileNotFoundError(path)


def make_clip(index, src):
    """One 6s clip: upscale, slow zoom (direction alternates), 1080x1920."""
    out = os.path.join(WORK, f"clip-{index}.mp4")
    frames = FPS * SHOT_SECONDS
    if index % 2 == 0:  # zoom in
        z = f"min(1+0.12*on/{frames},1.12)"
    else:  # zoom out
        z = f"max(1.12-0.12*on/{frames},1.0)"
    vf = (
        f"scale=2160:3840:force_original_aspect_ratio=increase,"
        f"crop=2160:3840,"
        f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
        f":d={frames}:s={W}x{H}:fps={FPS},format=yuv420p"
    )
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src,
         "-vf", vf, "-t", str(SHOT_SECONDS), "-r", str(FPS),
         "-c:v", "libx264", "-preset", "medium", "-crf", "22", out])
    return out


def synth_audio(path, seconds):
    """Original New Age pad + soft arpeggio, synthesized from scratch."""
    sr = 44100
    n = int(sr * seconds)
    # Am - F - C - G, two bars each, slow dreamy progression
    chords = [
        [110.00, 220.00, 261.63, 329.63],   # Am
        [87.31, 174.61, 220.00, 261.63],    # F
        [130.81, 261.63, 329.63, 392.00],   # C
        [98.00, 196.00, 246.94, 293.66],    # G
    ]
    chord_len = seconds / 8.0
    arp_notes = [440.00, 523.25, 659.25, 783.99, 659.25, 523.25]
    frames = bytearray()
    for i in range(n):
        t = i / sr
        ci = int(t / chord_len) % 4
        chord = chords[ci]
        local = (t % chord_len) / chord_len
        env = min(local * 4, 1.0) * min((1 - local) * 4 + 0.35, 1.0)
        pad = sum(math.sin(2 * math.pi * f * t) * 0.16 +
                  math.sin(2 * math.pi * f * 2 * t) * 0.04 for f in chord)
        lfo = 0.85 + 0.15 * math.sin(2 * math.pi * 0.08 * t)
        # gentle arpeggio, one note every 0.75s with a soft decay
        step = int(t / 0.75)
        note = arp_notes[step % len(arp_notes)] * (1 if ci % 2 == 0 else 0.8909)
        nt = (t % 0.75) / 0.75
        arp = math.sin(2 * math.pi * note * t) * 0.10 * math.exp(-2.2 * nt)
        fade = min(t / 2.0, 1.0) * min((seconds - t) / 3.0, 1.0)
        v = (pad * env * lfo + arp) * fade
        v = max(-0.92, min(0.92, v))
        s = int(v * 32767)
        frames += struct.pack("<hh", s, int(s * 0.96))
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(frames))


def main():
    os.makedirs(WORK, exist_ok=True)
    clips = [make_clip(i, find_shot(p)) for i, p in enumerate(SHOTS)]
    total = SHOT_SECONDS * len(clips) - FADE * (len(clips) - 1)
    audio = os.path.join(WORK, "soundtrack.wav")
    synth_audio(audio, total)

    # xfade chain
    inputs = []
    for c in clips:
        inputs += ["-i", c]
    inputs += ["-i", audio]
    fc = []
    label = "0:v"
    offset = SHOT_SECONDS - FADE
    for i in range(1, len(clips)):
        out_label = f"v{i}"
        fc.append(f"[{label}][{i}:v]xfade=transition=fade:duration={FADE}"
                  f":offset={offset:.2f}[{out_label}]")
        label = out_label
        offset += SHOT_SECONDS - FADE
    video = os.path.join(ROOT, "video.mp4")
    run(["ffmpeg", "-v", "error", "-y"] + inputs +
        ["-filter_complex", ";".join(fc),
         "-map", f"[{label}]", "-map", f"{len(clips)}:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "22",
         "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "160k", "-shortest", video])
    print("wrote", video)

    # Official bounty sheet commands, verbatim logic:
    #   D=$(ffprobe ... format=duration ...)
    #   for i in 0..7: T=(i+0.5)*D/8; ffmpeg -ss T ... scale/pad 248:441 still-i.png
    #   ffmpeg -i still-%d.png -vf tile=4x2:padding=4:color=black -q:v 3 keyframes.jpg
    dur = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", video], check=True, capture_output=True, text=True
    ).stdout.strip()
    d = float(dur)
    for i in range(8):
        t = (i + 0.5) * d / 8
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video,
             "-frames:v", "1", "-vf",
             "scale=248:441:force_original_aspect_ratio=decrease,"
             "pad=248:441:(ow-iw)/2:(oh-ih)/2:black",
             os.path.join(WORK, f"still-{i}.png")])
    sheet = os.path.join(ROOT, "keyframes.jpg")
    run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(WORK, "still-%d.png"),
         "-vf", "tile=4x2:padding=4:color=black", "-frames:v", "1",
         "-q:v", "3", sheet])
    size = os.path.getsize(sheet)
    if size > 1048576:  # official fallback: -q:v 8
        run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(WORK, "still-%d.png"),
             "-vf", "tile=4x2:padding=4:color=black", "-frames:v", "1",
             "-q:v", "8", sheet])
        size = os.path.getsize(sheet)
    print(f"wrote {sheet} ({size} bytes)")
    print(video)


if __name__ == "__main__":
    sys.exit(main())
