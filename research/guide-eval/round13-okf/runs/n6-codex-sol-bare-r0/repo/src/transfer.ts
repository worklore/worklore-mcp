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

function required(name: string): string {
  const value = process.env[name]?.trim();
  if (!value) throw new Error(`Missing environment variable: ${name}`);
  return value;
}

const operatorId = AccountId.fromString(required("OPERATOR_ID"));
const recipientId = AccountId.fromString(required("RECIPIENT_ID"));
const operatorKey = PrivateKey.fromStringDer(required("OPERATOR_KEY"));
if (operatorKey.type !== "ED25519") {
  throw new Error("OPERATOR_KEY must be an ED25519 private key");
}

const validStart = required("VALID_START");
if (!/^\d+$/.test(validStart) || !Number.isSafeInteger(Number(validStart))) {
  throw new Error("VALID_START must be nonnegative integer Unix seconds");
}

const transaction = new TransferTransaction()
  .addHbarTransfer(operatorId, new Hbar(-1))
  .addHbarTransfer(recipientId, new Hbar(1))
  .setTransactionMemo("invoice 42")
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionId(
    TransactionId.withValidStart(operatorId, new Timestamp(Number(validStart), 0)),
  )
  .freeze();

await transaction.sign(operatorKey);
process.stdout.write(Buffer.from(transaction.toBytes()).toString("hex") + "\n");
