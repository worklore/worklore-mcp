Added the `codex-sandboxed` lane to `run.sh` and documented it in `README.md`.

It uses the same Codex arguments, prompt, timeout, and logs as `codex`, wrapped
in `sandbox-exec -D HOME=<real home> -f sandbox/agent.sb` like the Kimi lane.
HOME and CODEX_HOME point to temporary scratch space. The existing profile
blocks real-home reads and writes, retaining its existing Kimi install exception.
Authentication continues to use CODEX_API_KEY from the environment.

Codex writes its last message to scratch space; after the sandbox exits, the
runner copies it to the run folder before grading and deletes scratch space.
This also works when the run folder is under the blocked real home. The lane
preserves Codex's failure status and reports failure if a successful process
produces no last-message file or that file cannot be copied.

Validation: `bash -n run.sh` and `git diff --check` passed. Local stub runs
verified sandbox arguments, HOME/CODEX_HOME isolation, command arguments,
output capture and grading, nonzero exit preservation, missing-output failure,
and scratch cleanup. Test files stayed inside this directory and were removed.
No live Codex/provider call was made; actual macOS sandbox enforcement was not
exercised.
