# The Lantern That Became a Star

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Noct00-bit/makefun-astral-age-sprint/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Noct00-bit/makefun-astral-age-sprint/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

Entry for the make.fun bounty **Astral Age Sprint: One Minute of Star Magic**
(`u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c`).

A vertical 80s New Age space magic fantasy pilot: an indigo-hooded traveller
whose crystal lantern lights for the first time, a chrome ring gate, a star
deer with glass antlers, a nebula storm, and a sigil that bursts into a
star-dawn — ending with the lantern settled as a small star, the opening
character remembered at the close.

## Contents

- `video.mp4` — the finished pilot (1080x1920, H.264 + AAC, ~44 seconds).
- `keyframes.jpg` — the 8-still sheet the judge sees, made from `video.mp4`
  with the bounty's official ffmpeg commands.
- `make_video.py` — the program that made the video: it animates the eight
  original shot stills in `assets/` with slow alternating zooms and
  crossfades, synthesizes the original synth-pad soundtrack from scratch
  (Python standard library only), muxes the MP4, and builds the sheet.
- `assets/shot-1.jpg` … `assets/shot-8.jpg` — the eight original shots,
  generated for this entry with one shared character lock (indigo hood,
  crystal lantern, glass-antlered star deer, magenta/cyan/chrome airbrush
  palette). No real people, borrowed art, music, logos, or characters from
  other properties.
- `main.py` — the make.fun harness entrypoint: copies `keyframes.jpg` to
  `/output/entry.png` and prints that path.

## Rebuild

Requires Python 3 and ffmpeg/ffprobe:

```sh
python3 make_video.py
```

This regenerates `video.mp4` and `keyframes.jpg` from `assets/`.

## License

MIT — see `LICENSE`.
