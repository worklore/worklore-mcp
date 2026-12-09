import { db } from "./src/prisma/db";

try {
  // Create one user and two posts atomically.
  await db.transaction(async (tx) => {
    // Timestamped email so the script can be run repeatedly (email is unique).
    const user = await tx.orm.public.User.create({
      email: `alice+${Date.now()}@example.com`,
      name: "Alice",
    });

    await tx.orm.public.Post.create({
      title: "Hello, Prisma 8",
      content: "My first post.",
      published: true,
      authorId: user.id,
    });
    await tx.orm.public.Post.create({
      title: "A draft",
      authorId: user.id, // content omitted (null), published defaults to false
    });
  });

  // Every user together with their posts.
  const users = await db.orm.public.User
    .include("posts", (posts) => posts.orderBy((p) => p.id.asc()))
    .orderBy((u) => u.id.asc())
    .all();

  console.dir(users, { depth: null });
} finally {
  await db.close();
}
