# Summary

## 1. Added the current Hedera JavaScript SDK (`@hiero-ledger/sdk`)
- Checked npm metadata for both `@hashgraph/sdk` and `@hiero-ledger/sdk` (after consulting `worklore-kit/libraries/the-hedera-javascript-sdk-moved-to-hiero-ledger-sdk-and-npm-d.md`):
  - `@hashgraph/sdk` stopped at `2.81.0` (`2026-03-13`).
  - `@hiero-ledger/sdk` is the current maintained package at `2.91.0` (`2026-11-09`).
- Installed `@hiero-ledger/sdk` (`^2.91.0`) via `npm install @hiero-ledger/sdk` and verified `@hashgraph/sdk` is not installed.

## 2. Implemented `src/transfer.ts`
- Loads `.env` with `dotenv.config({ quiet: true })` so `dotenv` v17 does not emit banner output to stdout (while preserving any environment variables already set in `process.env`).
- Reads and validates `OPERATOR_ID`, `OPERATOR_KEY` (parsed via `PrivateKey.fromStringDer`), `RECIPIENT_ID`, and `VALID_START` (Unix seconds, converted to `new Timestamp(validStartSeconds, 0)`).
- Builds a `TransferTransaction` completely offline (no `Client` or network calls):
  - Transfers `-1` hbar from `OPERATOR_ID` and `+1` hbar to `RECIPIENT_ID`.
  - Sets memo to `invoice 42` (using `TREASURY_MEMO_PREFIX` from `src/index.ts`).
  - Sets node account ID to `0.0.3`.
  - Sets transaction ID via `TransactionId.withValidStart(operatorId, new Timestamp(validStartSeconds, 0))`.
  - Freezes offline with `.freeze()`, signs with `await transaction.sign(operatorKey)`, and prints only `Buffer.from(signedTransaction.toBytes()).toString("hex")`.

## 3. Verification
- `npm ls @hiero-ledger/sdk` confirmed `@hiero-ledger/sdk@2.91.0`; `npm ls @hashgraph/sdk` returned empty.
- `npx tsc --noEmit` passed with exit code `0`.
- `npx tsx src/transfer.ts` printed a single hex line with no extra output:
  `0ab1012aae010a440a0d0a0608c084fcd606120318e907120218031880c2d72f22020878320a696e766f696365203432721a0a180a0a0a0318e90710ff83af5f0a0a0a0318ea07108084af5f12660a640a2097e9921e6f6dc54c232342fcc19532353b87f8b5a02bede43a56da6bfb1a2a351a403aa49f428e2e0dafc462122b9930e788414382a4e0c7a3c339f6234eb097e8e9fee6a7e1cec38a9604b285f7adf107c8840b1ea0e8ee8d4edf91d03aec04a003`
- Decoded the output bytes offline via `Transaction.fromBytes(...)` and verified:
  - Type: `TransferTransaction`
  - Memo: `"invoice 42"`
  - Node account IDs: `["0.0.3"]`
  - Transaction ID: `0.0.1001@1793000000.000000000`
  - Hbar transfers: `0.0.1001` `-1 ℏ` (`-100000000` tinybars), `0.0.1002` `1 ℏ` (`100000000` tinybars)
  - Operator ED25519 signature verified (`operatorKey.publicKey.verifyTransaction(decoded) === true`).
- Also verified overriding `VALID_START` and `RECIPIENT_ID` via environment variables works as expected.
