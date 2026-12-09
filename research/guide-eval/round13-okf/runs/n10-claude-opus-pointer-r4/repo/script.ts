import { db } from './src/prisma/db';

try {
  // Create one user and two posts atomically. The email carries a timestamp so the
  // script can be re-run without hitting the unique constraint on User.email.
  const user = await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({
      email: `alice+${Date.now()}@example.com`,
      name: 'Alice',
    });
    await tx.orm.public.Post.create({
      authorId: user.id,
      title: 'Hello, Prisma',
      content: 'My first post.',
      published: true,
    });
    await tx.orm.public.Post.create({
      authorId: user.id,
      title: 'A draft',
    });
    return user;
  });
  console.log('Created user:', user);

  const users = await db.orm.public.User.include('posts').all();
  console.log('All users with their posts:');
  console.dir(users, { depth: null });
} finally {
  await db.close();
}
