# codex-sandboxed lane

## What I changed

**run.sh**: new lane `codex-sandboxed` (`./run.sh <task> codex-sandboxed [rep]`), run by `codex_sandboxed_run`.
It runs the same `codex exec` command as the `codex` lane, set up like the kimi lane:

- it runs under `sandbox-exec -D HOME=<real home> -f sandbox/agent.sb`;
- HOME is an empty scratch dir (`/tmp/chome-XXXXXX`), deleted afterwards. That means Codex's `~/.codex` is the
  scratch one. Codex logs in with `CODEX_API_KEY` from the environment, so it needs nothing from the real home;
- `--dangerously-bypass-approvals-and-sandbox` stays, because Codex's own seatbelt sandbox can't run inside
  `sandbox-exec`. `agent.sb` does the fencing instead.

**Two things I had to change from a straight copy:**

1. **`-o final.txt`.** In the codex lane, Codex itself writes `final.txt` into the run folder. The run folder is
   under the real home (`~/evals/agent-evals/runs/...`), and the sandbox blocks writes there, so `final.txt` would
   never be written. The new lane has Codex write it to `$SCRATCH_HOME/final.txt` and copies it into the run folder
   once Codex exits. `agent.log` and `agent.err` are fine as they were: the outer shell opens those redirects
   before the sandbox starts. `check_answer.py` reads `final.txt` the same way for this lane.
2. **`~/.kimi-code` was open to any lane using the profile.** `agent.sb` hard-coded an exception for
   `<home>/.kimi-code`. Under the codex lane, the agent's shell could have read Kimi's install and sessions and
   sent them to OpenAI. I made that exception a parameter, `AGENT_DIR`:
   - the kimi lane passes `-D AGENT_DIR=$HOME/.kimi-code`, so it behaves exactly as before;
   - the codex lane passes its scratch HOME, which is outside the real home, so nothing under the real home is
     opened at all.

**README.md**: added the lane to the list.

## How I checked it (local only, no model calls)

With the profile and the same parameters the lane uses:

- `codex --version` runs. Codex is installed under `/opt/homebrew`, so the sandbox doesn't block it.
- Listing the real home: denied. Writing a file into it: denied. Reading `~/.codex`: denied.
- `~/.kimi-code` is denied with the codex-lane parameters and readable with the kimi-lane parameters.
- Writing to `$HOME/final.txt` (the scratch HOME) and to the `/tmp` work dir both work.
- `bash -n run.sh` passes.

**Not done:** I did not run a real `./run.sh fizz codex-sandboxed`. It would send the task to OpenAI, and
`CODEX_API_KEY` isn't set in this shell anyway. The first real run should check that `final.txt` shows up in the
run folder and that `agent.err` has no sandbox denials Codex needs to get past (for example, if a future Codex
version reads something from the real home).

## Note (existing issue, not fixed)

`run.sh` creates the run folder and the `/tmp/h-*` work dir before it checks the lane name. An unknown lane exits
without deleting either one. I hit this while testing, and deleted the leftovers I had created.
