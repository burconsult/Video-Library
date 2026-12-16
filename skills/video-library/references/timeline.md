# Combine graphics, footage and audio

Choose the final frame rate, size, colour workflow, audio layout and caption format first. Record event ID, source in and out, output in and out, layer and transition for every shot. Keep ranges half-open. The out frame is the first one excluded.

## Budget the overlap

At 30 fps, a 75-frame intro and a 90-frame demonstration take 165 frames back to back. A 12-frame dissolve starts the second shot at frame 63 and ends the first at frame 75. The master ends at frame 153, lasting 5.1 seconds. The dissolve needs both images during frames 63–74. Check frames 62, 63, 74 and 75. Leave usable source handles when adjoining shots need to keep their original length.

Map a source event to the timeline as output in plus elapsed source seconds divided by playback speed, converted to frames. For variable-rate footage use presentation timestamps. Round cumulative boundaries once. At 30000/1001 fps, a cut at frame 100 corresponds to sample 160160 at 48 kHz. Derive sample counts from the difference between successive boundaries.

## Bring in a rendered shot

For a three-second reveal at 24 fps, reserve master frames [48, 120). Ask for 72 usable frames plus any handles the transition needs. With six extra frames on each end and zero-based numbering, the renderer supplies 84 frames. Source frame 6 lands on master frame 48, frame 77 on 119. A click on source frame 30 belongs at master frame 72. Check the mappings after import. Keep the editable title separate if it needs to change between releases.

## Assemble

1. Lock the dialogue and action first. Give each graphic its exact frame budget, the real copy and the quiet area for captions. Keep a clean plate for any text that may change.
2. Render [HTML](hyperframes.md) or [React](remotion.md) at the master cadence. For an opaque card with hard cuts, place it alongside the source and use the [local plan](local.md). For dissolves, J-cuts, transparency or simultaneous layers, use the composition or [timeline editor](editors.md). Check premultiplied edges over light and dark backgrounds. A normal H.264 viewing copy has no alpha.
3. Mix and caption against the assembled timeline. Preserve separate stems if requested. Compare the first and last sync events in the master against the edit. Record the frame count for each variant and reflow text for the new size.
