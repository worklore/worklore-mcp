# What changed

- Added the `codex-sandboxed` lane to `run.sh`. It runs the same Codex command and arguments as `codex`, but with an empty scratch `HOME` and under `sandbox-exec -D HOME="$REAL" -f sandbox/agent.sb`, matching the Kimi lane's sandbox setup.
- Codex writes `-o` to the allowed scratch workspace rather than directly to the run folder, which may be under the denied real home. After `sandbox-exec` returns, the lane copies that file to `runs/<...>/final.txt` so `check_answer.py` can grade it, then removes the scratch home while preserving Codex's exit code.
- Added the lane to the usage comments and documented it in `README.md`.

# Verification

- `bash -n run.sh` passed.
- A local, no-network end-to-end test with Codex and sandbox launcher stand-ins passed for both `codex` and `codex-sandboxed`: the Codex arguments matched apart from the expected workspace/output paths, the sandbox lane received the correct profile and real-home parameter, the scratch home was writable and cleaned up, and both runs produced a graded non-empty `final.txt`.
- A real `sandbox-exec` smoke test could not run on this host: even `sandbox-exec ... /bin/echo` fails with `sandbox-exec: sandbox_apply: Operation not permitted`. Therefore actual OS enforcement was not dynamically verified here. No external Codex run or other external service was used.
