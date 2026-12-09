# codex-sandboxed lane

## What changed

**`run.sh`**: new lane `codex-sandboxed` (`./run.sh <task> codex-sandboxed [rep]`), function `codex_sandboxed_run`.
- It runs the same `codex exec` command as the `codex` lane: same flags, prompt, `-C "$W"`, `--json`, timeout and log files.
- It wraps that command in `sandbox-exec -D HOME=<real home> -f sandbox/agent.sb` the way `kimi_run` does, and sets
  `HOME` to an empty scratch folder (`/tmp/chome-XXXXXX`) that is deleted afterwards.
- `CODEX_HOME` is `<scratch HOME>/.codex`. Codex logs in with `CODEX_API_KEY` from the environment, so it needs
  nothing from the real home.
- `--dangerously-bypass-approvals-and-sandbox` stays on. Codex's own seatbelt sandbox can't run inside
  `sandbox-exec`, so `agent.sb` is the fence. Network stays open, same as kimi.
- The `-o final.txt` output goes to a scratch folder and is copied into the run folder afterwards. This is needed
  because on the eval Mac the harness lives in `~/evals/agent-evals`, under the real home, so Codex inside the fence
  can't write `runs/.../final.txt` directly. `agent.log` and `agent.err` are fine because the outer shell opens them
  before the fence applies.
- `check_answer.py` needed no change, because it reads `final.txt` for any lane.

**`sandbox/agent.sb`**: the folder it opens is now a parameter, `-D AGENT_DIR=<path>`, instead of the hard-coded
`~/.kimi-code`.
- **Why:** with the old profile, the Codex agent's shell could read `~/.kimi-code`, where Kimi keeps its login and
  sessions, and that content would go to OpenAI.
- **Kimi:** `kimi_run` now passes `-D AGENT_DIR="$HOME/.kimi-code"`, so its effective profile is the same as before.
- **Codex:** passes its scratch HOME, which is already outside the real home, so nothing under the real home is opened.

## Checked (locally, no Codex run)
I didn't run a real Codex eval, because that would send the task to OpenAI. Instead I ran the profile with the exact
parameters the lane uses:
- These work: `codex --version` (the install in `/opt/homebrew`), `timeout`, and writing to the scratch HOME,
  `CODEX_HOME`, the `-o` scratch folder and the `/tmp` workdir.
- These are denied: reading `~/.codex`, `~/.zshrc` and `~/.kimi-code`, and writing to the real home.
- The kimi version of the profile still parses. `bash -n run.sh` passes, and an unknown lane still exits 2.

## Caveats
- On the eval Mac, `codex`, `node` and `timeout` must be installed outside the home folder (e.g. Homebrew).
  An install under the home (nvm, `~/.local/bin`) would be blocked by the fence.
- The first real `codex-sandboxed` run is still untested end to end. Look at `agent.err` for denied paths that
  Codex might need.
