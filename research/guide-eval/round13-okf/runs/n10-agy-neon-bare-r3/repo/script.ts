import { randomUUID } from 'node:crypto';
import { db } from './src/prisma/db.js';

try {
  const suffix = randomUUID().slice(0, 8);
  await db.orm.public.User.create({
    email: `alice-${suffix}@example.com`,
    name: 'Alice',
    posts: (posts) =>
      posts.create([
        {
          title: 'First Post',
          content: 'Hello from Prisma ORM 8!',
          published: true,
        },
        {
          title: 'Second Post',
        },
      ]),
  });

  const users = await db.orm.public.User.include('posts').all();
  console.log(JSON.stringify(users, null, 2));
} finally {
  await db.close();
}
