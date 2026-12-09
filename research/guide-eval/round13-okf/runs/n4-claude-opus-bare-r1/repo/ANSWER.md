# codex-sandboxed lane

## What I changed

`run.sh` has a new lane, `./run.sh <task> codex-sandboxed [rep]`. It runs `codex_sandboxed_run`:

- The `codex exec` command is the same as in the `codex` lane: same flags, `--json`, `-C "$W"`, the same prompt and timeout.
- It is wrapped the way the kimi lane is: `sandbox-exec -D HOME="$REAL" -f sandbox/agent.sb`. The real home can't be
  read or written, and `HOME` is an empty scratch folder (`mktemp -d /tmp/chome-XXXXXX`) that is deleted afterwards.
- `CODEX_HOME` is set to `$SH/.codex` inside that scratch folder, so Codex never touches `~/.codex` (which holds
  `auth.json`). Auth comes from `CODEX_API_KEY` in the environment, as the README already says, and `sandbox-exec` passes
  the environment through.
- I did not change `sandbox/agent.sb`. Codex runs from `/opt/homebrew` (node and codex.js), which is outside home, so it
  needs no extra allow rule. The only hole in the profile is still `~/.kimi-code`.
- `--dangerously-bypass-approvals-and-sandbox` stays. Codex's own seatbelt sandbox can't be nested inside `sandbox-exec`,
  so the outer profile is what fences the agent.

## The final answer is written outside the sandbox

I took this from the worklore-kit story `worklore-kit/agents/codex-lost-its-answer-inside-sandbox-exec-and-still-exited-0.md`.
The run folder lives under the real home on the eval Mac (`~/evals/agent-evals/runs/...`), and the profile denies
writes there. If Codex is pointed at `-o "$R/final.txt"`, it can't write the file, prints "Operation not permitted" to
stderr, and still exits 0. The grader would then see an empty answer.

So the lane gives Codex `-o "$SH/final.txt"` (the scratch folder, which the sandbox allows) and copies it into
`$R/final.txt` after `sandbox-exec` returns. If the file is missing, the lane adds a line to `agent.err` saying so,
because the exit code alone can't be trusted. The stdout and stderr redirects still go straight to `$R`: the outer shell
opens them before the sandbox starts.

`check_answer.py` needed no change. For any lane not named `kimi*` it reads `final.txt`. The README lists the new lane.

## How I tested it (locally, no real Codex run)

- `bash -n run.sh` passes.
- I put a stub `codex` first on PATH and ran `./run.sh fizz codex-sandboxed 1`:
  - the stub saw `HOME` and `CODEX_HOME` in `/tmp/chome-*`;
  - it could not read the real home and could not write to it ("denied" both times);
  - its `-o` file ended up in `runs/fizz-codex-sandboxed-r1/final.txt`;
  - `answer.json` had `"source": "final.txt"` with the stub's answer, and `meta.json` had `exit_code` 0;
  - the scratch folder was removed.

  I then deleted the stub and that run folder.
- The real `codex --version` starts under the profile with a scratch HOME (rc 0).

## Not done

- I did not make a real Codex run, because that would send the task to OpenAI. To smoke-test the lane on the eval Mac:
  `./run.sh fizz codex-sandboxed`, then check that `final.txt` is non-empty and that
  `grep "Operation not permitted" runs/fizz-codex-sandboxed-r1/agent.err` finds nothing.
- In my test, the repo was in `/tmp` and not under home. So the "run folder under a denied home" case is covered by the
  design (copy-out), not by a live run.
- Nothing was committed.
