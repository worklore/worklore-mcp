# Prisma setup

## Version choice
- On 2026-12-09 the npm `latest` tag for `prisma` points to **8.0.0-rc.42**. That is a pre-release of a rebuilt CLI (from the `prisma/prisma-cli` repo). It has no matching `@prisma/client` or `@prisma/adapter-pg` release: their `latest` is still 7.10.1, and `npm i @prisma/adapter-pg@8.0.0-rc.42` fails with ETARGET.
- I used the current **stable** release, **Prisma 7.10.1**, for `prisma` (dev dep), `@prisma/client` and `@prisma/adapter-pg`, so the CLI, client and adapter versions match. I also added `pg` and `dotenv`. All are in `package.json` with caret ranges (`^7.10.1`), and `package-lock.json` records the exact versions installed.

## What was added
- `prisma.config.ts`: Prisma 7 config. It loads `.env` with dotenv and reads `DATABASE_URL` for the datasource and migrations.
- `prisma/schema.prisma`:
  - `User`: `id` (autoincrement), `email` (unique), `name` (optional), `posts`.
  - `Post`: `id`, `title`, `content` (optional), `published` (default `false`), and a required `author` relation through `authorId`.
  - It uses the `prisma-client` generator, which writes to `src/generated/prisma`. That folder is gitignored.
- `prisma/migrations/<timestamp>_init/migration.sql`: created and applied with `npx prisma migrate dev --name init`. The `User` and `Post` tables, the unique index on `email` and the foreign key now exist in the local database from `.env`.
- `script.ts`: connects through the `@prisma/adapter-pg` driver adapter, which Prisma 7 requires. It upserts `alice@example.com` with two posts (one published, one draft), then prints every user with their posts (`findMany({ include: { posts: true } })`). Because it upserts, running it again doesn't hit the unique-email error, and the two posts are only created the first time.
- `package.json`: added the scripts `postinstall: prisma generate` and `script: tsx script.ts`.

## Verification
- `npx tsx script.ts` ran and printed Alice with her 2 posts. A second run also succeeded with no duplicates.
- `npx tsc --noEmit` passes.
- `psql` shows the `Post` table with `published boolean NOT NULL DEFAULT false` and the `authorId` foreign key to `User`.

## Usage
```
npm install            # also runs prisma generate
npx prisma migrate dev # apply migrations to a fresh DB
npx tsx script.ts
```

## Note
npm skipped the dependency install scripts for `prisma` and `@prisma/engines` (npm allowScripts warning). Everything above still worked without them.
