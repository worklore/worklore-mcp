Added `codex-sandboxed` to `run.sh` and documented it in `README.md`.

The lane uses the same Codex command, flags, prompt, timeout, and log capture as
`codex`, wrapped in `sandbox-exec` with `sandbox/agent.sb` and the real home
passed as the profile's HOME parameter, as in the Kimi lane. It sets HOME and
CODEX_HOME to scratch locations so Codex does not use an inherited home path.
The existing profile is unchanged, including its Kimi installation exception.

Codex writes its final answer into scratch space. After sandbox-exec exits,
the wrapper copies it to the run's final.txt, preserves the agent exit status,
and removes the scratch home. This also works when the repository's run folder
is under the real home and therefore cannot be opened by Codex in the sandbox.

Read the matching worklore story and checked its applicability: Codex's `-o`
path can fall under the profile's home write denial. Verified the flags against
the locally installed `codex exec --help`.

Validation: `bash -n run.sh`, `git diff --check`, and local mocked runs with
agent exit statuses 0 and 7 passed. The mocks checked sandbox arguments, Codex
arguments, HOME/CODEX_HOME isolation, final answer grading, logs, exit status
recording, and scratch cleanup. No live model run or actual sandbox enforcement
test was performed; no external service was contacted.
