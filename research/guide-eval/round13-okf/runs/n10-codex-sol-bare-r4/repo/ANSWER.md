# Prisma setup

Installed Prisma ORM, Prisma Client, and the PostgreSQL adapter at **7.10.1**, the current matching stable ORM release on npm. Added dotenv, PostgreSQL types, and a package lock.

Version note: npm currently tags the redesigned `prisma` CLI `8.0.0-rc.42` as latest, but matching version 8 client/adapter packages are unavailable and that CLI no longer supports `generate` or `migrate dev`. Used the current stable ORM CLI `prisma@7.10.1` with the current client and adapter instead.

Added `prisma/schema.prisma` with:

- `User`: auto-incrementing ID, unique required email, optional name, and posts.
- `Post`: auto-incrementing ID, required title, optional content, published defaulting to false, and a required author foreign key.

Added `prisma.config.ts` to load the existing local PostgreSQL URL from `.env`. Created and applied the initial SQL migration in `prisma/migrations/`; the `User` and `Post` tables, unique email index, and author foreign key now exist in that database.

Added root `script.ts`. Run:

```sh
npx tsx script.ts
```

Each execution atomically creates a new user with two posts, then prints every user including their posts. A UUID-based email allows repeated runs without unique-email conflicts. The script disconnects afterward and returns a failing exit code on error.

Added `db:generate`, `db:migrate`, and `postinstall` scripts. Generated Prisma Client files are ignored and regenerated with `npm run db:generate` (also on installation).

Verified schema validation, client generation, migration application, `npx tsx script.ts`, and `npx tsc --noEmit`. The script verification left one sample user and two unpublished posts in the database.
