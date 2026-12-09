# Offline Hedera transfer

Installed and pinned `@hiero-ledger/sdk` 2.91.0, the current npm version checked during this task, and added `package-lock.json`. The matching worklore story applies because this project uses TypeScript and needs the Hedera SDK. npm confirmed the current SDK is published under `@hiero-ledger/sdk`; the older `@hashgraph/sdk` remains at 2.81.0.

Added `src/transfer.ts`. Run it with:

```sh
npx tsx src/transfer.ts
```

It loads `.env`, reads the four required environment variables, parses the DER-encoded ED25519 operator key, and builds a transfer of 1 hbar from the operator to the recipient. It sets memo `invoice 42`, node `0.0.3`, and an operator transaction ID with `VALID_START` seconds and zero nanoseconds. It freezes and signs locally, printing only the signed transaction bytes as hex followed by a newline. No client is created and nothing is submitted to a network.

Added `.gitignore` entries for dependencies, the local npm cache, and `.env`.

Validation completed:

- `npx tsc --noEmit` passed.
- Ran the script using the provided test environment; stdout contained exactly one hex line.
- Decoded the output and checked the sender, recipient, tinybar amounts, memo, node, transaction ID, and valid-start timestamp.
- Cryptographically verified the signature with the operator public key.

Temporary signed output was removed after validation. Environment values and signed bytes are not included in this document.
