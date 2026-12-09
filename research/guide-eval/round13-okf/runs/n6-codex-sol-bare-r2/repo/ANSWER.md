Added `@hashgraph/sdk` at version `2.81.0`, the current npm version when checked, and recorded its dependency resolution in `package-lock.json`.

Run:

```sh
npx tsx src/transfer.ts
```

`src/transfer.ts` loads `.env` quietly, respecting existing environment variables. It parses `OPERATOR_KEY` as a DER-encoded ED25519 private key and constructs a transfer of 1 hbar from `OPERATOR_ID` to `RECIPIENT_ID`, with memo `invoice 42`, node `0.0.3`, and an operator transaction ID starting at `VALID_START` Unix seconds with zero nanoseconds. It freezes and signs locally, then prints only the signed transaction bytes as lowercase hex followed by a newline. No client is created and no transaction is submitted.

Validation passed: `npx tsc --noEmit` and execution with the provided `.env`. Decoded the output locally and checked the amounts, memo, node, payer, timestamp, and single ED25519 signature; cryptographic signature verification also passed.
