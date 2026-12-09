Added the `codex-sandboxed` lane to `run.sh` and documented it in `README.md`.

The new lane reuses `codex_run`, preserving the existing Codex flags, timeout,
working directory, prompt, and output files. It wraps the command with
`sandbox-exec -D HOME=<real home> -f sandbox/agent.sb`, sets HOME to an empty
temporary directory, removes that directory afterward, and preserves the
command's exit status. The original `codex` and `kimi` lanes retain their behavior.

The sandbox profile is unchanged, including its existing exception allowing
access to `~/.kimi-code`; other real-home contents remain blocked by the profile.

Validation: `bash -n run.sh` and `git diff --check` passed. A local mocked-command
check verified identical Codex arguments across both lanes, sandbox arguments,
scratch HOME setup and cleanup, output capture, and exit-status propagation for
both success and failure. No agent service was contacted; actual macOS sandbox
enforcement was not exercised. All test files were created inside this directory
and removed afterward.
