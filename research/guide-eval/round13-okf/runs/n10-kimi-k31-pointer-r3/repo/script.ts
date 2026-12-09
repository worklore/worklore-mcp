import { randomUUID } from 'node:crypto';
import { db } from './src/prisma/db.js';

try {
  const user = await db.orm.public.User.create({
    email: `alice-${randomUUID()}@example.com`,
    name: 'Alice',
  });

  await db.orm.public.Post.create({
    title: 'My first post',
    content: 'This is my first post.',
    authorId: user.id,
  });

  await db.orm.public.Post.create({
    title: 'My second post',
    authorId: user.id,
  });

  const users = await db.orm.public.User.include('posts').all();
  console.log(JSON.stringify(users, null, 2));
} finally {
  await db.close();
}
