# Astral Age — One Minute of Star Magic

[![make.fun](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/jakivvv12-ui/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/jakivvv12-ui/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 60-second vertical pilot for an 80s New Age space magic fantasy series,
made end to end by its own program. A hooded traveller crosses a nebula
sky, reads a glowing sigil, climbs a chrome pyramid and raises a star
orb as the storm breaks — original characters, visuals and sound, nothing
borrowed.

- `render.py` — draws every frame procedurally (numpy + PIL) and encodes
  `video.mp4` (1080×1920, 24 fps, H.264 + original synth-pad AAC audio)
  with ffmpeg. Run: `python3 render.py`
- `video.mp4` — the video itself (60 s, 1080×1920, H.264 + AAC)
- `keyframes.jpg` — the sheet of 8 stills, made from `video.mp4` with the
  kit's exact ffmpeg commands
- `main.py` — the entry program: copies `keyframes.jpg` to
  `/output/entry.png` and prints its path

Entry for the make.fun bounty
[Astral Age Sprint: One Minute of Star Magic](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c).
