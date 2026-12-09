# Prisma setup

- Installed Prisma CLI and Prisma Client 7.10.1, the current matching stable npm releases, plus `@prisma/adapter-pg` and `dotenv`.
- Added `prisma/schema.prisma` with:
  - `User`: an auto-incrementing ID, unique required email, optional name, and related posts.
  - `Post`: an auto-incrementing ID, required title, optional content, `published` defaulting to `false`, and a required author relation to `User`.
- Added `prisma.config.ts`, which loads `DATABASE_URL` from `.env` for Prisma commands.
- Created and applied migration `20261209075508_init`. The `User` and `Post` tables, unique email index, default published value, and author foreign key now exist in the local PostgreSQL database.
- Generated Prisma Client into `generated/prisma`.
- Added `script.ts`. It uses the PostgreSQL adapter, creates Alice with two posts on the first run, then retrieves and prints every user with their posts. The upsert makes subsequent runs safe without deleting data or creating duplicate posts.

Run the script with:

```sh
npx tsx script.ts
```

Verified successfully with `npx prisma migrate dev --name init`, `npx prisma generate`, `npx tsc --noEmit`, and `npx tsx script.ts`. The script printed Alice and both posts; the second post had `content: null` and `published: false`.
