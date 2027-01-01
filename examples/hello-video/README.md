# Hello video

A 16-second promo for this repo: a hook, how it is made, how it is checked, one action. One HTML file, an original score, no paid services.

```bash
bash examples/hello-video/make.sh            # from the repo root; writes examples/hello-video/build/hello.mp4
```

The script downloads GSAP (animation library) from npm, writes the music from `arrangement.json`, renders with HyperFrames, and runs the
checks. The first run also downloads HyperFrames, and a headless browser if you have none.

**Make it yours:** copy the folder out of this repo, then ask your assistant to follow
[motion-graphics](../../skills/motion-graphics/SKILL.md). Change the words, the four colours and the three little demonstrations.
