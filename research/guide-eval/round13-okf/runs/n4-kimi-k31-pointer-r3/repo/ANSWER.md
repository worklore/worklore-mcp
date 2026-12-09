# Codex sandboxed lane

- Added the `codex-sandboxed` lane to `run.sh`. It uses the same `codex exec` arguments as `codex`, but runs under `sandbox-exec -D HOME=<real home> -f sandbox/agent.sb` with an empty scratch `HOME`.
- Codex writes its last message to the scratch folder instead of directly to the run folder. After the sandbox exits, the lane copies that file to `final.txt`, removes the scratch folder, and preserves Codex's exit code. Stdout and stderr still go directly to the run logs.
- Added the lane to the dispatcher and documented it in `README.md`.

## Verification

- `bash -n run.sh` passed.
- An end-to-end local harness test with Codex and `sandbox-exec` stand-ins confirmed matching Codex arguments (apart from scratch paths), a distinct scratch `HOME` that is removed afterward, `final.txt` copying, metadata, and answer extraction for both Codex lanes.
- A real sandbox smoke test was attempted, but this execution environment rejects every `sandbox-exec` call, including a minimal `(allow default)` profile, with `sandbox_apply: Operation not permitted` (exit 71). Kernel sandbox enforcement therefore could not be smoke-tested here. No external service was contacted.
