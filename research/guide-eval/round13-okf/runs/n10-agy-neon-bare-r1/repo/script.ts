import { db } from './src/prisma/db';

async function main() {
  const baseEmail = 'alice@example.com';
  const existing = await db.orm.public.User.where({ email: baseEmail }).first();
  const email = existing
    ? `alice+${Date.now()}-${Math.random().toString(36).slice(2, 6)}@example.com`
    : baseEmail;

  await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({
      email,
      name: 'Alice',
    });

    await tx.orm.public.Post.create({
      authorId: user.id,
      title: 'First post',
      content: 'Hello from Prisma 8!',
    });

    await tx.orm.public.Post.create({
      authorId: user.id,
      title: 'Second post',
      published: true,
    });
  });

  const users = await db.orm.public.User.include('posts').all();
  console.log(JSON.stringify(users, null, 2));
}

try {
  await main();
} finally {
  await db.close();
}
