# Prisma ORM Setup Summary

## 1. Installed Current Prisma ORM from npm

- Installed the current `latest` Prisma CLI (`prisma@8.0.0-rc.42`) and initialized Prisma 8 for PostgreSQL with PSL authoring:
  ```bash
  npm install -D prisma@latest
  npx prisma orm init --yes --target postgres --authoring psl
  ```
- This installed the Prisma 8 PostgreSQL runtime and platform packages (`@prisma/orm-postgres@8.0.0-rc.28`, `@prisma/orm-family-sql@8.0.0-rc.28`, `@prisma/orm-framework@8.0.0-rc.28`, `@prisma/orm-target-postgres@8.0.0-rc.28`, `@prisma/orm-toolchain@8.0.0-rc.28`), along with `pg`, `@types/pg`, `dotenv`, and `temporal-polyfill`, and added `"contract:emit": "prisma contract emit"` to `package.json`.

## 2. Configured Prisma for Local PostgreSQL

- Updated `prisma.config.ts` to use `postgres17` and `postgresDriver` required capabilities (matching the local PostgreSQL 17.11 server configured in `.env`), loading `DATABASE_URL` via `import 'dotenv/config'`.
- `src/prisma/db.ts` instantiates and exports the typed `contract` and lazy PostgreSQL client `db` via `postgres({ contract, url: process.env['DATABASE_URL']! })`.

## 3. Modeled Users and Posts & Emitted Contract

Defined the `User` and `Post` models in `src/prisma/contract.prisma`:

- `User`: autoincrementing `id`, unique `email`, optional `name`, and `posts Post[]` relation.
- `Post`: autoincrementing `id`, `title`, optional `content`, `published` (`Boolean @default(false)`), `authorId`, and `author User` relation referencing `User.id`.

Emitted the contract artifacts (`src/prisma/contract.json` and `src/prisma/contract.d.ts`) with:

```bash
npx prisma contract emit
```

## 4. Created Database Tables

Planned and applied the initial migration against the local PostgreSQL database in `.env`, then verified the live schema and contract signature:

```bash
npx prisma migration plan --name init
npx prisma db migrate
npx prisma db verify
```

This created `public."User"` (with primary key and `User_email_key` unique constraint) and `public."Post"` (with primary key, `published` defaulting to `false`, `Post_authorId_fkey` foreign key to `public."User"("id")`, and index on `"authorId"`), recorded the migration under `migrations/app/20261209T0450_init`, signed the database, and advanced the `db` ref.

## 5. Added and Verified `script.ts`

Created `script.ts` at the project root using the Prisma 8 ORM client (`db.orm.public.User`):

- Creates a user (with a unique email per run so repeated runs succeed cleanly) together with two nested posts via `posts: (posts) => posts.create([...])` (one published, one relying on the `published = false` default).
- Queries all users with their posts via `db.orm.public.User.include('posts').orderBy((u) => u.id.asc()).all()` and prints the result as formatted JSON.
- Closes the connection pool in a `finally` block (`await db.close()`) so the script exits cleanly.

## Verification

- `npx tsc --noEmit` — passed with no type errors.
- `npx tsx script.ts` — executed cleanly twice in a row, creating a user with two posts on each run and printing every user with their posts.
- `npx prisma migration status` — reported `Up to date` (`20261209T0450_init` applied).
- `npx prisma db verify` — confirmed the database's contract signature and schema match `src/prisma/contract.json`.
