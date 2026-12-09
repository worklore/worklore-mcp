import { db } from "./src/prisma/db";

try {
  let user = await db.orm.public.User
    .where({ email: "alice@example.com" })
    .first();

  if (user === null) {
    user = await db.orm.public.User.create({
      email: "alice@example.com",
      name: "Alice",
    });

    await db.orm.public.Post.create({
      title: "My first post",
      content: "This post is a draft.",
      authorId: user.id,
    });

    await db.orm.public.Post.create({
      title: "My second post",
      published: true,
      authorId: user.id,
    });
  }

  const users = await db.orm.public.User.include("posts").all();
  console.log(JSON.stringify(users, null, 2));
} finally {
  await db.close();
}
