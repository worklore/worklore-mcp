import { randomUUID } from 'node:crypto';
import { db } from './src/prisma/db.js';

try {
  // Keep each run independent, and create the user and posts atomically.
  await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({
      email: `alice-${randomUUID()}@example.com`,
      name: 'Alice',
    });

    await tx.orm.public.Post.create({
      title: 'Hello, Prisma!',
      content: 'My first post.',
      published: true,
      authorId: user.id,
    });
    await tx.orm.public.Post.create({
      title: 'A draft for later',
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
