# Offline Hedera transfer

Installed and pinned `@hiero-ledger/sdk` 2.91.0, the current npm release, and added `package-lock.json`. Checked npm metadata for both SDK names: the maintained Hiero package is 2.91.0 (updated November 9, 2026); the older `@hashgraph/sdk` is 2.81.0 (updated March 13, 2026).

Added `node_modules/` to `.gitignore`.

Added `src/transfer.ts`. Run it from the project root:

```sh
npx tsx src/transfer.ts
```

It loads `.env` with dotenv, reads the four required environment variables, parses the DER hex operator key, and builds a transfer of 1 hbar from the operator to the recipient. It sets memo `invoice 42`, node `0.0.3`, and an operator transaction ID with `VALID_START` seconds and zero nanoseconds. It freezes and signs locally, then prints only the signed transaction bytes as lowercase hex followed by a newline. It creates no client and submits nothing.

Validation passed:

- `npx tsc --noEmit`.
- Ran the exact command with TCP/UDP/HTTP/fetch access blocked (local IPC allowed for tsx).
- Decoded the output and checked both amounts, memo, node, operator transaction ID, and timestamp.
- Verified the transaction signature using the operator public key, and checked stdout contains only hex and stderr is empty.

No transaction was submitted and no project data was reported to an external service.
