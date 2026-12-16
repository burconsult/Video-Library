# Editable title cards with HyperFrames

Use HTML, inline SVG and a paused timeline for short graphics that need copy, palette or timing changes. Start from the [Night Shift template](../assets/hyperframes/index.html). Keep the editable source with the export. It is a silent 1920 × 1080 composition lasting 3.6 seconds at 30 fps.

## Make a variation

- Open the unprepared HTML directly for a still. For animation, use the prepared project below. Its timeline is paused until the renderer sets the clock.
- Edit `station`, `titleTop`, `titleBottom`, `schedule`, `sun` and `sea` in Studio or in the `data-composition-variables` defaults. For a new master, update the matching HTML text and CSS fallback colors too. Check the longest words against the inner margin and the rings. Local font metrics can vary.
- Keep the root composition ID and `window.__timelines["night"]` in sync. Set all timing in seconds. The example animates children of timed clips so the renderer can manage clip visibility. Track indices define lanes. CSS controls stacking.
- To retime the card, adjust both clip durations, the root duration and the last timeline position together. Preserve a quiet reading hold after the star pulses. For multiple scenes, use matching host and template IDs per the [composition format](https://github.com/heygen-com/hyperframes/blob/82582ad196179a5fc0fd9d0d3ef0a7b6ac213b99/skills/hyperframes/references/format.md).

## Local checks and export

The [CLI revision reviewed](https://github.com/heygen-com/hyperframes/blob/82582ad196179a5fc0fd9d0d3ef0a7b6ac213b99/packages/cli/package.json) reports 0.10.46 and requires Node 22.19.0 or later. Use an approved local installation, browser and FFmpeg tools. Inspect the installed version and help before assuming [these commands](https://github.com/heygen-com/hyperframes/blob/82582ad196179a5fc0fd9d0d3ef0a7b6ac213b99/skills/hyperframes-cli/SKILL.md) apply. From a project with that package already installed, use the [preparation helper](../scripts/prepare.py). It creates a fresh project with an explicit local script tag and checks the SHA-256 of the GSAP 3.14.2 file bundled in this release. For other versions, review their runtime and local script requirements first. Never replace this dependency with an unreviewed CDN URL.

```sh
skill="${CODEX_HOME:-$HOME/.codex}/skills/video-library"
python3 "$skill/scripts/prepare.py" node_modules/hyperframes night
export PATH="$PWD/node_modules/.bin:$PATH"
cd night
```

Set HYPERFRAMES_BROWSER_PATH to the approved local browser if needed. Choose an unused output path.

```sh
(
  export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_NO_AUTO_INSTALL=1
  export HYPERFRAMES_NO_CAPTURE_DOTENV=1 HYPERFRAMES_NO_OPTIONAL_INSTALL=1 HYPERFRAMES_CHROME_SANDBOX=1
  hyperframes check --json &&
  hyperframes snapshot
)
```

Resolve errors and confirm that the layout and contrast checks sampled frames. Review the PNGs under `.hyperframes/artifacts/snapshots/` for clipped text, banding and readability. When the graphic passes review, export it locally.

```sh
(
  export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_NO_AUTO_INSTALL=1
  export HYPERFRAMES_NO_CAPTURE_DOTENV=1 HYPERFRAMES_NO_OPTIONAL_INSTALL=1 HYPERFRAMES_CHROME_SANDBOX=1
  hyperframes render --quality delivery -o night-shift.mp4 &&
  ffprobe -v error -count_frames -show_entries stream=codec_type,width,height,avg_frame_rate,nb_read_frames:format=duration -of json night-shift.mp4
)
```

The [telemetry](https://github.com/heygen-com/hyperframes/blob/82582ad196179a5fc0fd9d0d3ef0a7b6ac213b99/skills/hyperframes-cli/references/upgrade-info-misc.md) and [update controls](https://github.com/heygen-com/hyperframes/blob/82582ad196179a5fc0fd9d0d3ef0a7b6ac213b99/packages/cli/src/utils/autoUpdate.ts) apply only inside each subshell. For strict offline work, pre-stage all dependencies and block outbound connections. Browser provisioning, font resolution and other features may contact remote services. Skip cloud render, sharing and provider integrations unless requested.

Expect 108 frames numbered 0–107, 30 fps, 1920 × 1080, 3.60 seconds and no intended audio. Decode and watch the result. Compare the entrance, pulse and final hold against the source.

## Test a copy change

In the same project and with the same local settings, add this option to the render command and choose a different file for the alternate.

```sh
--variables '{"station":"EARLY HOURS FM","titleTop":"DAY","titleBottom":"LIGHT","schedule":"SUNDAYS   07:00 – 09:00","sun":"#23dc95","sea":"#50bfff"}'
```

The base card and this variant each rendered 108 frames in CLI 0.10.46. The checker reported local font and nested structure warnings. Inspect early frames during the reveal and check title width. Longer words can touch the rings. The Studio interface remains untested.
