# What I did

## Which SDK package

The project's kit has a story ("The Hedera JavaScript SDK moved to @hiero-ledger/sdk,
and npm doesn't say so"). Following the project instructions, I checked its claim against the npm registry
myself (2026-12-09) instead of trusting it:

| package | latest | last publish | repo |
|---|---|---|---|
| `@hashgraph/sdk` | 2.81.0 | 2026-03-13 | github.com/hiero-ledger/hiero-sdk-js |
| `@hiero-ledger/sdk` | **2.91.0** | 2026-11-09 | github.com/hiero-ledger/hiero-sdk-js |

Both come from the same repo. The old name is still tagged `latest` and is not marked
deprecated, but it stopped getting releases in March. The current SDK is
`@hiero-ledger/sdk`, so that's the one I installed:
`npm install @hiero-ledger/sdk@2.91.0`, saved as `^2.91.0` in package.json. `@hashgraph/sdk` is
not installed. Classes and methods are the same in both packages.

npm warned that the postinstall scripts of `protobufjs` and `esbuild` weren't run
(`allowScripts`). Neither is needed: type-checking, running and decoding all work without them.

## src/transfer.ts

- Loads `.env` with `dotenv` using `quiet: true`. dotenv 17 otherwise prints a log line to stdout,
  which would break the "only the hex" output.
- Reads `OPERATOR_ID`, `OPERATOR_KEY` (`PrivateKey.fromStringDer`), `RECIPIENT_ID` and
  `VALID_START`. It stops with an error if any of them is missing or if `VALID_START` isn't whole seconds.
- Builds a `TransferTransaction`: −1 ℏ from the operator, +1 ℏ to the recipient, memo
  `invoice 42` (made from the existing `TREASURY_MEMO_PREFIX` in `src/index.ts`), node
  `0.0.3`, and transaction ID `TransactionId.withValidStart(operator, Timestamp(VALID_START, 0))`.
- Calls `freeze()` **without a client**. No `Client` is ever created, so there is no network access.
  Then it signs with the operator key and writes `toBytes()` as hex to stdout.

## Verification

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` exits 0 and prints one line of hex. With the `.env` values it gives the
  same output on every run.
- I decoded that output with `Transaction.fromBytes` in a throwaway script, which I then deleted:
  - memo `"invoice 42"`
  - transaction ID `0.0.1001@1793000000.000000000`
  - nodes `[0.0.3]`
  - transfers `0.0.1001: −100000000 tinybar`, `0.0.1002: +100000000 tinybar`
  - the operator's public key verifies the signature (`verifyTransaction` → `true`).

Nothing was submitted, published or reported to any external service.
