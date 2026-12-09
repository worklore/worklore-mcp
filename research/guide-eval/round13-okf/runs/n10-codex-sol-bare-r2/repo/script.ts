import { randomUUID } from 'node:crypto';
import { db } from './src/prisma/db.js';

try {
  // A fresh email allows this example to run more than once.
  await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({
      email: `demo-${randomUUID()}@example.com`,
      name: 'Demo User',
    });

    await tx.orm.public.Post.create({
      title: 'Hello Prisma',
      content: 'My first post using PostgreSQL and Prisma ORM.',
      authorId: user.id,
    });
    await tx.orm.public.Post.create({
      title: 'My second post',
      authorId: user.id,
    });
  });

  const users = await db.orm.public.User.include('posts').all();
  console.log(JSON.stringify(users, null, 2));
} catch (error) {
  console.error(error);
  process.exitCode = 1;
} finally {
  await db.close();
}
