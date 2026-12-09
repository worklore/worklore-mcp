import { randomUUID } from 'node:crypto';
import { db } from './src/prisma/db.js';

async function main() {
  const email = `alice-${randomUUID().slice(0, 8)}@example.com`;

  await db.orm.public.User.create({
    email,
    name: 'Alice',
    posts: (posts) =>
      posts.create([
        {
          title: 'First Post',
          content: 'Hello from Prisma 8!',
          published: true,
        },
        {
          title: 'Second Post',
          content: 'This one defaults to unpublished.',
        },
      ]),
  });

  const users = await db.orm.public.User.include('posts')
    .orderBy((u) => u.id.asc())
    .all();

  console.log(JSON.stringify(users, null, 2));
}

try {
  await main();
} finally {
  await db.close();
}
