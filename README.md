# Video Library

**One Codex skill for editing footage and making motion graphics.** Plan a cut, reframe it for a phone, change a title, mix a soundtrack and check the finished file. The [catalog](skills/video-library/catalog.md) routes each request to the relevant parts of 13 short guides.

[Watch the 7.6-second demo with sound](examples/showcase.mp4) · [Try an edit](#try-an-edit) · [Install](#install) · [Source review](docs/sources.md) · [Test results](docs/test-results.md) · [GitHub checks](https://github.com/burconsult/Video-Library/actions/workflows/check.yml)

| [Signal · Remotion](examples/signal.mp4) | [Night Shift · HyperFrames](examples/night-shift.mp4) |
| --- | --- |
| [![Cream Sound lettering beside a lime waveform on dark green](docs/remotion.png)](examples/signal.mp4) | [![Night Shift radio ident with a coral sunset over violet water](docs/hyperframes.png)](examples/night-shift.mp4) |
| [React source](skills/video-library/assets/remotion/index.tsx) · 120 frames | [HTML source](skills/video-library/assets/hyperframes/index.html) · 108 frames |

Listen for the chord change at four seconds. It lands on the first frame of Night Shift. Both shots, the [cut list](examples/showcase.json) and the [score](examples/score.py) can be edited separately. [Rebuild the demo](examples/README.md) from the two included shots with Python and FFmpeg.

## How far can the edit go?

“Give the last cut a little kick” might change one sound cue. “Go totally nuts with the storytelling” invites a new structure. The [art direction guide](skills/video-library/references/art-direction.md) uses the freedom in your brief and asks a question only when the answer would change the treatment.

Try **Night Garden**. The Design Library poster offers three entry times, 20:00, 21:00 and 22:00. The bud stays closed while its shadow blooms. For a six-second film, give each hour two seconds. Then try one second, one second and four. Does the longer last hold give viewers time to spot the trick and read the date? Watch muted at phone size and check the title against the widest spread of petals.

## Pick a starting point

| Request | Start here | What you get |
| --- | --- | --- |
| Trim an interview and deliver a vertical cut | [Local editing](skills/video-library/references/local.md) · [Dialogue](skills/video-library/references/dialogue.md) | A validated JSON plan, MP4, captions and frame proofs |
| Make a tutorial easier to follow | [Pacing](skills/video-library/references/editorial.md) · [Screen recording](skills/video-library/references/screen.md) | Alternative edits that protect the action and its result |
| Learn from a reference film | [Shot analysis](skills/video-library/references/reference.md) | A timing map and a plan for original material |
| Make a title with changeable text and colours | [HyperFrames](skills/video-library/references/hyperframes.md) | A seekable HTML composition with six variables |
| Render multiple versions from data | [Remotion](skills/video-library/references/remotion.md) · [Version checks](skills/video-library/references/compatibility.md) | A React composition and a read-only dependency inventory |
| Finish an existing sequence | [Timeline](skills/video-library/references/timeline.md) · [Editor handoff](skills/video-library/references/editors.md) | Frame budgets, audio offsets and exchange checks |
| Verify a master | [Sound](skills/video-library/references/sound.md) · [Delivery](skills/video-library/references/delivery.md) | A decode check, technical measurements and a playback checklist |

For a film with an original shot, agree on its [usable frames and transition handles](skills/video-library/references/timeline.md#bring-in-a-rendered-shot) with [3D Library](https://github.com/burconsult/3D-Library). Keep the dialogue, captions and final cut on the same timeline. If the approved movie only needs to fit a web page, start with [Design Library](https://github.com/burconsult/Design-Library). Each skill works independently.

## Install

Use Python 3.10+ and Git on macOS or Linux. Clone the full repository so the installer can check the committed files and recognise earlier versions.

```sh
git clone https://github.com/burconsult/Video-Library.git &&
cd Video-Library &&
python3 -B tools/check.py &&
python3 -B tools/install.py
```

The installer copies the committed skill to `~/.codex/skills/video-library` or the skills folder in an absolute `CODEX_HOME`. It leaves the demo media, tests and source review in the repository. It preserves unfamiliar installations and local edits. To update, review the changes in your checkout and repeat the last two commands. For removal, move the installed folder outside the skills directory.

Start a new Codex conversation in any project. Select **Video Library** or use `$video-library` directly.

> Use $video-library to cut this interview to 30 seconds for a phone. Keep the speaker’s qualification in the second answer. Give me an editable cut list, selectable captions and the frames on either side of each cut.

> Use $video-library to change the title in our Remotion project. Check package versions first, keep the lockfile intact and compare a still at the same frame before and after.

## Try an edit

This example uses only media in the repository. It removes half a second in the middle of Signal and adds two selectable captions. Use a new output folder on every run.

```sh
video=skills/video-library/scripts/video.py
python3 "$video" doctor
python3 "$video" probe examples/signal.mp4
python3 "$video" plan examples/edit.json
python3 "$video" render examples/edit.json out/square-01
python3 "$video" verify out/square-01/edit.mp4 --plan examples/edit.json
```

Expect 105 frames, a 3.50-second square MP4, a UTF-8 SRT and a report. Compare frame 59 with frame 60 in the proofs. The counter jumps from 059 to 075. Switch captions on in a compatible player. Keep the report, movie and original plan together for hash checks.

### What runs locally

- Reading guides, checking the skill and inspecting direct Remotion dependencies need only Python's standard library.
- The local editor needs FFprobe and a recent FFmpeg with `scale` supporting `reset_sar`, libx264 and the chosen encoders. The tested build was 9.0.1. Burned captions also need Pillow and a local font. Selectable captions and SRT work without Pillow.
- The two motion templates use separate, optional project runtimes. The installer leaves Node packages, standalone skills, editors and project settings alone. Use the [Remotion inventory](skills/video-library/scripts/versions.py) before assuming a recent API is available.
- The editor handles straight cuts on ordinary SDR clips. Use a timeline editor for layered sound, dissolves, HDR or complex grades. Technical checks cannot decide whether a quote is fair or a crop is readable.

## Maintain the library

Run `python3 -B -m unittest discover -s tests -v` with the media tools available. [Validation notes](docs/test-results.md) distinguish local render tests from the smaller automation suite. Review [trust boundaries](SECURITY.md) and [contribution guidance](CONTRIBUTING.md) before adding upstream material.
