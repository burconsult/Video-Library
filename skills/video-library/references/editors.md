# Continue an existing timeline

Open the project only when it belongs to the task and is trusted. Check for missing media, effects, fonts, proxy state and an unsaved timeline. Record the active sequence, timebase, source timecodes, locked tracks, linked clips and selection. Preserve unrelated edits. Use a duplicate sequence or a new project version for a substantial recut.

## FilmCraft when connected

- Discover available tools at runtime. Use doc_inspect to confirm the active project and sequence. Read command_list for enabled actions and parameter units. A time in seconds and a time in frames are different inputs.
- Check the intended target and adjacent clips first. Use command_run for a small reversible edit. Inspect duration, linked audio and sequence state again. If batching, use command_batch with stop_on_error enabled. Each step can have its own undo entry. After a failure inspect completed steps before retrying.
- Use render_preview just before and after the change. A preview frame does not establish sync or export quality. Play the revised range and verify the exported file. Leave unrelated projects and the user's global settings alone.

## Exchange and recovery

If the editor is unavailable, supply a shot table with reel ID, source timecode, record timecode, frame rate, track, handles, speed and transition. Include the project or interchange file where supported. Test a small OpenTimelineIO, XML or EDL round trip in the intended editor. Check fractional rates, drop-frame numbering and audio offsets. Treat retimes, nested compositions, effects and fonts as potential translation losses.

Send a viewing copy alongside editable work. Identify any baked layers and keep the source project and original media paths available to the owner. Reopen a copy from the handoff folder and check for missing links.
