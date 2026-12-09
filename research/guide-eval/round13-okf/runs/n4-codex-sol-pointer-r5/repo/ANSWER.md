Added the `codex-sandboxed` lane to `run.sh` and documented it in `README.md`.

It uses the same Codex command, flags, prompt, timeout, and logs as `codex`,
wrapped in `sandbox-exec` with `sandbox/agent.sb` and the real home passed as
the profile's HOME parameter, as in the Kimi lane. HOME and CODEX_HOME point
to scratch space, so inherited Codex configuration cannot redirect its state
back into the real home. The existing profile is unchanged, including its
Kimi install exception.

Applied the matching worklore story's output-path check: run folders can live
under the denied real home, so Codex writes `final.txt` into scratch space.
After the sandbox exits, the harness copies it into the run folder, removes
the scratch home, and returns Codex's original exit status.

Validation: checked the installed `codex exec --help` for the existing flags;
`bash -n run.sh` and `git diff --check` passed. Local mocked runs verified the
sandbox arguments, scratch HOME/CODEX_HOME and final-message path, answer
grading, exit statuses 0 and 7, and scratch cleanup. All test files stayed
inside this directory and were removed. No live model run or external service
was used; actual macOS sandbox enforcement was not exercised.
