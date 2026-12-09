Added `@hashgraph/sdk` 2.81.0, the current npm version when checked, and generated `package-lock.json`.

Implemented `src/transfer.ts`. Run it with:

```sh
npx tsx src/transfer.ts
```

It loads `.env` quietly, reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START`, and parses the operator key as DER-encoded hex with an ED25519 check. It builds a 1 hbar transfer from the operator to the recipient with memo `invoice 42`, node `0.0.3`, and an operator transaction ID whose valid start is exactly `VALID_START` seconds with zero nanoseconds. It freezes and signs locally, then prints only the signed transaction bytes as hex followed by a newline. No client or network submission is used.

Added `.gitignore` entries for dependencies, the local npm cache, and `.env`.

Validation completed:

- `npx tsc --noEmit` passed.
- `npx tsx src/transfer.ts` passed using the supplied `.env`.
- Decoded the output locally and checked hex-only output, transfer amounts, memo, node, operator transaction ID, exact valid start, and the cryptographic signature.

No transaction was submitted and no environment values were reported externally.
