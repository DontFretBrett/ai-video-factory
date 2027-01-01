# FFmpeg recipes

`-n` stops FFmpeg instead of overwriting. Keep every version.

**Cut a slice of audio for a lip-sync take**, padded to the 5-second minimum:

```bash
ffmpeg -n -ss 12.000 -i audio/vocals.wav -af "atrim=duration=3,asetpts=PTS-STARTPTS,apad=whole_dur=5" -ac 1 -ar 44100 audio/S02.wav
```

**Make every shot identical** before joining (size, frame rate, colour, pixel format). 3 seconds at 24 fps is 72 frames:

```bash
ffmpeg -n -i clips/S02_take1.mp4 -an -vf "fps=24,trim=start=0:end=3,setpts=PTS-STARTPTS,\
scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setsar=1,format=yuv420p" \
  -c:v libx264 -crf 16 -r 24 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 15360 segments/S02.mp4
```

If a take started earlier on the song than the shot does, trim by the difference: source time = song time - take start.

**Join picture only, then add one continuous soundtrack.** Never glue pieces of music together:

```bash
printf "file '%s'\n" S01.mp4 S02.mp4 S03.mp4 > segments/list.txt
ffmpeg -n -f concat -safe 0 -i segments/list.txt -c copy segments/picture.mp4
ffmpeg -n -i segments/picture.mp4 -i audio/master.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart exports/v1.mp4
```

Count frames after every stage. Planned and actual must match; do not hide a mismatch with `-shortest`.

**The true last frame of a clip**, to continue a shot:

```bash
ffmpeg -n -sseof -0.5 -i clips/S01.mp4 -an -vf reverse -frames:v 1 -q:v 2 refs/S01_end.jpg
```

**Burn in captions:** `-vf "subtitles=captions.srt:force_style='FontSize=22,Bold=1,Outline=2,MarginV=36'"`. Keep a clean copy without text for Shorts.

**Delivery copies:** use `scripts/export.py`.

## Traps

- `split`, then per-branch `trim`, then `concat` can silently drop frames in long videos. Render ranges separately and join.
- `zoompan` wobbles on slow moves. Use `scripts/smooth_move.py`.
- Blend and glow filters tint colour in YUV. Convert with `format=gbrp` first.
- MP3 audio inside an MP4 may not play on an iPhone. Use AAC, `yuv420p` and `+faststart`.
- Some FFmpeg builds have no `drawtext` or `subtitles` filter. Check with `ffmpeg -filters`.
