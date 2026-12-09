import "dotenv/config";
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hiero-ledger/sdk";

function required(name: string): string {
  const value = process.env[name]?.trim();
  if (!value) throw new Error(`Missing environment variable: ${name}`);
  return value;
}

const operator = AccountId.fromString(required("OPERATOR_ID"));
const key = PrivateKey.fromStringDer(required("OPERATOR_KEY"));
const recipient = AccountId.fromString(required("RECIPIENT_ID"));
const validStartText = required("VALID_START");
const validStart = Number(validStartText);
if (!/^\d+$/.test(validStartText) || !Number.isSafeInteger(validStart)) {
  throw new Error("VALID_START must be a nonnegative safe integer in Unix seconds");
}

const transaction = new TransferTransaction()
  .addHbarTransfer(operator, new Hbar(-1))
  .addHbarTransfer(recipient, new Hbar(1))
  .setTransactionMemo("invoice 42")
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionId(
    TransactionId.withValidStart(operator, new Timestamp(validStart, 0)),
  )
  .freeze();

await transaction.sign(key);
console.log(Buffer.from(transaction.toBytes()).toString("hex"));
