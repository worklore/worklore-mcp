# codex-sandboxed lane

`./run.sh <task> codex-sandboxed [rep]` runs the same `codex exec` command as the `codex` lane (same flags, prompt, timeout and logs). The difference is that it runs inside `sandbox/agent.sb` the same way the `kimi` lane does:

- `HOME` points to an empty scratch folder (`/tmp/chome-XXXXXX`), which is deleted afterwards.
- `sandbox-exec -D HOME=<real home>` blocks reading and writing files anywhere under the real home.
- `CODEX_HOME` is also in the scratch folder. Codex logs in with `CODEX_API_KEY` from the environment (see README), so it doesn't need `~/.codex`, and **nothing in the real home is opened** for this lane.

## Changes
- **README.md**: added the new lane to the list.
- **run.sh**: added `codex_sandboxed_run`, a `codex-sandboxed)` case entry and a usage line. The kimi lane now also passes `-D AGENT_DIR="$REAL/.kimi-code"`, so it behaves as before.
- **sandbox/agent.sb**: the hard-coded `~/.kimi-code` exception is now a required `AGENT_DIR` parameter. Without this, a sandboxed Codex agent could read Kimi's install and credentials in `~/.kimi-code` and send them to OpenAI. The codex lane sets `AGENT_DIR` to its scratch `CODEX_HOME`, which is outside the real home, so the exception opens nothing there.
- **final.txt**: on the eval Mac the run folder is under the real home (`~/evals/agent-evals/runs/...`), so Codex can't write `-o` there from inside the sandbox. The lane writes `-o` to the scratch folder and copies it to `runs/.../final.txt` afterwards. `agent.log` and `agent.err` are fine because bash opens them before `sandbox-exec` starts. `check_answer.py` needs no change: lanes that don't start with `kimi` read `final.txt`.

## Verified (locally, no API calls)
- `bash -n run.sh` passes.
- Under the new lane's sandbox settings, `codex --version` runs. Reading `~/.zshrc` and `~/.codex/config.toml` gives "Operation not permitted", as do writing to `~` and reading `~/.kimi-code`. Writing to the scratch `CODEX_HOME` works.
- With the kimi lane's settings, `~/.kimi-code` is readable and the rest of the home is still blocked.

## Not verified
I didn't do a full `codex exec` run, because that calls the OpenAI API and the ground rules say not to contact external services. Codex's own sandbox stays disabled (`--dangerously-bypass-approvals-and-sandbox`), because macOS Seatbelt sandboxes can't be nested; the outer `agent.sb` is now the fence. The agent can still read `CODEX_API_KEY` from its environment, just as in the `codex` lane.
