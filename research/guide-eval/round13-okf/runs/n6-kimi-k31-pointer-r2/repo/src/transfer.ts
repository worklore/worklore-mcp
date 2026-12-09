import { config } from "dotenv";
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hiero-ledger/sdk";

config({ quiet: true });

function requiredEnv(name: string): string {
  const value = process.env[name];
  if (value === undefined || value.length === 0) {
    throw new Error(`${name} is required`);
  }
  return value;
}

const operatorId = AccountId.fromString(requiredEnv("OPERATOR_ID"));
const operatorKey = PrivateKey.fromStringDer(requiredEnv("OPERATOR_KEY"));
const recipientId = AccountId.fromString(requiredEnv("RECIPIENT_ID"));
const validStartSeconds = Number(requiredEnv("VALID_START"));

if (!Number.isSafeInteger(validStartSeconds) || validStartSeconds < 0) {
  throw new Error("VALID_START must be a non-negative integer in Unix seconds");
}

const transactionId = TransactionId.withValidStart(
  operatorId,
  new Timestamp(validStartSeconds, 0),
);

const transaction = new TransferTransaction()
  .setTransactionId(transactionId)
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .addHbarTransfer(operatorId, new Hbar(-1))
  .addHbarTransfer(recipientId, new Hbar(1))
  .setTransactionMemo("invoice 42");

transaction.freeze();
await transaction.sign(operatorKey);

process.stdout.write(`${Buffer.from(transaction.toBytes()).toString("hex")}\n`);
