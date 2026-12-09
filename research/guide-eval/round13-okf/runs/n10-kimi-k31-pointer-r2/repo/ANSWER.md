# Prisma ORM setup

- Installed the current Prisma packages from npm: `prisma@8.0.0-rc.42` (CLI) and `@prisma/orm-postgres@8.0.0-rc.28` (runtime), plus Prisma 8's supporting packages, `dotenv`, and `pg`. Prisma 8 uses `@prisma/orm-postgres`; `@prisma/client` is not installed.
- Initialized Prisma for PostgreSQL with `npx prisma@latest orm init --yes --target postgres --authoring psl`.
- Defined the models in `src/prisma/contract.prisma`:
  - `User`: auto-incrementing ID, unique required `email`, optional `name`, and a one-to-many `posts` relation.
  - `Post`: auto-incrementing ID, required `title`, optional `content`, `published` defaulting to `false`, and a required `author` relation through `authorId`.
- Generated `src/prisma/contract.json` and `src/prisma/contract.d.ts` with `npx prisma contract emit`.
- Created the PostgreSQL tables, unique email constraint, author index, and foreign key with `npx prisma db init`, using `DATABASE_URL` from the existing `.env`.
- Added `script.ts`, which creates Alice with two posts, queries every user with their posts included, prints the result as JSON, and closes the database connection.

## Verification

`npx tsx script.ts` ran successfully and printed Alice with both posts. Both posts have `published: false`; the second post has `content: null`.

`npx tsc --noEmit` completed without type errors.
