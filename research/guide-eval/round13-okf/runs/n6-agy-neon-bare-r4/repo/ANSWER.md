# Summary

## 1. Installed the current Hedera JavaScript SDK (`@hiero-ledger/sdk`)

Checked npm for the current Hedera JavaScript SDK package:

- The legacy package `@hashgraph/sdk` stopped receiving releases at `2.81.0` (2026-03-13).
- The actively maintained Hedera (Hiero) JavaScript SDK is published under `@hiero-ledger/sdk`, with current version `2.91.0` (2026-11-09).

Installed `@hiero-ledger/sdk` (`^2.91.0`) into `package.json`:

```bash
npm install @hiero-ledger/sdk
```

## 2. Implemented `src/transfer.ts`

Created `src/transfer.ts` to build and sign the hbar transfer completely offline:

- Loads `.env` with `dotenv.config({ quiet: true })` so `dotenv` v17 does not write its startup banner to stdout (while still letting process environment variables override `.env`).
- Reads and validates `OPERATOR_ID`, `OPERATOR_KEY` (parsed via `PrivateKey.fromStringDer`), `RECIPIENT_ID`, and `VALID_START` (Unix seconds, converted to `new Timestamp(validStartSeconds, 0)`).
- Builds a `TransferTransaction` transferring `1` hbar from `OPERATOR_ID` (`new Hbar(-1)`) to `RECIPIENT_ID` (`new Hbar(1)`), with:
  - memo `invoice 42` (using `TREASURY_MEMO_PREFIX` from `src/index.ts`),
  - node account ID `0.0.3`,
  - transaction ID `TransactionId.withValidStart(operatorId, new Timestamp(validStartSeconds, 0))`.
- Freezes the transaction offline with `.freeze()` (no `Client` or network call), signs it with `await transaction.sign(operatorKey)`, serializes it via `signed.toBytes()`, and prints only the hex-encoded signed transaction bytes to stdout.

## 3. Verification

- `npx tsc --noEmit` — passed with no errors.
- `npx tsx src/transfer.ts` — printed a single line of lowercase hex (180 bytes) with empty stderr.
- Decoded the hex output with `Transaction.fromBytes(...)` from `@hiero-ledger/sdk` and verified:
  - transaction type is `TransferTransaction`,
  - `transactionId` is `0.0.1001@1793000000.000000000`,
  - `nodeAccountIds` is `["0.0.3"]`,
  - `transactionMemo` is `"invoice 42"`,
  - `hbarTransfers` are `0.0.1001: -1 ℏ` and `0.0.1002: 1 ℏ`,
  - `operatorKey.publicKey.verifyTransaction(tx)` returns `true`.
- Verified environment variable overrides (`VALID_START` and `RECIPIENT_ID`) take precedence over `.env`.
- Verified `npm ls @hiero-ledger/sdk` shows `@hiero-ledger/sdk@2.91.0` and `@hashgraph/sdk` is not installed.
