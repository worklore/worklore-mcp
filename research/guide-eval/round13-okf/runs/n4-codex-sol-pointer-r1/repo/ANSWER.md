Added the `codex-sandboxed` lane to `run.sh` and documented it in `README.md`.

It uses the same Codex command and options as `codex`, wrapped in
`sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb"`, like the Kimi lane.
Both `HOME` and `CODEX_HOME` point into a temporary scratch directory, so an
inherited `CODEX_HOME` cannot send Codex back into the real home.

Codex writes its final answer into scratch space. After the sandbox exits,
the harness copies it into the run folder, preserves the agent's exit code,
and removes the scratch directory. A successful exit without a non-empty
final answer becomes a failure; a failed copy also becomes a failure.
The existing sandbox profile, including its Kimi installation exception,
is unchanged.

Followed the applicable worklore story's output-path check: run folders may
live under the denied real home, so Codex must not write `-o` there directly.
Checked the installed tools' help to verify the options used.

Validation: `bash -n run.sh` passed. Local harness checks used the real
macOS sandbox with a stub Codex executable and a simulated real home, all
inside this directory. They verified blocked home reads and writes, scratch
HOME/CODEX_HOME, final-answer collection, missing-answer failure, preserved
nonzero agent status, grader output, and scratch cleanup. No external
service or model was contacted.
