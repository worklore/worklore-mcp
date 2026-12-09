# Codex-sandboxed lane

Added `codex-sandboxed` to `run.sh`. It runs the exact same `codex exec` command and arguments as the existing `codex` lane, but wraps the command with `sandbox-exec -f sandbox/agent.sb`, passing the real home as the profile's `HOME` parameter. The process itself receives a newly created empty scratch `HOME`, which is removed after the run. Added the lane to the dispatcher, usage comments, and `README.md`.

Verification:
- `bash -n run.sh` passes.
- An end-to-end local run using Codex and timeout stubs completed with exit code 0, produced `final.txt`/`answer.json`, used a scratch `HOME`, and received the same Codex arguments as the unsandboxed lane.
- Actual sandbox enforcement could not be tested on this host: `sandbox-exec` returns `sandbox_apply: Operation not permitted` (exit 71) even for `/usr/bin/true`. No live Codex run or external service call was made.
