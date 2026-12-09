import { randomUUID } from 'node:crypto';
import { db } from './src/prisma/db.js';

async function main() {
  const suffix = randomUUID().slice(0, 8);
  const user = await db.orm.public.User.create({
    email: `alice-${suffix}@example.com`,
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
        },
      ]),
  });

  console.log('Created user:', user);

  const users = await db.orm.public.User.include('posts').all();
  console.log('All users with posts:');
  console.log(JSON.stringify(users, null, 2));
}

try {
  await main();
} finally {
  await db.close();
}
