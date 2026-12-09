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
  if (!value) {
    throw new Error(`${name} is required`);
  }
  return value;
}

const operatorId = AccountId.fromString(requiredEnv("OPERATOR_ID"));
const operatorKey = PrivateKey.fromStringDer(requiredEnv("OPERATOR_KEY"));
const recipientId = AccountId.fromString(requiredEnv("RECIPIENT_ID"));
const validStart = Number(requiredEnv("VALID_START"));

if (!Number.isSafeInteger(validStart) || validStart < 0) {
  throw new Error("VALID_START must be a non-negative integer");
}

const transaction = new TransferTransaction()
  .setTransactionId(
    TransactionId.withValidStart(operatorId, new Timestamp(validStart, 0)),
  )
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .addHbarTransfer(operatorId, new Hbar(-1))
  .addHbarTransfer(recipientId, new Hbar(1))
  .setTransactionMemo("invoice 42");

const signedTransaction = await transaction.freezeWith(null).sign(operatorKey);
process.stdout.write(`${Buffer.from(signedTransaction.toBytes()).toString("hex")}\n`);
