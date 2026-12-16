# Local footage editing

The [local helper](../scripts/video.py) uses Python 3.10+, FFprobe and FFmpeg. Set the variable to the actual installed script or use the copy in the checkout. Run from the working directory holding the plan.

```sh
video="${CODEX_HOME:-$HOME/.codex}/skills/video-library/scripts/video.py"
python3 "$video" doctor
python3 "$video" probe "interview.mov"
python3 "$video" analyse "interview.mov"
python3 "$video" plan edit.json
python3 "$video" render edit.json proof-01
python3 "$video" verify proof-01/edit.mp4 --plan edit.json
```

Probe all assets. Compare display rotation, pixel aspect, video rates, duration, sample rate, channel count, offsets and stream choices. Different reported rates are a clue to variable timing. Check actual timestamps when sync is critical. Analysis flags candidate dark frames and quiet intervals and reports mean and peak sample levels. It never decides cuts or measures integrated programme loudness.

## Example edit.json

```json
{
  "width": 1080, "height": 1920, "fps": 30,
  "audio": "keep",
  "clips": [
    {"source": "interview.mov", "start": 4.2, "frames": 84, "fit": "cover", "x": 0.32},
    {"source": "demo.mp4", "start": 1, "frames": 66, "fit": "contain", "gain_db": -2}
  ],
  "caption_mode": "soft",
  "captions": [{"from": 9, "to": 75, "text": "Choose the second tab."}]
}
```

The first clip takes 2.8 seconds of interview starting at 4.2 seconds. The second begins on output frame 84. The result lasts five seconds. Cues use **output frames** with exclusive ends. Keep the source files in or below the plan directory. Use accurate source-relative seconds, integer frames, and an integer rate or a rational string such as `"30000/1001"`. The helper accepts 1–64 cuts.

- **Fit.** The default `contain` protects the whole picture and pads with black. For `cover`, x and y specify fractions of the excess width and height to remove at left and top. The default is 0.5. Check moving faces at the end of the shot.
- **Audio.** The default keeps one soundtrack. Silent clips get matching silence if any input has audio. All-silent inputs yield no audio track. Set `audio` to `mute` to deliberately omit sound. Gain applies per clip.
- **Captions.** All cues generate UTF-8 SRT. Default `sidecar` leaves text separate. Use `soft` for a selectable MP4 subtitle stream or `burn` for visible text. Burn uses Pillow, up to 60 short cues and a font file selected with `--font "/path/to/font.ttf"`. Rebreak long lines and check language coverage. The render fails on oversized plates. It cannot tell whether an important label is obscured.
- **Output.** Choose a new directory. Find edit.mp4, report.json, frames/ and edit.srt when cues exist. Wait for a successful exit. Review the report, join frames and the movie. The helper checks dimensions, cadence, frame count, stream properties and full picture and sound decode. The helper compares the sidecar and extracted soft track to the planned text and timing. Keep the original output names and report together. Rechecking edit.mp4 with its plan compares the movie and plan SHA-256 hashes to the saved report. Even whitespace edits change the plan hash. Without that report, technical checks cannot establish which source ranges were used. Hashes detect changes and do not authenticate media or judge the edit. A plan check alone never proves a render.

## Boundaries

Use ordinary, trusted local MP4, MOV, M4V, MKV, WebM or AVI clips with one SDR picture and a chosen soundtrack. Audio-only MP3, WAV and M4A can be probed and analysed. Rendering needs FFmpeg scale with reset_sar, libx264 and any selected audio or subtitle encoder. The result is a square-pixel, constant-rate H.264 viewing copy with optional stereo 48 kHz AAC. A one-frame hold may fill a final cadence gap. Use the target editor or an explicit specialist workflow for interlaced or HDR media, multiple soundtrack mixes, transparency, long projects, subframe edits, crossfades and archival masters. Keep private media, captions and work outputs out of the installed skill.
