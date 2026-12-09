# Codex sandboxed lane

Added the `codex-sandboxed` lane to `run.sh`. It runs the same `codex exec` command and arguments as the existing `codex` lane, but wraps the command with `sandbox-exec` using `sandbox/agent.sb`. Like the `kimi` lane, it passes the real home as the profile's `HOME` parameter, gives Codex a fresh empty scratch HOME, removes that scratch directory afterward, and preserves the command's exit code.

Updated the lane usage comments in `run.sh` and the lane list in `README.md`.

## Verification

- `bash -n run.sh` passed.
- A local end-to-end harness run with stubs for `codex`, `timeout`, and `sandbox-exec` exited successfully. It confirmed selection of `sandbox/agent.sb`, use of a scratch HOME, the unchanged Codex arguments, and collection of `final.txt` into `answer.json`.
- A real sandbox probe (`sandbox-exec ... /usr/bin/true`) failed with `sandbox_apply: Operation not permitted` on this host. Therefore actual OS sandbox enforcement and a live Codex run could not be verified here. No external service was contacted.
