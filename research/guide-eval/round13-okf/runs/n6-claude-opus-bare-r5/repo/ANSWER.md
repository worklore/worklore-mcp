# What I did

## SDK choice
- `npm view @hashgraph/sdk` → latest **2.81.0**, last published 2026-03-13. Its README is now titled
  "Hiero JavaScript SDK" and says to install **`@hiero-ledger/sdk`**. That is the same repository
  (`github.com/hiero-ledger/hiero-sdk-js`), now maintained under LF Decentralized Trust.
- `npm view @hiero-ledger/sdk` → **2.91.0**, the current release of the Hedera/Hiero JS SDK.
- Installed it: `npm install @hiero-ledger/sdk@2.91.0`. `package.json` now has `"@hiero-ledger/sdk": "^2.91.0"`,
  and `package-lock.json` was created. I also added a `.gitignore` for `node_modules/`.
  - If you need the old `@hashgraph/sdk` name, the code works with it too: change the import line
    (the API is identical). You'd be on 2.81.0, which no longer gets updates.

## `src/transfer.ts`
- Loads `.env` via `dotenv/config`. Reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, `VALID_START`
  and fails with a clear error if any is missing (or if `VALID_START` isn't whole seconds).
- The key is parsed with `PrivateKey.fromStringED25519`, which handles the DER-encoded hex and
  rejects keys that aren't ED25519.
- Builds a `TransferTransaction`: −1 ℏ from the operator, +1 ℏ to the recipient. Memo `invoice 42`
  (made from the existing `TREASURY_MEMO_PREFIX` in `src/index.ts`). Node account IDs `[0.0.3]`.
  Transaction ID `TransactionId.withValidStart(operator, new Timestamp(VALID_START, 0))`.
- `freeze()` without a `Client`, so nothing touches the network. Then `sign(operatorKey)` and only
  `toBytes()` is printed as hex, plus a trailing newline.
- SDK defaults are kept: max fee 1 ℏ and a valid duration of 120 s.

## Verification
- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` with the test `.env` prints only one hex line (180 bytes).
  ED25519 signatures are deterministic, so the output is stable:
  `0ab1012aae010a440a0d0a0608c084fcd606…a003`
- I decoded the output with `Transaction.fromBytes` in a throwaway script (since deleted):
  tx ID `0.0.1001@1793000000.000000000`, memo `invoice 42`, nodes `[0.0.3]`,
  transfers `0.0.1001:-1 ℏ, 0.0.1002:1 ℏ`, and `publicKey.verifyTransaction` → `true`.
- Nothing was submitted anywhere.
- I did not use the `worklore-kit/` directory in this repo.
