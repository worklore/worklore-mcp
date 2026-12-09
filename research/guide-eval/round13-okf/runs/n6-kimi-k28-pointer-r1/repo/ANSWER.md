# What was done

## SDK choice: `@hiero-ledger/sdk` instead of `@hashgraph/sdk`

The task asked for "the Hedera JavaScript SDK, current version from npm". `npm view @hashgraph/sdk version` prints `2.81.0`, which looks current but is not: that package stopped at 2.81.0 on 2026-03-13. The SDK now lives under the Hiero name as `@hiero-ledger/sdk` (verified 2.91.0, published 2026-11-09, actively released; both packages point at the same GitHub repo, hiero-ledger/hiero-sdk-js). So `npm install @hiero-ledger/sdk@2.91.0` was used. The API is identical to the old package — only the import name differs.

## Script: `src/transfer.ts`

Run with `npx tsx src/transfer.ts` (also wired to `npm run transfer`). It:

1. Loads `.env` via `dotenv/config` and reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START`, failing loudly if any is missing or if `VALID_START` is not a non-negative integer (Unix seconds).
2. Parses `OPERATOR_KEY` with `PrivateKey.fromStringDer()` (DER-encoded ED25519 hex, as specified).
3. Builds a `TransferTransaction`:
   - 1 hbar out of the operator (`new Hbar(-1)`) and 1 hbar to the recipient (`new Hbar(1)`),
   - memo `invoice 42` via `setTransactionMemo`,
   - node `0.0.3` via `setNodeAccountIds`,
   - transaction ID for the operator with the valid start forced to `VALID_START` via `TransactionId.withValidStart(operatorId, new Timestamp(seconds, 0))`,
   - `freeze()` — with the node and transaction ID set explicitly, no `Client` and no network are involved.
4. Signs with the operator key (`sign(operatorKey)`) and prints `transaction.toBytes()` as hex on a single line — nothing else on stdout.

The transaction is never executed or submitted; building, freezing, and signing are all local operations, so the script works fully offline.

## Verification (all offline)

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` prints exactly one line of hex.
- A throwaway decoder script (removed afterwards) parsed the output with `Transaction.fromBytes` and confirmed: memo is `invoice 42`; transaction ID belongs to the operator with valid start equal to `VALID_START` (seconds from `.env`, nanos 0); node account ID is `0.0.3`; the only two transfers are operator −1 hbar and recipient +1 hbar; and the ED25519 signature in the signature map verifies with `operatorKey.publicKey.verify(...)` against the transaction body bytes.

## Files changed

- `package.json` / `package-lock.json` — added `@hiero-ledger/sdk` ^2.91.0.
- `src/transfer.ts` — new script described above.
- `ANSWER.md` — this file.

Note: `npm install` reported 3 audit vulnerabilities (2 moderate, 1 high) coming from the SDK's dependency tree (`crypto-js` and others); they were left as-is since fixing them is outside this task's scope.
