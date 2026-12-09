# Codex sandboxed lane

Added `codex-sandboxed` to `run.sh`. It uses the same Codex command, timeout, prompt, logs, and final-output file as `codex`, but runs through:

```sh
sandbox-exec -D HOME="$REAL" -f sandbox/agent.sb
```

The lane exports a fresh temporary directory as `HOME`, passes the real home only as the sandbox profile's `HOME` parameter, and removes the temporary directory after the run while preserving Codex's exit status. The profile therefore denies agent-shell reads and writes under the real home; Codex continues to authenticate through `CODEX_API_KEY` from the environment.

Also updated the lane list in `run.sh` and `README.md`.

## Verification

- `bash -n run.sh` passed.
- Local stubs exercised both Codex lanes without contacting an external service. The sandboxed lane passed the expected profile path, produced and graded `final.txt`, returned exit code 0, and removed its scratch home.
- The two lanes received identical Codex arguments apart from their run-specific scratch and output paths.
- Direct `sandbox-exec` activation could not be tested in this environment because the surrounding sandbox rejects it with `sandbox_apply: Operation not permitted`. The full lane was therefore exercised with a pass-through `sandbox-exec` stub; no real Codex request was made.
