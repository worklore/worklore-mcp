# Answer

Added a `codex-sandboxed` lane to `run.sh` and documented it in the usage comments and `README.md`.

The new lane uses the exact same Codex invocation as `codex`, including its flags, timeout, prompt, and log/final-output paths. Like the `kimi` lane, it creates an empty scratch `HOME`, exports it for the agent, and runs the command through `sandbox-exec -D HOME="$REAL" -f sandbox/agent.sb`. The real home remains available only as the sandbox profile's `HOME` parameter, so the profile can deny reads and writes there. The scratch home is removed afterward while preserving the agent's exit code, and the existing metadata and answer checks run normally.

Verification: `bash -n run.sh` and `git diff --check` passed. A local stubbed end-to-end run passed and confirmed the Codex arguments, scratch `HOME`, final output, and answer extraction. An attempted run with the real `sandbox-exec` could not start because this environment returned `sandbox_apply: Operation not permitted`; therefore, live enforcement of the home read/write denials was not verified here.
