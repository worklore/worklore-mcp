import { randomUUID } from 'node:crypto';
import { db } from './src/prisma/db';

async function main() {
  const email = `alice+${randomUUID().slice(0, 8)}@example.com`;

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
          title: 'Draft Post',
        },
      ]),
  });

  const users = await db.orm.public.User.include('posts').all();
  console.log(JSON.stringify(users, null, 2));
}

try {
  await main();
} finally {
  await db.close();
}
