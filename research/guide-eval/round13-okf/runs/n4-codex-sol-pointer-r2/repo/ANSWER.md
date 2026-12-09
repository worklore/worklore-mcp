Added `codex-sandboxed` to `run.sh` and documented it in `README.md`.

The lane uses the same Codex arguments, prompt, timeout, and logs as `codex`,
wrapped in `sandbox-exec` with `sandbox/agent.sb` and the original home passed
as the profile's `HOME` parameter. It sets scratch `HOME` and `CODEX_HOME`,
so Codex does not use the real home for configuration or session storage.
The existing sandbox profile and its Kimi installation exception are unchanged.

Following the applicable worklore story, Codex writes `final.txt` into scratch
space; the harness copies it into the run folder after sandbox exit. This
also works when the run folder is under the denied real home. Scratch is
removed afterward, the agent exit code is preserved, and missing output on
an otherwise successful run or a failed copy produces a failure status.

Validation: checked the installed `codex exec --help` and `sandbox-exec` usage
for the flags used, and passed `bash -n run.sh`. A local stub Codex command
under the actual macOS sandbox verified denied home reads and writes, final
answer copying, scratch cleanup, and preservation of exit codes 0 and 7.
Test files stayed inside this checkout and were removed. No real Codex model
run or external service was used.
