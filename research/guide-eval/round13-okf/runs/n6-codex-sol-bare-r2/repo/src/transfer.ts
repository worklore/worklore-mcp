import dotenv from "dotenv";
import {
  AccountId,
  Hbar,
  PrivateKey,
  TransactionId,
  TransferTransaction,
} from "@hashgraph/sdk";

// Keep stdout reserved for the signed transaction hex.
dotenv.config({ quiet: true });

function required(name: string): string {
  const value = process.env[name]?.trim();
  if (!value) throw new Error(`Missing environment variable: ${name}`);
  return value;
}

const operatorId = AccountId.fromString(required("OPERATOR_ID"));
const recipientId = AccountId.fromString(required("RECIPIENT_ID"));
const operatorKey = PrivateKey.fromStringDer(required("OPERATOR_KEY"));
if (operatorKey.type !== "ED25519") throw new Error("OPERATOR_KEY must be ED25519");

const validStart = required("VALID_START");
if (!/^\d+$/.test(validStart)) {
  throw new Error("VALID_START must be non-negative integer Unix seconds");
}

const transaction = new TransferTransaction()
  .addHbarTransfer(operatorId, new Hbar(-1))
  .addHbarTransfer(recipientId, new Hbar(1))
  .setTransactionMemo("invoice 42")
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionId(TransactionId.fromString(`${operatorId}@${validStart}.000000000`))
  .freeze();

const signed = await transaction.sign(operatorKey);
process.stdout.write(`${Buffer.from(signed.toBytes()).toString("hex")}\n`);
