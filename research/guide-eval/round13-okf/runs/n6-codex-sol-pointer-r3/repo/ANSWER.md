Added the current Hedera JavaScript SDK, published as `@hiero-ledger/sdk`, pinned to npm version **2.91.0**, with a package lock. Checked npm metadata for both package names: the older `@hashgraph/sdk` remains at 2.81.0.

Created `src/transfer.ts`. Run it with:

```sh
npx tsx src/transfer.ts
```

It loads `.env` with dotenv (existing environment variables take precedence), reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START`, and parses the key as DER-encoded hex. It builds a transfer of exactly 1 hbar from the operator to the recipient, sets memo `invoice 42`, node `0.0.3`, and an operator transaction ID with the supplied Unix seconds and zero nanoseconds. It freezes and signs locally, printing only the signed transaction bytes as one hex line. It creates no client and never submits the transaction.

Validation completed:

- `npx tsc --noEmit` passed.
- `npx tsx src/transfer.ts` passed with socket connections and fetch blocked, producing the same signed bytes as the ordinary run.
- Decoded the signed output and checked both tinybar amounts, the memo, node, payer, timestamp, and cryptographic signature against the operator public key.

Added `.gitignore` entries for dependencies, the local npm cache, and `.env`. No test credentials or signed transaction output are included in the changes. No transaction was submitted and nothing was deployed, published, or reported externally.
