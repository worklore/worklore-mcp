# What I did

## SDK package: `@hiero-ledger/sdk@2.91.0`

The Hedera JavaScript SDK was moved from the `hashgraph` GitHub org to Hiero (Linux Foundation),
and it is now published on npm as **`@hiero-ledger/sdk`**. The old name, `@hashgraph/sdk`, is
built from the same repo (`hiero-ledger/hiero-sdk-js`), but its last release was 2.81.0
(March 2026), and its README now says to `npm install @hiero-ledger/sdk`. On 2026-12-08 the
current `latest` was **2.91.0**. I pinned that exact version in `package.json`
(`npm install --save-exact`), and `package-lock.json` records it. The import is
`from "@hiero-ledger/sdk"`.

## `src/transfer.ts`

Run it with `npx tsx src/transfer.ts` (or `npm run transfer`).

- Loads `.env` with dotenv, using `quiet: true`. dotenv v17 otherwise prints a banner to stdout,
  which would break the "only the hex" output.
- Reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID` and `VALID_START`, and exits with an error
  if any is missing. `VALID_START` must be a whole number of Unix seconds.
- Parses the key with `PrivateKey.fromStringED25519`, which accepts the DER hex and refuses
  any key that is not ED25519.
- Builds a `TransferTransaction`: −1 ℏ from the operator and +1 ℏ to the recipient, memo
  `invoice 42` (built from the existing `TREASURY_MEMO_PREFIX` in `src/index.ts`), node IDs
  `[0.0.3]`, and transaction ID `TransactionId.withValidStart(operator, new Timestamp(VALID_START, 0))`.
- Calls `freeze()` **without a `Client`**. Because the node and transaction ID are set
  explicitly, no network or client is needed. Nothing is submitted, and no connection is opened.
- Signs with the operator key and writes `hex(signed.toBytes())` plus a newline to stdout,
  with nothing else.

Defaults I left unchanged: max transaction fee 1 ℏ, valid duration 120 s.

## Verification

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` prints one hex line. The output is the same on every run, as
  expected for ED25519 with fixed inputs.
- I decoded the output with `Transaction.fromBytes` in a throwaway script (since deleted). It shows:
  transaction ID `0.0.1001@1793000000.000000000`, nodes `[0.0.3]`, memo `"invoice 42"`,
  transfers `0.0.1001: -100000000 tinybar`, `0.0.1002: +100000000 tinybar`, and
  `publicKey.verifyTransaction(tx) === true`.

## Other changes

- Added `.gitignore` with `node_modules/`.
- npm did not run the postinstall scripts for `protobufjs` and `esbuild` because of the
  allowScripts policy. Neither is needed here: tsx and the SDK both work without them.
