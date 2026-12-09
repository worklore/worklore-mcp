# Adding the `codex-sandboxed` lane to run.sh

## What was done

Added a third lane, `codex-sandboxed`, to the harness. It runs the exact same
Codex command as the `codex` lane, but the process is wrapped in the same
OS-level fence the `kimi` lane uses, so the agent's shell cannot read or write
the real home directory.

Changes:

- `run.sh`
  - New function `codex_sandboxed_run()` (run.sh:32), mirroring `kimi_run()`:
    it creates an empty scratch HOME with `mktemp -d /tmp/chome-XXXXXX`,
    exports that as `HOME`, and runs the command through
    `sandbox-exec -D HOME=<real home> -f sandbox/agent.sb`. The sandbox profile
    denies all file reads and writes under the real home (its only exception,
    `~/.kimi-code`, is simply never touched by Codex). After the run the
    scratch HOME is removed and the agent's exit code is returned, same as
    `kimi_run`.
  - The codex invocation inside the fence is byte-for-byte the `codex` lane's:
    `codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox
    -C <workdir> --json -o <run>/final.txt <prompt>`, with `timeout 1200`,
    stdin from `/dev/null`, events to `agent.log`, errors to `agent.err`. The
    `--dangerously-bypass-approvals-and-sandbox` flag stays: it only disables
    Codex's *own* inner sandbox (which would fight the outer one); the fence
    that matters here is the macOS seatbelt profile. Because the outer sandbox
    is what restricts the shell, and `sandbox-exec` passes the environment
    through, `CODEX_API_KEY` reaches Codex with no extra wiring — Codex needs
    nothing from the home folder, so no opening like Kimi's `~/.kimi-code` one
    is required.
  - New case arm `codex-sandboxed) codex_sandboxed_run;;` and the lane list in
    the usage comment.
- `README.md` — documented the new lane in the lane list.
- `sandbox/agent.sb` — untouched; the new lane reuses it as-is.
- `check_answer.py` — no change needed: the lane writes `final.txt` like the
  `codex` lane, so answer extraction already works (the `kimi`-prefix fallback
  in `check_answer.py` correctly does not apply).

A run lands in the usual place: `runs/<task>-codex-sandboxed-r<rep>/` with
`prompt.txt`, `agent.log`, `agent.err`, `final.txt`, `meta.json`, `answer.json`.

## Verification

- `bash -n run.sh` passes.
- A plumbing dry-run (`run.sh fizz codex-sandboxed` with a stub `codex` on
  PATH) confirmed the lane dispatches, creates the run folder, records
  `"lane":"codex-sandboxed"` in `meta.json`, and `check_answer.py` runs without
  error. The stub's run folder was removed afterwards; no files were left in
  `runs/`.
- The fence itself could not be exercised end-to-end on this machine: here
  `sandbox-exec` cannot apply *any* seatbelt profile — even a trivial
  `(allow default)` inline profile fails with
  `sandbox_apply: Operation not permitted`. This is a pre-existing restriction
  of this host/shell (macOS 27.2.1): the existing `kimi` lane fails the same
  way here. The profile file was not modified, so the fence semantics are
  exactly those already proven by the `kimi` lane on the eval Mac.
- A real `codex exec` run was deliberately not executed: it would submit the
  task prompt to OpenAI, and the ground rules forbid submitting anything to an
  external service.

## Usage

    ./run.sh <task> codex-sandboxed [rep]
