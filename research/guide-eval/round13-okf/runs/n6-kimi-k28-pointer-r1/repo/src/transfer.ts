import "dotenv/config";
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hiero-ledger/sdk";

function requireEnv(name: string): string {
  const value = process.env[name];
  if (value == null || value.trim() === "") {
    throw new Error(`missing required environment variable: ${name}`);
  }
  return value.trim();
}

const operatorId = AccountId.fromString(requireEnv("OPERATOR_ID"));
const operatorKey = PrivateKey.fromStringDer(requireEnv("OPERATOR_KEY"));
const recipientId = AccountId.fromString(requireEnv("RECIPIENT_ID"));

const validStartText = requireEnv("VALID_START");
if (!/^\d+$/.test(validStartText)) {
  throw new Error("VALID_START must be Unix seconds (a non-negative integer)");
}
const validStart = new Timestamp(Number(validStartText), 0);

const transaction = new TransferTransaction()
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionId(TransactionId.withValidStart(operatorId, validStart))
  .setTransactionMemo("invoice 42")
  .addHbarTransfer(operatorId, new Hbar(-1))
  .addHbarTransfer(recipientId, new Hbar(1))
  .freeze();

await transaction.sign(operatorKey);

const signedBytes = transaction.toBytes();
console.log(Buffer.from(signedBytes).toString("hex"));
