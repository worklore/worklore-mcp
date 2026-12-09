import "dotenv/config";
import {
    AccountId,
    Hbar,
    PrivateKey,
    Timestamp,
    TransactionId,
    TransferTransaction,
} from "@hashgraph/sdk";

const NODE_ACCOUNT_ID = new AccountId(0, 0, 3);
const ONE_HBAR_IN_TINYBARS = 100_000_000;

function requireEnv(name: string): string {
    const value = process.env[name];
    if (value == null || value === "") {
        throw new Error(`missing required environment variable: ${name}`);
    }
    return value;
}

function parseValidStart(value: string): Timestamp {
    if (!/^\d+$/.test(value)) {
        throw new Error("VALID_START must be a non-negative integer of Unix seconds");
    }
    const seconds = Number(value);
    if (!Number.isSafeInteger(seconds)) {
        throw new Error("VALID_START is out of range");
    }
    return new Timestamp(seconds, 0);
}

async function main(): Promise<void> {
    const operatorId = AccountId.fromString(requireEnv("OPERATOR_ID"));
    const operatorKey = PrivateKey.fromStringED25519(requireEnv("OPERATOR_KEY"));
    const recipientId = AccountId.fromString(requireEnv("RECIPIENT_ID"));
    const validStart = parseValidStart(requireEnv("VALID_START"));

    const transaction = new TransferTransaction()
        .setTransactionId(TransactionId.withValidStart(operatorId, validStart))
        .setNodeAccountIds([NODE_ACCOUNT_ID])
        .setTransactionMemo("invoice 42")
        .addHbarTransfer(operatorId, Hbar.fromTinybars(-ONE_HBAR_IN_TINYBARS))
        .addHbarTransfer(recipientId, Hbar.fromTinybars(ONE_HBAR_IN_TINYBARS))
        .freeze();

    await transaction.sign(operatorKey);

    const signedBytes = await transaction.toBytesAsync();
    process.stdout.write(`${Buffer.from(signedBytes).toString("hex")}\n`);
}

main().catch((error: unknown) => {
    console.error(error instanceof Error ? error.message : error);
    process.exit(1);
});
