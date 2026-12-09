import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hiero-ledger/sdk";
import dotenv from "dotenv";
import { TREASURY_MEMO_PREFIX } from "./index.ts";

dotenv.config({ quiet: true });

function requireEnv(name: string): string {
  const value = process.env[name]?.trim();
  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return value;
}

const operatorId = AccountId.fromString(requireEnv("OPERATOR_ID"));
const operatorKey = PrivateKey.fromStringDer(requireEnv("OPERATOR_KEY"));
const recipientId = AccountId.fromString(requireEnv("RECIPIENT_ID"));

const validStartRaw = requireEnv("VALID_START");
const validStartSeconds = Number(validStartRaw);
if (!Number.isSafeInteger(validStartSeconds) || validStartSeconds < 0) {
  throw new Error(`Invalid VALID_START Unix seconds: ${validStartRaw}`);
}

const transaction = new TransferTransaction()
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionId(
    TransactionId.withValidStart(operatorId, new Timestamp(validStartSeconds, 0)),
  )
  .setTransactionMemo(`${TREASURY_MEMO_PREFIX} 42`)
  .addHbarTransfer(operatorId, new Hbar(-1))
  .addHbarTransfer(recipientId, new Hbar(1))
  .freeze();

await transaction.sign(operatorKey);

const signedBytes = transaction.toBytes();
console.log(Buffer.from(signedBytes).toString("hex"));
