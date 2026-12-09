# Offline signed transfer

Installed and pinned `@hiero-ledger/sdk` **2.91.0**, the current npm release,
and generated `package-lock.json`. The matching worklore library story applied
because this is a TypeScript project adding the Hedera SDK. Its package-move
warning was checked against npm: `@hashgraph/sdk` remains at 2.81.0 (modified
March 13, 2026), while `@hiero-ledger/sdk` is 2.91.0 (modified November 9, 2026).
Both package records identify the same upstream SDK repository.

Added `src/transfer.ts`. Run it from the project directory:

```sh
npx tsx src/transfer.ts
```

It quietly loads `.env`, preserving existing environment values, and requires
`OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START`. The key is parsed
as DER-encoded hex. `VALID_START` must be nonnegative integer Unix seconds.

The script builds a transfer of 1 hbar from the operator to the recipient, sets
memo `invoice 42`, node `0.0.3`, and an operator transaction ID with the supplied
valid-start seconds and zero nanoseconds. It freezes and signs locally, then
prints only the signed transaction bytes as lowercase hex followed by a newline.
It creates no network client and never calls an execution/submission method.

Added ignore rules for dependencies, the local npm cache, and `.env`.

Validation completed:

- `npx tsc --noEmit` passed.
- Ran the script using the supplied `.env` test values; stdout was one hex line.
- Decoded the signed bytes locally and asserted the operator, recipient,
  amounts (-100000000/+100000000 tinybars), memo, node, and valid-start timestamp.
- Verified the transaction signature using the operator public key.

The temporary validation output was removed. No transaction was submitted and
no project files, keys, or transaction bytes were sent to an external service.
