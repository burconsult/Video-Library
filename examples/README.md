# Reproduce the examples

Run from the repository root. The two supplied silent clips are original outputs. Neither renderer is required to recut them.

## A scored sequence

```sh
video=skills/video-library/scripts/video.py
python3 "$video" render examples/showcase.json out/sequence
python3 examples/score.py out/music.wav
ffmpeg -nostdin -n -i out/sequence/edit.mp4 -i out/music.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k \
  -movflags +faststart out/showcase.mp4
python3 "$video" verify out/showcase.mp4
```

Check 228 frames at 30 fps, 1920 × 1080, stereo AAC at 48 kHz and 7.60 seconds on both tracks. The music resolves as the second shot starts. Listen again near the end for a clean tail. The JSON plan describes picture assembly. The final mux adds a separate soundtrack, so its audio specification differs from the silent edit.

## Two caption formats

[The sample plan](edit.json) uses selectable text. For a visible version, copy the JSON alongside the source, change `caption_mode` to `burn` and use a local font with the required glyphs.

```sh
python3 skills/video-library/scripts/video.py render examples/burn.json out/burn-01 --font "/path/to/font.ttf"
```

Inspect the first words and the join at frame 60. Check that both lines fit inside the image. Keep the SRT for translation.

## Change the graphics

[Signal](signal.mp4) came from the [Remotion starter](../skills/video-library/assets/remotion/index.tsx). To reproduce the render test, place that file and [the harness](../tests/render-remotion.cjs) together in an isolated, reviewed project with React and React DOM 19.2.4 and matched versions of remotion, @remotion/renderer and @remotion/bundler. Point CHROME_PATH at a compatible browser. With no existing proof folder, run `node render-remotion.cjs`. The test writes a still at frame 60 and the 120-frame H.264 file.

[Night Shift](night-shift.mp4) came from the [HyperFrames starter](../skills/video-library/assets/hyperframes/index.html). Use the [setup guide](../skills/video-library/references/hyperframes.md) to prepare the project with the local GSAP runtime. The same source also rendered this alternate by changing six inputs.

[![Day Light in pale lettering with a green sun, blue reflection and a Sunday schedule](../docs/daylight.png)](../skills/video-library/references/hyperframes.md)

Render new versions into separate folders. Check lengths before replacing any source in a copy of the plan. If the first shot changes length, move the musical resolution too.
