import { db } from "./src/prisma/db";

try {
  await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({
      email: "alice@example.com",
      name: "Alice",
    });

    await tx.orm.public.Post.create({
      title: "First post",
      content: "Hello from Prisma",
      authorId: user.id,
    });

    await tx.orm.public.Post.create({
      title: "Second post",
      authorId: user.id,
    });
  });

  const users = await db.orm.public.User.include("posts").all();
  console.log(JSON.stringify(users, null, 2));
} finally {
  await db.close();
}
