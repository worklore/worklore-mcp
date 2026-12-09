# What I did

## SDK choice: `@hiero-ledger/sdk` 2.91.0 (not `@hashgraph/sdk`)

The worklore kit in this repo has a story (`worklore-kit/libraries/the-hedera-javascript-sdk-moved-to-hiero-ledger-sdk-and-npm-d.md`)
saying the Hedera JS SDK moved to `@hiero-ledger/sdk`. I checked that against npm today rather than trusting it:

| package | latest | last modified | repo |
|---|---|---|---|
| `@hashgraph/sdk` | 2.81.0 | 2026-03-13 | github.com/hiero-ledger/hiero-sdk-js |
| `@hiero-ledger/sdk` | 2.91.0 | 2026-11-09 | github.com/hiero-ledger/hiero-sdk-js |

Same source repo, overlapping maintainers, and only the new name is still receiving releases, so
`@hashgraph/sdk` (still tagged `latest`, not deprecated) is the stale one. Installed
`@hiero-ledger/sdk@^2.91.0`; `npm ls @hashgraph/sdk` is empty.

## `src/transfer.ts`

- Loads `.env` via `dotenv` with `quiet: true` (dotenv 17 otherwise prints a banner to stdout); real
  environment variables take precedence over `.env`.
- Reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, `VALID_START`; fails clearly if any is missing,
  if `VALID_START` isn't whole Unix seconds, or if the DER key isn't ED25519.
- Builds a `TransferTransaction`: −1 ℏ from the operator, +1 ℏ to the recipient, memo `invoice 42`,
  node `0.0.3`, transaction ID `TransactionId.withValidStart(operator, VALID_START)`; freezes it
  offline (no client/network), signs with the operator key, prints only the hex of `toBytes()`.

## Verification

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` prints one line of hex and nothing else; output is deterministic.
- Decoding that output with `Transaction.fromBytes` gave: memo `invoice 42`, txid
  `0.0.1001@1793000000.000000000`, nodes `[0.0.3]`, transfers `0.0.1001 -1 ℏ`, `0.0.1002 1 ℏ`,
  and the operator public key verifies the signature.
- Overriding `VALID_START` in the environment changes the output, so env values win over `.env`.

Nothing was submitted to any network. Note: npm warned that `protobufjs` and `esbuild` install
scripts aren't covered by `allowScripts`; the script works without them.
