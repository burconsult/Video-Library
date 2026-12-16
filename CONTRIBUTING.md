# Contributing

Start with an editing task the library cannot yet complete. Prefer an example and a measurable check in an existing guide. Add a new route to [the catalog](skills/video-library/catalog.md) only when the decision is distinct. Keep the main entry short and link resources with paths relative to the installed skill.

For an upstream idea, record a pinned source and scope in [the review](docs/sources.md). Check licensing before copying material. Inspect installers, remote prompts, updates, credential access, telemetry, uploads, overwrite behaviour and dependency execution. Use original examples and synthetic footage.

Run the offline structure check and the test suite in [the verification record](docs/test-results.md). For renderer changes, produce a short export, record exact versions, check the boundary frames, listen to sound and note anything untested. Include regression tests for discovered failures. Keep work files out of the skill directory.

Review the staged diff and commit all skill changes together. The installer reads the committed snapshot. Test upgrades with a temporary absolute CODEX_HOME before replacing a shared installation.
