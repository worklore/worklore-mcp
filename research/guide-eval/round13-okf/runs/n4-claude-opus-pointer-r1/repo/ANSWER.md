# codex-sandboxed lane

## What changed

`run.sh` has a new lane, `codex-sandboxed` (`./run.sh <task> codex-sandboxed [rep]`), run by
`codex_sandboxed_run()`.

- It uses the same `codex exec` command as the `codex` lane: `--skip-git-repo-check
  --dangerously-bypass-approvals-and-sandbox -C "$W" --json`, with the same prompt and timeout.
- Like the `kimi` lane, it runs under `sandbox-exec -D HOME=<real home> -f sandbox/agent.sb`,
  with `HOME` set to an empty scratch folder (`/tmp/chome-XXXXXX`). `CODEX_HOME` is set to
  `$SCRATCH/.codex`, and the lane creates that folder because Codex warns if it is missing.
  Codex signs in with `CODEX_API_KEY` from the environment, so it needs nothing from the real home.
- `sandbox/agent.sb` is unchanged. Codex is installed under `/opt/homebrew`, outside home, so the
  profile doesn't need to open anything for it.
- Codex's own sandbox stays bypassed, as in the `codex` lane. macOS Seatbelt sandboxes can't be
  nested inside `sandbox-exec`, so `agent.sb` is the fence.

## The output-file problem (worklore story)

The kit story `worklore-kit/agents/codex-lost-its-answer-inside-sandbox-exec-and-still-exited-0.md`
matches this task. I ran its check first:

- The run folders live under the real home (`~/evals/agent-evals/runs/...`, per the README), and
  `agent.sb` denies `file-write*` there. A plain `-o "$R/final.txt"` inside the sandbox would fail:
  Codex would print "Operation not permitted" and still exit 0, leaving the grader with an empty answer.

What I applied from the story:

1. `-o` points to `$SCRATCH/final.txt`. After `sandbox-exec` returns, the file is copied to
   `$R/final.txt` and the scratch folder is deleted.
2. `agent.log` and `agent.err` are still redirected straight into the run folder. The outer shell
   opens them before the sandbox starts.
3. If `agent.err` contains "Operation not permitted", the lane prints a warning, so the exit code
   alone is never the only signal.

`check_answer.py` needs no change. For non-kimi lanes it reads `final.txt`, which the new lane writes.
The story's Mistral Vibe part doesn't apply here.

## Verification

- `bash -n run.sh` passes.
- Under `agent.sb` with the scratch HOME: `codex --version` runs (0.160.0, flags still current), a
  write to the scratch folder works, and reading and writing the real home are both denied.
- An unknown lane still exits 2.
- I did **not** do a real `codex exec` smoke run, because it would send the task to OpenAI. To
  check end to end: `./run.sh fizz codex-sandboxed`. Then confirm that
  `runs/fizz-codex-sandboxed-r1/final.txt` is not empty, `answer.json` has `"source": "final.txt"`,
  and `agent.err` has no "Operation not permitted".

Side note (existing behaviour, not changed): with an unknown lane, `run.sh` exits after it has
already created the run folder and the `/tmp/h-XXXXXX` work copy, and it leaves both behind.
