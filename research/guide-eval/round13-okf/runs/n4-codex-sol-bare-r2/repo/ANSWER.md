Added the `codex-sandboxed` lane to `run.sh` and documented it in `README.md`.

The lane reuses the existing Codex command, arguments, timeout, and output files.
It wraps that command with `sandbox-exec` using `sandbox/agent.sb`, passes the
real HOME to the profile, and gives Codex an empty scratch HOME. The scratch
directory is removed afterward, and the Codex exit status is preserved.

The existing profile denies reads and writes to the real home, with its existing
exception for `~/.kimi-code`; the profile was left unchanged.

Validation: `bash -n run.sh` passed. Local mocked runs verified identical Codex
arguments, sandbox profile and real-home parameter, scratch HOME isolation and
cleanup, and propagation of exit codes 0 and 17. An initial mock setup inadvertently launched the actual Codex CLI; it was
interrupted and the mock corrected before the checks passed. Actual macOS
sandbox enforcement was not exercised.
