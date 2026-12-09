# What I did

## SDK: `@hiero-ledger/sdk` 2.91.0, not `@hashgraph/sdk`

The worklore kit in this repo has a story saying the Hedera JS SDK moved to
`@hiero-ledger/sdk`. I checked that against npm on 2026-12-09 before using it:

| package | latest | last publish | repo |
|---|---|---|---|
| `@hashgraph/sdk` | 2.81.0 | 2026-03-13 | hiero-ledger/hiero-sdk-js |
| `@hiero-ledger/sdk` | 2.91.0 | 2026-11-09 | hiero-ledger/hiero-sdk-js |

Both come from the same repo. `@hashgraph/sdk` is still tagged `latest` and isn't
marked deprecated, but it stopped getting releases in March. The current SDK is
`@hiero-ledger/sdk`, so I installed that one (`^2.91.0`). Only that SDK is installed.

## `src/transfer.ts`

- Loads `.env` with dotenv (`quiet: true`, so nothing but the hex goes to stdout).
- Reads `OPERATOR_ID`, `OPERATOR_KEY` (`PrivateKey.fromStringDer`), `RECIPIENT_ID`
  and `VALID_START`. A missing variable is an error, and so is a `VALID_START`
  that isn't whole Unix seconds.
- Builds a `TransferTransaction` that sends -1 ℏ from the operator and +1 ℏ to the
  recipient. It sets the memo `invoice 42` (made from the existing
  `TREASURY_MEMO_PREFIX`), node `0.0.3`, and
  `TransactionId.withValidStart(operator, new Timestamp(VALID_START, 0))`.
- Calls `freeze()` without a `Client`, so it never touches the network. Then it
  signs with the operator key and prints `toBytes()` as one line of hex.

Run it with `npx tsx src/transfer.ts` (or `npm run transfer`).

## Checks

- `npx tsc --noEmit` passes.
- The script prints one line, and it's all hex.
- I decoded the output with `Transaction.fromBytes` in a throwaway script, since
  deleted. It is a `TransferTransaction` with memo `invoice 42`, transaction ID
  `0.0.1001@1793000000.000000000`, node `[0.0.3]`, and transfers
  `0.0.1001 -1 ℏ` and `0.0.1002 +1 ℏ`.
- `publicKey.verifyTransaction` returns `true` for the operator key.
- Two runs give the same bytes, because ED25519 signing is deterministic.

## Other changes

- `package.json` and `package-lock.json` now include the new dependency.
- Added `.gitignore` with `node_modules/`.
- npm warned that the `protobufjs` and `esbuild` postinstall scripts did not run.
  The script and the type check both work without them.
- Nothing was submitted, published or reported anywhere, and nothing was committed.
