# Codex sandboxed lane

Added the `codex-sandboxed` lane to `run.sh`. It uses the same `codex exec` command and arguments as the existing `codex` lane, including JSON logging and `final.txt` output.

Like the `kimi` lane, it creates an empty scratch HOME, exports it for the agent, and runs the agent through `sandbox-exec` with `sandbox/agent.sb`. The real home is passed only as the profile's `HOME` parameter so its read/write deny rules apply. The scratch HOME is removed after the run.

Run it with:

```sh
./run.sh <task> codex-sandboxed [rep]
```

Also documented the lane in `README.md` and the usage comments in `run.sh`.
