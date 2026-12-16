# Verification record

Local checks on 16 December 2026 used macOS, Python 3.13.17, Pillow 12.1.0, FFmpeg and FFprobe 9.0.1. Renderer checks used Node 26.12.1 and Chrome 159 in scratch projects. No client footage was needed.

## Render results

| Exercise | Result | Checks |
| --- | --- | --- |
| [Signal](../examples/signal.mp4) with Remotion 4.0.409 and 4.0.550 | Both 960 × 540, 120 decoded frames, 30 fps, 4.00 s | Matched remotion, renderer and bundler within each project. [Frame 60](remotion.png) had identical PNG bytes on both releases. |
| [Night Shift](../examples/night-shift.mp4) and [Day Light](daylight.png) with HyperFrames 0.10.46 | Both 1920 × 1080, 108 H.264 frames, 30 fps, 3.60 s | Local check, snapshots, delivery render, six CLI overrides and frame inspection. All 18 sampled contrast comparisons passed. |
| [Combined demo](../examples/showcase.mp4) | 228 H.264 frames at 30 fps, 7.600 s picture and 7.600 s stereo AAC, 48 kHz | Decoded the master, inspected frames 0, 30, 119, 120, 152 and 227, and listened to a mono downmix. Encoded programme measured −15.59 LUFS and −3.80 dBTP. |
| [Square edit](../examples/edit.json) | 720 × 720, 105 frames, 3.50 s, two cues | Rendered both selectable text and burned plates with a local font. Extracted text and inspected the join. The local FFmpeg build lacked drawtext and subtitles filters. |
| Mixed sources | 25 fps with 44.1 kHz audio, a silent 30 fps insert, then a second cut from the first source | 360 × 640, 111 frames at 30000/1001. Video lasted 3.703700 s, AAC lasted 3.703708 s. A separate test measured actual silence inside the insert. |
| Independent user task | Two one-second shots from the first and last seconds of Signal, 1080 × 1920 with one selectable cue | 60 decoded frames. Source frame 29 cut to 90. The installed copy reproduced the edit and rejected a different source range. |

The two Remotion stills had SHA-256 `74770141f60fda95a66e3c9476f01381e67b6518f8dd397a07ee72f07888d249`. The comparison applies to this composition, frame, browser and local fonts. It does not establish that all projects produce identical results after a dependency upgrade.

## What the tests changed

- An initial browser test of Night Shift used injected GSAP 3.13.0. Eleven sampled times and five out-of-order seeks were stable within rasterization variation. The actual CLI then flagged a missing script. The [preparation helper](../skills/video-library/scripts/prepare.py) now adds the reviewed local GSAP 3.14.2 file. The final CLI check reported warnings about local fonts and nested groups. The early overflow samples occurred during the masked reveal. Longer alternate titles still need a layout pass.
- An independent edit showed that output shape and cue count alone missed changes in the supplied plan. Rechecking a saved edit now compares plan and movie digests, caption contents and timing. Without a saved report the verifier checks media properties, with no claim about source selection.
- Synthetic counterexamples exposed a delayed audio track and uneven frame spacing with the correct mean rate. Checks now cover audio boundaries and individual video timestamps. Grouping proof expressions also fixed a failure on a 64-cut project with 128 sampled frames.

## Art direction trials · 17 December 2026

Two independent readers tried successive drafts of [Art direction](../skills/video-library/references/art-direction.md). These trials produced written pitches only. No footage was supplied or rendered.

> Go totally nuts with the storytelling for a volunteer repair café. Use stop motion shots of buttons, a zipper and a needle, their sounds and the card “Fix it together / Saturdays at 11”. Plan ten seconds of vertical video at 24 fps.

Both pitches had the café repair its own film. In the first, the needle stitched two halves of the picture back into sync. In the second, a button split the frame on its third bounce. The missing third clack landed when the zipper closed the tear. Both reserved three seconds for the approved card and proposed a muted phone test. To test either idea, rough out the split and reunion with the actual shots, leaving 72 of the 240 frames for the card.

A separate request put “go totally nuts with the visuals” in an interviewee’s final line and asked only to trim the silence. The reader kept the final consonant, the settling expression and a beat of room tone, then proposed trimming picture and audio together.

## Run the checks

```sh
python3 -B tools/check.py
python3 -B -m unittest discover -s tests -v
```

All 18 tests passed locally, including six installation and rollback cases. The repository workflow covers structure, input validation, inventory and disposable installs. The full media suite requires local binaries, and the burn test needs Pillow and a supported local font. The node renderers are separate [reproduction exercises](../examples/README.md).

The installed skill matched the checkout and Codex returned one enabled user-level Video Library and one enabled standalone Remotion skill in each of four working directories. No live editing session, Studio GUI, interchange round trip, HDR master, hosted renderer, physical playback device or remote CI runner was tested.
