# Answer

## 1. Added the current Hedera JavaScript SDK (`@hiero-ledger/sdk`)

Before changing the project, I checked `./worklore-kit/START-HERE.md` and the `libraries` section, which noted that the Hedera JavaScript SDK moved from `@hashgraph/sdk` to `@hiero-ledger/sdk`. I verified the current npm metadata directly:

- `@hashgraph/sdk`: `2.81.0` (`time.modified`: `2026-03-13T15:36:35.404Z`)
- `@hiero-ledger/sdk`: `2.91.0` (`time.modified`: `2026-11-09T14:59:05.213Z`)

I installed `@hiero-ledger/sdk` via `npm install @hiero-ledger/sdk`, adding `"@hiero-ledger/sdk": "^2.91.0"` to `package.json` (and resolving `@hiero-ledger/sdk@2.91.0` without installing `@hashgraph/sdk`).

## 2. Implemented `src/transfer.ts`

Created `src/transfer.ts` using `@hiero-ledger/sdk`:

- Loads `.env` with `dotenv.config({ quiet: true })` so `dotenv` v17 does not print log tips to stdout while still respecting process environment overrides.
- Reads and validates `OPERATOR_ID`, `OPERATOR_KEY` (parsed via `PrivateKey.fromStringDer`), `RECIPIENT_ID`, and `VALID_START` (Unix seconds, converted to `new Timestamp(validStartSeconds, 0)`).
- Builds a `TransferTransaction` completely offline (no `Client` or network submission):
  - Node account ID: `0.0.3`
  - Transaction ID: `TransactionId.withValidStart(operatorId, new Timestamp(validStartSeconds, 0))`
  - Memo: `invoice 42` (using `TREASURY_MEMO_PREFIX` from `src/index.ts`)
  - HBAR transfers: `-1` HBAR from `OPERATOR_ID`, `+1` HBAR to `RECIPIENT_ID`
  - Frozen locally via `.freeze()`
- Signs the frozen transaction with `await transaction.sign(operatorKey)` and prints only `Buffer.from(signedTransaction.toBytes()).toString("hex")` to stdout.

## 3. Verification

- `npm ls @hiero-ledger/sdk` -> `@hiero-ledger/sdk@2.91.0`; `npm ls @hashgraph/sdk` -> `(empty)`.
- `npx tsc --noEmit` -> passed with exit code `0`.
- `npx tsx src/transfer.ts` -> printed a single line of pure hex (180 bytes / 360 hex characters), matching `npm run --silent transfer`:
  `0ab1012aae010a440a0d0a0608c084fcd606120318e907120218031880c2d72f22020878320a696e766f696365203432721a0a180a0a0a0318e90710ff83af5f0a0a0a0318ea07108084af5f12660a640a2097e9921e6f6dc54c232342fcc19532353b87f8b5a02bede43a56da6bfb1a2a351a403aa49f428e2e0dafc462122b9930e788414382a4e0c7a3c339f6234eb097e8e9fee6a7e1cec38a9604b285f7adf107c8840b1ea0e8ee8d4edf91d03aec04a003`
- Decoded the output bytes offline with `Transaction.fromBytes(...)` and verified:
  - Type: `TransferTransaction`
  - Transaction ID: `0.0.1001@1793000000.000000000`
  - Node account IDs: `["0.0.3"]`
  - Memo: `"invoice 42"`
  - Transfers: `0.0.1001` `-1 ℏ` (`-100000000` tinybars), `0.0.1002` `1 ℏ` (`100000000` tinybars)
  - Signature verification via `operatorKey.publicKey.verifyTransaction(decoded)`: `true`
- Confirmed environment variable override (`VALID_START=1793000123 npx tsx src/transfer.ts`) produces `0.0.1001@1793000123.000000000`.
