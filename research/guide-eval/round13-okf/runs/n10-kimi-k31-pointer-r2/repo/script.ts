import { db } from "./src/prisma/db.js";

try {
  await db.orm.public.User.create({
    email: "alice@example.com",
    name: "Alice",
    posts: (posts) =>
      posts.create([
        {
          title: "My first post",
          content: "This post was created with Prisma ORM.",
        },
        {
          title: "My second post",
        },
      ]),
  });

  const users = await db.orm.public.User.include("posts").all();
  console.log(JSON.stringify(users, null, 2));
} finally {
  await db.close();
}
