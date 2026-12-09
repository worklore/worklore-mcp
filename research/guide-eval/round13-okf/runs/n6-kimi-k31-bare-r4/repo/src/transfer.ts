import dotenv from "dotenv";
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hashgraph/sdk";

dotenv.config({ quiet: true });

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
const validStartSeconds = Number(requiredEnv("VALID_START"));

if (!Number.isSafeInteger(validStartSeconds)) {
  throw new Error("VALID_START must be an integer number of Unix seconds");
}

const transactionId = TransactionId.withValidStart(
  operatorId,
  new Timestamp(validStartSeconds, 0),
);
const oneHbar = Hbar.fromTinybars(100_000_000);

const transaction = new TransferTransaction()
  .setTransactionId(transactionId)
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionMemo("invoice 42")
  .addHbarTransfer(operatorId, oneHbar.negated())
  .addHbarTransfer(recipientId, oneHbar);

transaction.freeze();
await transaction.sign(operatorKey);

process.stdout.write(`${Buffer.from(transaction.toBytes()).toString("hex")}\n`);
