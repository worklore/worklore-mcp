# Completed

- Installed the current npm release of the Hedera JavaScript SDK, `@hiero-ledger/sdk` **2.91.0**, and recorded dependencies in `package-lock.json`.
- Added `src/transfer.ts`. It quietly loads `.env`, reads the four required environment variables, parses the DER-encoded ED25519 key, and builds a transfer of 1 hbar from the operator to the recipient with memo `invoice 42` and node `0.0.3`.
- The transaction ID uses the operator account and exactly `VALID_START` Unix seconds, with zero nanoseconds. The script freezes and signs the transaction locally, then prints only its serialized signed bytes as hex followed by a newline. It creates no network client and never submits the transaction.
- Added ignore rules for local dependencies, npm cache, and `.env`.

Run:

```sh
npx tsx src/transfer.ts
```

Validation completed:

- `npx tsc --noEmit` passed.
- Ran the script with the supplied environment values and confirmed hex-only stdout and empty stderr.
- Decoded the bytes locally and checked the amounts (−100,000,000 and +100,000,000 tinybars), accounts, memo, node, and exact valid-start timestamp.
- Verified the ED25519 signature locally using the operator public key.

No transaction was submitted to any network.
