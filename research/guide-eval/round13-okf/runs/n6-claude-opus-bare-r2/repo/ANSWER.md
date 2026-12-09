# What I did

## SDK dependency

The Hedera JavaScript SDK moved to the Hiero project (Linux Foundation). Its npm package is now
**`@hiero-ledger/sdk`**. The old `@hashgraph/sdk` name stopped getting releases at 2.81.0
(March 2026), and its README now says to install `@hiero-ledger/sdk`. Both names come from the same
repository (`hiero-ledger/hiero-sdk-js`).

- Installed `@hiero-ledger/sdk@2.91.0`, which was npm's `latest` on 2026-12-09. I pinned the exact
  version because this code signs transactions, so an upgrade should be a deliberate choice.
- `package.json` and the new `package-lock.json` changed. Nothing else in the project changed.
- npm skipped the postinstall scripts of `protobufjs` and `esbuild` because they are not on the
  allowlist. Everything below still works without them, so I did not approve them.

## `src/transfer.ts`

Run it with `npx tsx src/transfer.ts` (or `npm run transfer`).

1. It loads `.env` with dotenv using `quiet: true`. Without that, dotenv 17 prints a banner to
   stdout, which would corrupt the output.
2. It reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID` and `VALID_START` and stops with an error
   if any of them is missing.
   - The key is parsed with `PrivateKey.fromStringDer` and must be ED25519.
   - `VALID_START` must be whole Unix seconds.
3. It builds a `TransferTransaction` with these settings:
   - −1 ℏ from the operator and +1 ℏ to the recipient
   - memo `invoice 42`
   - node account IDs `[0.0.3]`
   - transaction ID `TransactionId.withValidStart(operator, Timestamp(VALID_START, 0))`
4. It calls `freeze()` without a `Client`. No client or network is created, so the script works
   offline.
5. It signs with the operator key and prints only `toBytes()` as hex, plus a trailing newline.

## Verification

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` exits 0 and prints one hex line. Two runs gave identical output.
- I decoded that output with `Transaction.fromBytes` in a temporary script, which I have since
  deleted. It showed:
  - a `TransferTransaction` with transaction ID `0.0.1001@1793000000.000000000`
  - node `0.0.3` and memo `"invoice 42"`
  - transfers of 0.0.1001 → −100000000 tinybar and 0.0.1002 → +100000000 tinybar
  - `publicKey.verifyTransaction(tx) === true` for the operator key
- Nothing was submitted to any network.

## Notes

- The transaction fee and valid duration use the SDK defaults, because the task did not specify
  them.
- There is no `.gitignore`, so `node_modules/` shows as untracked. You will probably want to add
  one. I left it alone because the task did not ask for it.
