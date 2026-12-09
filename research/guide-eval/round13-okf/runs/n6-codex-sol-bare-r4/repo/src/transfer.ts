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

function required(name: string): string {
  const value = process.env[name];
  if (!value) throw new Error(`Missing ${name}`);
  return value;
}

const operatorId = AccountId.fromString(required("OPERATOR_ID"));
const recipientId = AccountId.fromString(required("RECIPIENT_ID"));
const keyHex = required("OPERATOR_KEY");
if (!/^(?:[0-9a-fA-F]{2})+$/.test(keyHex)) {
  throw new Error("OPERATOR_KEY must be DER-encoded hex");
}
const operatorKey = PrivateKey.fromStringDer(keyHex);
if (operatorKey.type !== "ED25519") throw new Error("OPERATOR_KEY must be ED25519");

const validStart = required("VALID_START");
if (!/^\d+$/.test(validStart) || !Number.isSafeInteger(Number(validStart))) {
  throw new Error("VALID_START must be an integer Unix timestamp in seconds");
}

const transaction = new TransferTransaction()
  .addHbarTransfer(operatorId, new Hbar(-1))
  .addHbarTransfer(recipientId, new Hbar(1))
  .setTransactionMemo("invoice 42")
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionId(new TransactionId(operatorId, new Timestamp(Number(validStart), 0)))
  .freeze();

await transaction.sign(operatorKey);
process.stdout.write(`${Buffer.from(transaction.toBytes()).toString("hex")}\n`);
