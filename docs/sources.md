# What went into Video Library

Reviewed 16 December 2026. The selection favours an editable result, reproducible timing, local control and a way to check the finished file. Social reach and changing star counts were excluded from scoring. These are source snapshots for review. The installed skill contains original guides, scripts and starter projects. It loads no third-party instructions at runtime.

## Primary workflows

| Source reviewed | Use in this library | Limits and decision |
| --- | --- | --- |
| [kajisho5 / ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill/blob/041d3f3a8ef97c76a248ea68db72eff2271f3cf9/README.md#L221-L231) | [Local editing](../skills/video-library/references/local.md) takes the idea of inspecting input, validating an edit and checking the output. | The reviewed registry has 41 distinct operations plus a crop alias. Its [MCP default](https://github.com/kajisho5/ffmpeg-skill/blob/041d3f3a8ef97c76a248ea68db72eff2271f3cf9/mcp/server.py#L218-L229) is narrower. Our six-command helper uses a strict edit plan and calls the local binaries directly. |
| [HeyGen / HyperFrames](https://github.com/heygen-com/hyperframes/blob/82582ad196179a5fc0fd9d0d3ef0a7b6ac213b99/skills/hyperframes/SKILL.md#L6-L59) | [HTML graphics](../skills/video-library/references/hyperframes.md) for a card with a seekable timeline and editable variables. | Tested CLI 0.10.46 separately. Excluded automatic previews, account checks, persistent preferences, prompt telemetry and promotion from the skill. The optional CLI has its own settings. |
| [Remotion skills 4.0.550](https://github.com/remotion-dev/skills/tree/5aa7ec5dea3e3f8dcb97345393b05a4f43648e1a/skills) | [React templates](../skills/video-library/references/remotion.md) and [existing project checks](../skills/video-library/references/compatibility.md) for data, captions and version-sensitive edits. | Tested one original composition on two exact releases. Kept project upgrades separate. Review [licensing](https://www.remotion.dev/license) and [telemetry](https://www.remotion.dev/docs/telemetry) for each deployment. |
| [iamaanahmad / agents-video-editing-skills](https://github.com/iamaanahmad/agents-video-editing-skills/blob/46b6dc3e4f8a5e2104d18ac13190d0d8a2fea932/scripts/install.py#L108-L122) | A single [catalog](../skills/video-library/catalog.md) routes to small guides. | Its installer can replace existing destinations and [write project instructions](https://github.com/iamaanahmad/agents-video-editing-skills/blob/46b6dc3e4f8a5e2104d18ac13190d0d8a2fea932/scripts/install.py#L199-L213). Kept our own snapshot installer. |
| [kmilo93sd / agent-video-editor](https://github.com/kmilo93sd/agent-video-editor/blob/8e32c0aff64c445ef1e2b87bc04408a34d68c973/skills/editing-videos/SKILL.md#L24-L51) | [Pacing](../skills/video-library/references/editorial.md), coverage and continuity with a worked J-cut and L-cut. | Excluded [automatic remote skill refresh](https://github.com/kmilo93sd/agent-video-editor/blob/8e32c0aff64c445ef1e2b87bc04408a34d68c973/skills/editing-videos/recipes/narrated-screen-tutorial/hyperframes-generator.md#L25-L38). |

## Reference and specialist projects

| Project | Useful idea | Reason for keeping it optional |
| --- | --- | --- |
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage/blob/5e978c76d30dd8f209f27ef332be02099ec2807e/skills/meta/video-reference-analyst.md#L5-L78) | Separate a reference, the source media and an intended deliverable. | The [shot map](../skills/video-library/references/reference.md) works without a generation pipeline. Movement alone cannot establish how the clip was made. |
| [rea-video](https://github.com/JuneYaooo/rea-video/blob/172c32da3a325fd6b3d21f579c20cab6e6bb007e/skills/rea-video/SKILL.md#L138) | Inspect layers and timing before drafting. | Check draft timelines for reference placeholders before exporting. |
| [ReelMimic](https://github.com/edenfunf/reelmimic/blob/0c3bfa108fbd1eb096756d7e863c85240aec08fa/app/server/agents/index.ts#L88-L95) | Compare the lengths and functions of shots. | The reviewed agent launcher can run with full access and approvals disabled. No launcher integration. |
| [Popost](https://github.com/PopostAI/popost/blob/19084d4cbdc15990e38b21531cfdbf4cca509460/skills/popost/SKILL.md#L32-L44) | Expose a few editable fields per template. | Background updates, services and commercial terms require a separate decision. |
| [OpenMotion](https://github.com/nexu-io/openmotion/blob/77490055247ea9da97e675603e7ab4223aaab595/skills/openmotion/SKILL.md#L17-L43) | Hand off a project that someone can continue editing. | Excluded remote instructions, hosted tools and file transfers. |
| [fframes](https://github.com/dmtrKovalenko/fframes/blob/7182563714adf1390bb7a23a34c714c3c6509b94/skills/fframes-video/SKILL.md#L80-L115) | Explicit frame indices for precise sequences. | A Rust toolchain and remote shell bootstrap add dependencies to an already covered task. |

## Remotion migration decision

The prior local skill is an unversioned entry with 28 rule documents. Its advice on sequences, captions, media and measurement remains useful. The [reviewed entry](https://github.com/remotion-dev/skills/blob/5aa7ec5dea3e3f8dcb97345393b05a4f43648e1a/skills/remotion-best-practices/SKILL.md) routes into a collection of 14 entry points, including itself. Copying just the new entry would leave it without the rest of its reference tree.

Video Library incorporates the editing-relevant guidance with a project inventory and a working template. It leaves old skills and project lockfiles alone. For other specialties, see the pinned collection above or [official skill documentation](https://www.remotion.dev/docs/agents/skills). In particular, check [media component support](https://www.remotion.dev/docs/media/video) before adding a dependency. See [render evidence](test-results.md).

## Review limits

Selected guides, install paths and relevant implementation files received a static review for instruction overrides, credential access, implicit network traffic, updates and writes outside a project. These findings describe behaviours that matter for this workflow. They do not certify whole repositories, transitive dependencies or later versions. Examples used separately staged rendering tools and original media. Review the [security notes](../SECURITY.md) before adding another source.

The local editor follows [FFprobe stream inspection](https://ffmpeg.org/ffprobe.html) and [FFmpeg filter semantics](https://ffmpeg.org/ffmpeg-filters.html). The installer bundles no upstream skill package, server, font, JavaScript dependency, browser or multimedia binary.
