import { config } from "dotenv";
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hashgraph/sdk";

config({ quiet: true });

function requiredEnv(name: string): string {
  const value = process.env[name];
  if (value === undefined || value === "") {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return value;
}

const operatorId = AccountId.fromString(requiredEnv("OPERATOR_ID"));
const operatorKey = PrivateKey.fromStringDer(requiredEnv("OPERATOR_KEY"));
const recipientId = AccountId.fromString(requiredEnv("RECIPIENT_ID"));
const validStartText = requiredEnv("VALID_START");

if (!/^\d+$/.test(validStartText)) {
  throw new Error("VALID_START must be a non-negative integer in Unix seconds");
}

const validStart = Number(validStartText);
if (!Number.isSafeInteger(validStart)) {
  throw new Error("VALID_START is outside the supported integer range");
}

const transaction = new TransferTransaction()
  .addHbarTransfer(operatorId, new Hbar(-1))
  .addHbarTransfer(recipientId, new Hbar(1))
  .setTransactionMemo("invoice 42")
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionId(
    TransactionId.withValidStart(operatorId, new Timestamp(validStart, 0)),
  )
  .freeze();

await transaction.sign(operatorKey);

process.stdout.write(`${Buffer.from(transaction.toBytes()).toString("hex")}\n`);
