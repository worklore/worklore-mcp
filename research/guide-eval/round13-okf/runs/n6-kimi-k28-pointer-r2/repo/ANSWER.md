# What was done

## SDK choice: `@hiero-ledger/sdk`, not `@hashgraph/sdk`

The task said "the current version from npm". The worklore kit story in
`worklore-kit/libraries/` ("The Hedera JavaScript SDK moved to @hiero-ledger/sdk, and npm
doesn't say so") covers exactly this: `@hashgraph/sdk` is frozen at 2.81.0 (last release
2026-03-13) and still looks current on npm, while the actively maintained SDK is published
as `@hiero-ledger/sdk`. I verified this before installing:

- `npm view @hashgraph sdk` → version `2.81.0`, modified `2026-03-13` (stale)
- `npm view @hiero-ledger/sdk` → version `2.91.0`, modified `2026-11-09` (current)

Installed with `npm install @hiero-ledger/sdk` (added at `^2.91.0` in `package.json`,
`package-lock.json` created). `npm ls @hiero-ledger/sdk` shows 2.91.0 and `@hashgraph/sdk`
is not installed.

## src/transfer.ts

Run with `npx tsx src/transfer.ts`. It:

1. Loads `.env` via `import "dotenv/config"` and reads `OPERATOR_ID`, `OPERATOR_KEY`
   (parsed with `PrivateKey.fromStringDer`, which accepts the DER-encoded ED25519 hex),
   `RECIPIENT_ID` and `VALID_START` (Unix seconds), failing loudly if any is missing.
2. Builds a `TransferTransaction`:
   - `TransactionId.withValidStart(operatorId, new Timestamp(VALID_START, 0))` — transaction
     ID assigned to the operator with the requested valid start;
   - `setNodeAccountIds([AccountId.fromString("0.0.3")])` — for node 0.0.3;
   - `setTransactionMemo("invoice 42")`;
   - `addHbarTransfer(operator, -1)` / `addHbarTransfer(recipient, +1)` — 1 hbar moved;
   - `.freeze()` to finalize the body before signing.
3. Signs with `transaction.sign(operatorKey)` and prints only the signed transaction bytes:
   `console.log(Buffer.from(transaction.toBytes()).toString("hex"))`.

It is fully offline: no `Client` is created and nothing is executed or submitted; the SDK
builds and signs the protobuf locally.

## Verification

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` prints a single hex line. Feeding those bytes back through
  `TransferTransaction.fromBytes` (offline) decodes to: memo `"invoice 42"`, transaction ID
  `0.0.1001@1793000000.000000000` (operator account, valid start = `VALID_START`),
  node `0.0.3`, transfers `0.0.1001 → -100000000` and `0.0.1002 → +100000000` tinybars
  (1 hbar), one signature attached, frozen.
