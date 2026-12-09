# Answer

## 1. Installed the current Hedera JavaScript SDK (`@hiero-ledger/sdk`)

Checked npm for the current Hedera JavaScript SDK package. The legacy package `@hashgraph/sdk` stopped receiving updates at `2.81.0`, while active development and releases moved to `@hiero-ledger/sdk` (pointing to `hiero-ledger/hiero-sdk-js`), whose current `latest` version on npm is `2.91.0`.

Installed `@hiero-ledger/sdk` (`^2.91.0`) into `package.json` via:

```bash
npm install @hiero-ledger/sdk
```

## 2. Implemented `src/transfer.ts`

Created `src/transfer.ts` to build and sign the transaction completely offline (without instantiating a network `Client` or submitting anything):

- Loads `.env` with `dotenv.config({ quiet: true })` so `dotenv` v17 does not print its startup banner to stdout while still allowing shell environment variables to override `.env`.
- Reads and validates `OPERATOR_ID`, `OPERATOR_KEY` (DER-encoded hex ED25519 private key via `PrivateKey.fromStringDer`), `RECIPIENT_ID`, and `VALID_START` (Unix seconds converted to `new Timestamp(validStartSeconds, 0)`).
- Builds a `TransferTransaction` transferring `-1 ℏ` from `OPERATOR_ID` and `+1 ℏ` to `RECIPIENT_ID`, with memo `invoice 42` (using `TREASURY_MEMO_PREFIX` from `src/index.ts`), node account ID `0.0.3`, and `TransactionId.withValidStart(operatorId, new Timestamp(validStartSeconds, 0))`.
- Freezes the transaction offline with `.freeze()`, signs it with `await transaction.sign(operatorKey)`, and prints only `Buffer.from(signedTransaction.toBytes()).toString("hex")`.

## 3. Verification

- `npm ls @hiero-ledger/sdk` reports `@hiero-ledger/sdk@2.91.0` (and `@hashgraph/sdk` is not installed).
- `npx tsc --noEmit` exits cleanly with no errors.
- `npx tsx src/transfer.ts` outputs only the 180-byte signed transaction as lowercase hex:
  ```text
  0ab1012aae010a440a0d0a0608c084fcd606120318e907120218031880c2d72f22020878320a696e766f696365203432721a0a180a0a0a0318e90710ff83af5f0a0a0a0318ea07108084af5f12660a640a2097e9921e6f6dc54c232342fcc19532353b87f8b5a02bede43a56da6bfb1a2a351a403aa49f428e2e0dafc462122b9930e788414382a4e0c7a3c339f6234eb097e8e9fee6a7e1cec38a9604b285f7adf107c8840b1ea0e8ee8d4edf91d03aec04a003
  ```
- Deserializing the hex output offline with `Transaction.fromBytes()` confirmed:
  - Type: `TransferTransaction`
  - Transaction ID: `0.0.1001@1793000000.000000000`
  - Node account IDs: `["0.0.3"]`
  - Memo: `"invoice 42"`
  - Hbar transfers: `0.0.1001 -> -1 ℏ`, `0.0.1002 -> 1 ℏ`
  - Signature verification via `operatorKey.publicKey.verifyTransaction(tx)`: `true`
  - Overriding `VALID_START` and `RECIPIENT_ID` via environment variables updates the decoded transaction accordingly.
