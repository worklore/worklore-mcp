# Hedera SDK + offline signed transfer

## Which package
The Hedera JavaScript SDK now ships as **`@hiero-ledger/sdk`**. The old name,
`@hashgraph/sdk`, is still npm's `latest` and is not marked deprecated, but it
stopped at 2.81.0 (last published 2026-03-13). Checked on the registry today:

- `npm view @hashgraph/sdk version time.modified` → 2.81.0, 2026-03-13
- `npm view @hiero-ledger/sdk version time.modified` → 2.91.0, 2026-11-09
- both point at github.com/hiero-ledger/hiero-sdk-js

So I installed `@hiero-ledger/sdk@^2.91.0` (`npm install @hiero-ledger/sdk`).
`@hashgraph/sdk` is not installed. (This came from the worklore kit story
`worklore-kit/libraries/the-hedera-javascript-sdk-moved-to-hiero-ledger-sdk-and-npm-d.md`;
I re-checked its version claims against npm before relying on it.)

## src/transfer.ts
- Loads `.env` with dotenv (`quiet: true`, so dotenv prints nothing) and reads
  OPERATOR_ID, OPERATOR_KEY, RECIPIENT_ID, VALID_START; fails with a clear error if
  one is missing or VALID_START isn't an integer.
- Key: `PrivateKey.fromStringDer(OPERATOR_KEY)` (ED25519, DER hex).
- Builds a `TransferTransaction`: −1 ℏ from the operator, +1 ℏ to the recipient,
  memo `invoice 42` (built from `TREASURY_MEMO_PREFIX` in `src/index.ts`), node
  `0.0.3`, transaction ID `TransactionId.withValidStart(operator, Timestamp(VALID_START, 0))`.
- `freeze()` without a Client, signs with the operator key, prints
  `toBytes()` as hex followed by a newline. No Client is created; nothing is submitted.

## Verified
- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` exits 0, stdout is one hex line, stderr empty.
- Decoding the output with `Transaction.fromBytes` (throwaway script, not kept) gives:
  memo `invoice 42`, nodes `[0.0.3]`, tx ID `0.0.1001@1793000000.000000000`,
  transfers `0.0.1001: -1 ℏ`, `0.0.1002: 1 ℏ`, and the operator's public key
  verifies the signature. Output is deterministic (identical across runs).

## Notes
- npm skipped the postinstall scripts of protobufjs and esbuild (allowScripts not
  configured); everything above works without them.
- The repo has no `.gitignore`, so `node_modules/` shows as untracked; you may want to add one.
- Nothing was committed.
