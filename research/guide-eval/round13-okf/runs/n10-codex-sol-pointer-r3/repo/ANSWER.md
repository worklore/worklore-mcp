# Prisma ORM setup

- Checked npm directly: `prisma@latest` is **8.0.0-rc.42**. Installed it with the current PostgreSQL runtime, **@prisma/orm-postgres@8.0.0-rc.28**, selected by Prisma's initializer. Prisma 8 uses this runtime rather than `@prisma/client` (whose latest tag is still 7.10.1). Dependencies are recorded in `package-lock.json`.
- Added `prisma.config.ts` and `src/prisma/db.ts`, loading the existing local `DATABASE_URL` from `.env`. Configured PostgreSQL 17 capabilities after checking the local server version (17.11).
- Defined `User` and `Post` in `src/prisma/contract.prisma`. Users have unique required emails, optional names, and many posts. Posts have required titles, optional content, `published` defaulting to `false`, and a required author foreign key. Both models have auto-incrementing integer IDs.
- Emitted `contract.json` and `contract.d.ts`, then ran `npx prisma db init` to create the tables, unique constraint, author index, and foreign key in the local database. Prisma saved the database contract reference and snapshot under `migrations/`; this bootstrap does not create a migration file.
- Added root `script.ts`. It creates one user and two posts in a transaction, prints all users with their posts as JSON, and closes the database connection. Each run uses a fresh email, so it can be run repeatedly and adds another user with two posts.

## Run

```sh
npm ci
npx tsx script.ts
```

For a fresh empty local database, set `DATABASE_URL` in `.env`, then run:

```sh
npx prisma contract emit
npx prisma db init
npx tsx script.ts
```

After changing models, regenerate the contract with `npm run contract:emit`.

## Verified

- `npx tsc --noEmit` passed.
- `npx tsx script.ts` succeeded and printed one user with two posts, both with `published: false`; the second post had `content: null`.
- Direct PostgreSQL checks confirmed the stored rows, nullable name/content, required author, false publication default, unique constraint, and foreign key.
- All database changes were made to the local PostgreSQL database specified in `.env`.
