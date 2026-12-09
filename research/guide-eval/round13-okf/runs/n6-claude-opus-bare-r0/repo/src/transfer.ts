import { config } from "dotenv";
import {
    AccountId,
    Hbar,
    PrivateKey,
    Timestamp,
    TransactionId,
    TransferTransaction,
} from "@hiero-ledger/sdk";

// quiet: dotenv 17 can log a banner, and stdout must contain only the hex.
config({ quiet: true });

function requireEnv(name: string): string {
    const value = process.env[name];
    if (value === undefined || value.trim() === "") {
        throw new Error(`Missing required environment variable ${name}`);
    }
    return value.trim();
}

const operatorId = AccountId.fromString(requireEnv("OPERATOR_ID"));
const operatorKey = PrivateKey.fromStringDer(requireEnv("OPERATOR_KEY"));
const recipientId = AccountId.fromString(requireEnv("RECIPIENT_ID"));

const validStartRaw = requireEnv("VALID_START");
if (!/^\d+$/.test(validStartRaw)) {
    throw new Error(`VALID_START must be a whole number of Unix seconds, got "${validStartRaw}"`);
}
const validStart = new Timestamp(Number(validStartRaw), 0);

const amount = new Hbar(1);

const transaction = new TransferTransaction()
    .addHbarTransfer(operatorId, amount.negated())
    .addHbarTransfer(recipientId, amount)
    .setTransactionMemo("invoice 42")
    .setNodeAccountIds([AccountId.fromString("0.0.3")])
    .setTransactionId(TransactionId.withValidStart(operatorId, validStart))
    .freeze();

const signed = await transaction.sign(operatorKey);

process.stdout.write(Buffer.from(signed.toBytes()).toString("hex") + "\n");
