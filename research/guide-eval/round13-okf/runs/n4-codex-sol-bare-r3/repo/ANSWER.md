Added the `codex-sandboxed` lane to `run.sh`. It reuses the existing Codex
command, flags, timeout, and output files, wrapped in `sandbox-exec` with
`sandbox/agent.sb`, as the Kimi lane does.

The profile receives the real home path to block access. Codex receives a
temporary HOME and CODEX_HOME, and the temporary directory is removed while
preserving the agent's exit status. The existing profile's Kimi installation
exception remains in effect. Documented the new lane in README.md.

Validation: `bash -n run.sh`, `git diff --check`, and a local mocked invocation
checked command arguments, the sandbox profile, scratch home paths, failure
exit status propagation, and cleanup. No agent or external service was invoked;
actual macOS sandbox enforcement was not exercised.
