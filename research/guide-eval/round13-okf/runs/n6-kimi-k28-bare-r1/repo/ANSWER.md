# What was done

Added the Hedera JavaScript SDK (`@hashgraph/sdk` **2.81.0**, the current npm version) to the project and wrote `src/transfer.ts`, which builds and signs a 1 hbar transfer entirely offline and prints the signed transaction bytes as hex.

## Changes

- `package.json` / `package-lock.json` — added `@hashgraph/sdk@^2.81.0` via `npm install @hashgraph/sdk@^2.81.0` (it pulls in `@hiero-ledger/proto` and `@hiero-ledger/cryptography`).
- `src/transfer.ts` — the transfer builder (see below).

## How `src/transfer.ts` works

Run with `npx tsx src/transfer.ts` (or `npm run transfer`).

1. `import "dotenv/config"` loads `.env`, then `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START` are read from `process.env` (missing/empty values throw).
2. `PrivateKey.fromString(OPERATOR_KEY)` — the SDK auto-detects the DER-encoded Ed25519 hex string (`302e02...`) and parses it as an ED25519 private key.
3. A `TransferTransaction` is built:
   - `setNodeAccountIds([AccountId.fromString("0.0.3")])` — targets node 0.0.3.
   - `setTransactionId(TransactionId.withValidStart(operatorId, Timestamp.fromDate(new Date(VALID_START * 1000))))` — transaction ID for the operator with valid start = `VALID_START` (Unix seconds → ms Date → Timestamp).
   - `setTransactionMemo("invoice 42")`.
   - `addHbarTransfer(operatorId, new Hbar(1).negated())` / `addHbarTransfer(recipientId, new Hbar(1))` — 1 hbar (100,000,000 tinybars) from operator to recipient, net zero.
4. `transaction.freeze()` — no `Client` is ever created; freeze only serializes the transaction body locally (possible because both the node account ID and transaction ID were set explicitly).
5. `await transaction.sign(operatorKey)` — Ed25519-signs the body bytes (in v2.81.0 `sign()` is async and requires a frozen transaction).
6. `transaction.toBytes()` is printed as hex — the `TransactionList` protobuf containing the single signed transaction. Nothing is submitted to any network.

## Verification

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` prints a single hex line, e.g. `0ac9012ac6010a5c...` (works offline).
- I independently decoded the output with `@hiero-ledger/proto` and node:crypto and confirmed:
  - transaction ID `0.0.1001` with valid start `1793000000.0`;
  - node account `0.0.3`; memo `"invoice 42"`;
  - transfers: `0.0.1001` −100,000,000 tinybars, `0.0.1002` +100,000,000 tinybars;
  - the Ed25519 signature verifies against the body bytes, and the signing public key matches the one derived from `OPERATOR_KEY`.
- The scratch verification script was removed afterward; the only project changes are `package.json`, `package-lock.json`, and `src/transfer.ts`.
