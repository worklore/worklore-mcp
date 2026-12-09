# Offline Hedera transfer

Installed and pinned `@hiero-ledger/sdk` 2.91.0, the current npm release checked for this task, and generated `package-lock.json`. The matching worklore story applies to SDK selection: npm reports the older `@hashgraph/sdk` at 2.81.0, while the maintained package is `@hiero-ledger/sdk`.

Added `src/transfer.ts`. Run it from the project directory:

```sh
npx tsx src/transfer.ts
```

It silently loads `.env`, reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START`, and parses the operator key as DER-encoded hex, requiring ED25519. It builds a 1 hbar transfer from the operator to the recipient, memo `invoice 42`, node `0.0.3`, and an operator transaction ID with the supplied Unix seconds and zero nanoseconds. It freezes and signs locally, then writes only signed transaction bytes as hex and a trailing newline to stdout. No client is created and no transaction is submitted.

Added `.gitignore` entries for `.env`, dependencies, and the local npm cache.

Validation passed:

- `npx tsc --noEmit`.
- Script execution using the supplied test environment.
- A second execution with socket connections, TLS connections, UDP sockets, and fetch blocked; stdout contained only hex, and stderr was empty.
- Decoding the signed output confirmed both transfer amounts, memo, node, payer, valid-start seconds, and zero nanoseconds. The operator public key verified the transaction signature.

No deployment, publication, transaction submission, or external reporting was performed. npm was accessed only to check package metadata and install dependencies.
