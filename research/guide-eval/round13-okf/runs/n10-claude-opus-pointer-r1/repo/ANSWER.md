# Adding Prisma ORM

## Which version is "current"

`npm view` on 2026-12-08:

- `prisma@latest` → **8.0.0-rc.42** (Prisma published the Prisma 8 release candidate on `latest`)
- `@prisma/client@latest` → 7.10.1

Prisma 8 doesn't use `@prisma/client`. Its Postgres client is `@prisma/orm-postgres` (8.0.0-rc.28, the exact
version `prisma@8.0.0-rc.42` depends on). So this project uses **Prisma 8** and does not install `@prisma/client`.
I found this in the kit story `worklore-kit/libraries/current-prisma-from-npm-is-prisma-8-but-prisma-client-latest.md`
and checked it against the live npm tags before following it.

Note: Prisma 8 is still a release candidate. If you want a stable release, you would have to use the Prisma 7 line
(`prisma` / `@prisma/client` 7.10.1) on purpose.

## What I did

1. `npx prisma@latest orm init --yes --target postgres --authoring psl` (`--yes` so it doesn't stop to ask questions).
   This added:
   - `prisma.config.ts`
   - `src/prisma/contract.prisma`
   - `src/prisma/db.ts`
   - `prisma-8.md`, a quick reference
   - `.env.example`
   - `.gitattributes`
   - the dependencies (`prisma`, `@prisma/orm-*`, `pg`, `dotenv`, …)

   It also made small changes to `tsconfig.json` (`"types": ["node"]`) and `.gitignore`.
2. Replaced the example models in `src/prisma/contract.prisma` with the ones you asked for:
   - `User`: `id`, `email` (unique), `name` (optional), `posts`
   - `Post`: `id`, `title`, `content` (optional), `published` (default `false`), `author` / `authorId` (one author per post, with a foreign key to `User`)
3. `npx prisma contract emit` generates `src/prisma/contract.json` and `contract.d.ts`. Commit both files.
4. `npx prisma db init` created the `User` and `Post` tables, the unique constraint on email, the foreign key and an
   index on `authorId` in the database from `.env`. I checked the tables with `psql \d`, and
   `published` defaults to `false`.
5. `script.ts` creates a user and two posts, then prints every user with their posts
   (`db.orm.public.User.include("posts").all()`). It closes the connection at the end. The email has a timestamp
   in it so you can run the script more than once without breaking the unique constraint.

## Checks

- `npx tsx script.ts` worked. It printed Alice with "Hello Prisma" (published: true) and "Drafts are fine"
  (published: false, the default).
- `npx tsc --noEmit` passes.
- `npm ls` shows `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28`. `@prisma/client` is not installed.

## When you change the models

Edit `src/prisma/contract.prisma`, then run `npx prisma contract emit` and `npx prisma db init` (or use the migration
commands; see `prisma-8.md`).

The in-memory store in `src/index.ts` is unchanged. I didn't switch it over to the database because you didn't ask for that.
