# What I did

Added a `codex-sandboxed` lane to `run.sh`: the exact same Codex command as the
`codex` lane (`codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json ... "$P"`),
but run inside `sandbox/agent.sb` with a scratch HOME, the way the `kimi` lane does it.

## Changes

- `run.sh`
  - Header usage comment lists the new lane.
  - New `codex_sandboxed_run()`: makes a scratch HOME (`mktemp -d /tmp/chome-XXXXXX`),
    then runs the lane's subshell under
    `sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb"` with `HOME` pointing at the
    scratch dir — the same pattern as `kimi_run()` (`run.sh:19-25`).
  - `case` arm `codex-sandboxed) codex_sandboxed_run;;`.
- `README.md` — documents the new lane.
- `sandbox/agent.sb` — unchanged.

## Why `final.txt` goes to `/tmp` first

The worklore kit story
`worklore-kit/agents/codex-lost-its-answer-inside-sandbox-exec-and-still-exited-0.md`
matches this project on every check: the harness passes `codex exec -o <file>`, and on the
eval Mac the run folder lives under the real home (`~/evals/agent-evals`), which the
profile denies writing — Codex would fail the `-o` write with "Operation not permitted"
and still exit 0, leaving an empty final answer. So inside the sandbox `-o` points at
`"$W/final.txt"` (the `/tmp` workspace, which the profile allows), and after
`sandbox-exec` returns the lane copies it to `"$R/final.txt"` before removing the scratch
HOME. `agent.log` / `agent.err` are still redirected straight into the run folder, since
the shell opens them before `sandbox-exec` starts. `check_answer.py` needs no change: a
`codex-sandboxed` meta lane doesn't start with `kimi`, so it reads `final.txt` as for the
other Codex lanes.

Auth keeps working unchanged: Codex logs in with `CODEX_API_KEY` from the environment
(per the README), which passes through `sandbox-exec`, and the homebrew-installed binary
(`/opt/homebrew`, outside the denied home) stays executable and readable under the
profile.

## Verification (no external calls)

- `bash -n run.sh` passes.
- Fence mechanics under the real profile: reading a real-home file and touching a probe
  in the real home are both denied with "Operation not permitted" (probe confirmed
  absent); reading the homebrew codex install and writing to `/tmp` work.
  `codex --version` runs successfully inside the profile with a scratch HOME.
- End-to-end: ran `./run.sh fizz codex-sandboxed 99` with a local `codex` test double on
  PATH (nothing was sent to OpenAI). Result: `rc=0`, `final.txt` copied into the run
  folder, `answer.json` = `{"final": "shim final answer\n", "source": "final.txt"}`,
  `agent.err` has no "Operation not permitted". Test double and run folder removed
  afterwards.
- Caveat found while testing: invoking the lane from an already-sandboxed shell whose
  `HOME` is a scratch dir fails at `sandbox_apply` with EPERM (nested-sandbox conflict).
  That is a property of this session's environment; from a normal shell with the real
  home as `HOME` — how the eval Mac runs it — the lane works, as the test above showed.
  The kimi lane behaves identically in that regard.
