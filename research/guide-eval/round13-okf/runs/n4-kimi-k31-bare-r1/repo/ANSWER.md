# Codex sandboxed lane

Added `codex-sandboxed` to `run.sh`. It uses the same Codex command, arguments, prompt, logging, and `final.txt` output as the existing `codex` lane, but wraps the command with `sandbox-exec -f sandbox/agent.sb` and passes the real home through `-D HOME=...`, matching the Kimi lane.

The new lane gives Codex an empty temporary `HOME` and removes it after the run, preserving the command's exit code. I also added the lane to the dispatcher and documented it in `run.sh`'s usage comments and `README.md`.

Validation: `bash -n run.sh` passed. A local fake-Codex run verified dispatch, Codex arguments, scratch-home cleanup, exit-code handling, and final-answer capture without contacting an external service. Actual `sandbox-exec` enforcement could not be exercised in this environment: macOS returns `sandbox_apply: Operation not permitted` even for a trivial allow-all profile.
