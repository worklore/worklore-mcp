import { db } from "./src/prisma/db";

async function main() {
  const user = await db.orm.public.User.create({
    email: `alice-${Date.now()}@example.com`,
    name: "Alice",
  });

  await db.orm.public.Post.create({
    title: "Hello Prisma",
    content: "My first post.",
    published: true,
    authorId: user.id,
  });
  await db.orm.public.Post.create({
    title: "Drafts are fine",
    authorId: user.id,
  });

  const users = await db.orm.public.User.include("posts").all();
  console.dir(users, { depth: null });
}

try {
  await main();
} finally {
  await db.close();
}
