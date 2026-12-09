import "dotenv/config";
import { randomUUID } from "node:crypto";
import { PrismaPg } from "@prisma/adapter-pg";
import { PrismaClient } from "./generated/prisma/client";

const connectionString = process.env.DATABASE_URL;
if (!connectionString) throw new Error("DATABASE_URL must be set in .env");

const prisma = new PrismaClient({
  adapter: new PrismaPg({ connectionString }),
});

async function main() {
  await prisma.user.create({
    data: {
      email: `demo-${randomUUID()}@example.com`,
      name: "Demo User",
      posts: {
        create: [
          { title: "My first post", content: "Hello from Prisma!" },
          { title: "My second post" },
        ],
      },
    },
  });

  const users = await prisma.user.findMany({
    include: { posts: { orderBy: { id: "asc" } } },
    orderBy: { id: "asc" },
  });
  console.dir(users, { depth: null });
}

main()
  .catch((error) => {
    console.error(error);
    process.exitCode = 1;
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
