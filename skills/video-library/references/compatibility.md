# Existing Remotion projects

The [Remotion skills collection](https://github.com/remotion-dev/skills/tree/5aa7ec5dea3e3f8dcb97345393b05a4f43648e1a/skills) at 4.0.550 separates creation, markup, rendering, captions, multimedia, Studio, upgrades and other specialties. Older installations may expose a single skill with a rules directory. The installed package APIs decide what a project can run. Skill age alone is not a reason to upgrade a project.

1. Inspect package.json, the workspace manager and lockfile, then installed versions if present. Keep the distinction between a declared range, the resolved package and the copy actually loaded. Inspect scripts and config before executing unfamiliar code. The [inventory helper](../scripts/versions.py) reads local JSON without running package scripts.
2. Match remotion and the @remotion packages used by this composition to the same exact release. Confirm what the existing component imports. An older project may have no @remotion/media dependency even when an old skill suggests it. The [starter](../assets/remotion/index.tsx) only imports React and remotion.
3. For a title or cut revision, preserve the current toolchain. If asked to upgrade, retain a baseline render and use a separate working copy. Review package, config, skill and lockfile differences. Exercise fonts, audio, captions, media decoding and any dynamic metadata before replacing a production workflow.
4. For a new renderer capability, verify it in the appropriate [official documentation](https://www.remotion.dev/docs/) and the installed package. Render a minimal example. Inspect the first, middle and last frames on the target backend. Check video and programme audio duration independently.

Example check from the skill folder:

```sh
python3 scripts/versions.py "/path/to/project"
```

A 4.0.409 project with a newer reference guide can still render a frame-driven component. If the next edit needs a recent API, identify that specific dependency and its minimum release first. The bundled notes apply to the reviewed snapshot. They do not silently refresh, override repository-level guidance or modify an existing standalone Remotion skill.
