# Prisma ORM setup

- Checked npm's current releases and installed `prisma@8.0.0-rc.42` (the current `latest` tag) with `@prisma/orm-postgres@8.0.0-rc.28` (its current release and the runtime selected by Prisma's initializer). Prisma 8 uses this runtime instead of `@prisma/client`.
- Added `prisma.config.ts` and `src/prisma/db.ts`, which load the existing `DATABASE_URL` from `.env`. The database URL was left unchanged.
- Defined `User` and `Post` in `src/prisma/contract.prisma`. Users have an auto-incrementing ID, unique required email, optional name, and posts. Posts have an auto-incrementing ID, required title, optional content, a published flag defaulting to false, and a required author foreign key.
- Generated and retained `src/prisma/contract.json` and `src/prisma/contract.d.ts` with `npx prisma contract emit`.
- Ran `npx prisma db init` against the local PostgreSQL database. It created both tables, the unique email constraint, the author foreign key, and its index.
- Added root `script.ts`. In one transaction, it creates a user with a fresh unique example email and two posts, then prints every user with their posts as formatted JSON. It closes the database client even on failure and returns a failing exit status on errors. Each execution adds another user and two posts.
- Added a package lock and project-local npm cache configuration; ignored the cache directory.

## Run

```sh
npm ci
npx tsx script.ts
```

For a fresh empty database, set `DATABASE_URL` in `.env`, then run `npx prisma db init` before the script. After changing the models, run `npx prisma contract emit` to regenerate their contract and types.

## Verification

- `npx tsc --noEmit` passed.
- `npx tsx script.ts` passed against the configured database and printed one user with two related posts. Both posts had `published: false`; the post without content had `content: null`.
- `npm ls prisma @prisma/orm-postgres` confirmed the installed versions above.

No deployment, publication, submission, or external reporting was performed.
