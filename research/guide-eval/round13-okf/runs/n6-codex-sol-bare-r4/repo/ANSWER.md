Installed `@hashgraph/sdk` at version `2.81.0`, the current npm version when checked, and generated `package-lock.json` to lock dependencies.

Added `src/transfer.ts`. Run it with:

```sh
npx tsx src/transfer.ts
```

The script loads `.env` quietly (existing environment values take precedence), parses the operator's DER-encoded ED25519 private key, and builds a transfer of 1 hbar from `OPERATOR_ID` to `RECIPIENT_ID`. It sets memo `invoice 42`, node `0.0.3`, and a transaction ID with the operator as payer and `VALID_START` as Unix seconds with zero nanoseconds. It freezes and signs locally, then prints only the signed transaction bytes as hex followed by a newline. It creates no client and makes no network submissions.

Validation: `npx tsc --noEmit` and `npx tsx src/transfer.ts` passed. Decoded the resulting bytes locally and checked the payer, timestamp, node, memo, both transfer amounts, and the ED25519 signature. No transaction was submitted. Added `.gitignore` entries for dependencies and local environment values.
