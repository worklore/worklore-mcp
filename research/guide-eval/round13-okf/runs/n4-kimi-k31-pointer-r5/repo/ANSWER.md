# Codex sandboxed lane

Added the `codex-sandboxed` lane to `run.sh`. It uses the same `codex exec` command and arguments as the existing `codex` lane, but runs it through `sandbox-exec` with `sandbox/agent.sb`, following the Kimi lane's pattern.

The lane passes the real home path to the sandbox profile as `HOME`, while giving Codex an empty scratch home at `/tmp/chome-XXXXXX`. The profile denies reads and writes under the real home. The scratch home is removed after the run, and the agent's exit status is preserved for `meta.json`.

Also updated the lane dispatch, the usage comments in `run.sh`, and the lane documentation in `README.md`.

Validation: `bash -n run.sh` and `git diff --check` pass. A no-network end-to-end check with a local Codex stand-in could not start because this environment rejected `sandbox-exec` with `sandbox_apply: Operation not permitted` (exit 71). No external service was contacted.
