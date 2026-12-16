# Check the file the viewer will receive

Write down the actual delivery requirements. For a short SDR review copy, H.264 with square pixels, yuv420p and 48 kHz stereo AAC is a reasonable starting point. A client's broadcast specification, grade master, multichannel mix, alpha channel or HDR transfer requires its own path. Preserve the original colour metadata and review the conversion on an appropriate display.

## Verify in three passes

1. **File.** Use [verify](local.md) on the saved movie. For a local plan, pass the original plan and keep its sources available. Compare dimensions, sample aspect, rotation, frame count, cadence, duration, stream count and codec. With no plan, the helper reports metadata and checks decoding only. For variable cadence inspect timestamps. Compare audio onset and a late sync point as well as duration.
2. **Picture and text.** Watch the actual export at the intended size. Inspect the first and last frames, both sides of each join, title extremes and caption changes. Compare faces, shadows and highlights to the source. Check mobile controls, masking, names, numbers and reading time. Turn selectable captions on and off. Reimport the sidecar in the destination player.
3. **Sound and meaning.** Listen through once. Check dialogue against the approved words, sync at each obvious impact, abrupt ambience changes, missing channels and the tail of the mix. Measure loudness against any specified target. [Sound checks](sound.md) cover a worked example.

For a first audio stream, this local measurement prints input loudness and true peak in the filter summary. Ignore the simulated output values.

```sh
ffmpeg -nostdin -hide_banner -i review.mp4 -map 0:a:0 -af loudnorm=print_format=json -f null -
```

## Package the result

Keep each approved version in its own folder. Provide the movie, requested captions, editable timeline or plan, linked asset inventory and relevant measurements. Note any source substitutions or checks that need a human ear, device or decoder. Distinguish a preview from a verified export. Check for private data in filenames, metadata, captions, frame proofs and project links before sharing.
