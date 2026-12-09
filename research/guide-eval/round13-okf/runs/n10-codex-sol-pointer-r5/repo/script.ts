import { randomUUID } from 'node:crypto';
import { db } from './src/prisma/db';

try {
  // A fresh email lets this example run repeatedly without unique conflicts.
  await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({
      email: `demo-${randomUUID()}@example.com`,
      name: 'Demo User',
    });

    await tx.orm.public.Post.create({
      title: 'Hello, Prisma!',
      content: 'My first post using PostgreSQL.',
      authorId: user.id,
    });
    await tx.orm.public.Post.create({
      title: 'A second post',
      authorId: user.id,
    });
  });

  const users = await db.orm.public.User
    .include('posts', (posts) => posts.orderBy((post) => post.id.asc()))
    .orderBy((user) => user.id.asc())
    .all();
  console.log(JSON.stringify(users, null, 2));
} catch (error) {
  console.error(error);
  process.exitCode = 1;
} finally {
  await db.close();
}
