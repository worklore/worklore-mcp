# Codex sandboxed lane

- Added the `codex-sandboxed` lane to `run.sh`, using the same Codex command and output files as `codex`.
- The lane creates an empty scratch HOME, then runs Codex through `sandbox-exec` with `sandbox/agent.sb` and the real home passed as the profile's denied `HOME` parameter. Agent subprocesses therefore cannot read or write the real home. The scratch HOME is removed afterward and the agent exit code is preserved.
- Updated the lane usage comments and `README.md`.

Verification: `bash -n run.sh` and `git diff --check` pass. I also attempted an end-to-end run with a local Codex stub and a controlled home directory, but this environment refuses every `sandbox-exec` call with `sandbox_apply: Operation not permitted` (exit 71), so actual sandbox enforcement could not be exercised here. No external service was contacted.
