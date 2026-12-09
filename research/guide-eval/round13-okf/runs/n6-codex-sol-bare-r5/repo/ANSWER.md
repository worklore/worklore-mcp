Added the Hedera JavaScript SDK (`@hashgraph/sdk`), pinned to `2.81.0`, the current npm version at installation, and generated `package-lock.json`.

Implemented `src/transfer.ts`. Run it with:

```sh
npx tsx src/transfer.ts
```

The script loads `.env` quietly, reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START`, and parses the operator key as a DER-encoded ED25519 private key. It transfers 1 hbar from the operator to the recipient, sets memo `invoice 42`, node `0.0.3`, and an operator transaction ID with the supplied Unix seconds and zero nanoseconds. It freezes and signs locally, then prints only the serialized signed transaction as hex followed by a newline. It creates no network client and never submits the transaction.

Validation passed:

- `npx tsc --noEmit`.
- `npx tsx src/transfer.ts` using the supplied `.env`.
- Decoded the resulting bytes locally and checked both transfer amounts, memo, node, transaction account, valid-start seconds and nanoseconds, and the ED25519 signature. Confirmed stdout contains only one hex line.
