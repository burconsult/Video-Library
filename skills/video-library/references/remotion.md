# Remotion for repeatable video

Use React when component state, data or multiple language variants should drive an edit. Read the project entry point and [version check](compatibility.md) first. The [Signal starter](../assets/remotion/index.tsx) is an original 120-frame, 30 fps, 960 × 540 composition. Use a copy as a separate entry or adapt the component into the existing root. Do not register a second root in one application.

## Select the relevant part of the current workflow

- **Create.** Define a composition ID, dimensions, frame rate, duration and typed default props. Keep copy, colour and timings editable. For variable-length inputs, calculate metadata from measured media and return an integer frame count. Establish a deterministic fallback for missing data.
- **Markup.** Animate from useCurrentFrame and useVideoConfig. A Sequence moves the local origin. If the shot starts at frame 60, the child sees 0 there. Use clamped interpolation for bounded motion. Keep springs deterministic. Inspect line wraps with real font files, the longest title and the narrowest output. The starter's decorative waveform is procedural.
- **Media.** Prefer project-compatible components. Use staticFile for project public assets. Check for a matched @remotion/media version before importing its Video or Audio exports. Keep a working older integration when changing only a title. Confirm media decodes using the actual render backend. A browser preview alone is inconclusive.
- **Captions.** Store cue text, startMs, endMs and available confidence or word timing separately. Preserve intentional leading spaces for word-based captions. Quantise once when turning milliseconds into display frames. Retain cue IDs, and recheck timing after a trim.
- **Studio.** Preview on an approved local server if useful. Scrub backwards and jump directly into the middle. Correct animation cannot depend on the preceding browser frames. A local server and an export are separate actions.

## Render in a reviewed, installed project

These commands assume a project-local CLI and an entry at src/index.tsx. Use the actual package manager and composition ID. Choose new output paths.

```sh
./node_modules/.bin/remotion compositions src/index.tsx
./node_modules/.bin/remotion still src/index.tsx Signal out/proof-060.png --frame=60
./node_modules/.bin/remotion render src/index.tsx Signal out/signal.mp4
```

Proof the longest title, a transition and the last readable frame. Reserve overlap when using TransitionSeries. Inspect the actual result with [delivery checks](delivery.md). Preserve props, source, media, exact package versions and the render entry. When a timeline is requested, check [OpenTimelineIO support](https://www.remotion.dev/docs/opentimeline/export) in this version and round-trip a small sample before promising editable effects.

The renderer can require browser and codec downloads. Inspect the [licensing terms](https://www.remotion.dev/license) and [telemetry behaviour](https://www.remotion.dev/docs/telemetry) for the proposed route before relying on an offline or commercial workflow. No publishing, cloud rendering, studio startup or dependency change is implicit.

## Make a variant without changing the master

Copy the starter into a reviewed project. Render a separate proof with this JSON as its input props. For example, a CLI with a supported props file option can read it with `--props=./variant.json`. Use a distinct name for each render.

```json
{"title":"Voice","label":"Audio studies","accent":"#FFAD80"}
```

Keep the same entry point and props for the still and the movie. Check the opening, widest glyphs and final frame. If a label collides, measure the real font after loading and reduce its size or reflow the layout. Canvas width alone cannot predict text width. Test a second language before locking a campaign template.

## Extend the sequence

For a speaker caption from 1.20 to 2.45 seconds at 30 fps, the first frame at or after the start is 36 and the first at or after the end is 74. Display on frames 36 through 73. If the enclosing shot begins at master frame 90, the master interval is [126, 164). Keep one source of truth for those offsets. A local frame from the enclosing Sequence already accounts for its start.

For data-driven length, validate the input once and resolve dimensions and duration before rendering. Keep per-frame code free of network reads, wall-clock time and unseeded randomness. Ensure any asynchronous media or font loading releases its render handle on success and signals failure on error. Check the longest and shortest valid input. Verify that the last frame, the final caption and the audio tail all fit.

A project with interactive playback may have states a linear render will never visit. Encode the chosen state in props or on the frame timeline. Keep any player controls outside the exported composition. For live data, save the approved local snapshot and its timestamp with the edit.
