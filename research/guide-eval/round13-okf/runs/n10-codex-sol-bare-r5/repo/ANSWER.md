# Prisma setup

Installed Prisma ORM, Prisma Client, and the PostgreSQL driver adapter at version 7.10.1, plus `pg`, `dotenv`, and PostgreSQL TypeScript types. Added `package-lock.json` for reproducible installs.

At installation time, npm's `prisma@latest` pointed to `8.0.0-rc.42`, but there was no corresponding `@prisma/client@8.0.0-rc.42` package. Used 7.10.1, the current stable release shared by the CLI, client, and PostgreSQL adapter.

Added `prisma/schema.prisma` with:

- `User`: generated integer ID, unique required email, optional name, and posts.
- `Post`: generated integer ID, required title, optional content, `published` defaulting to `false`, and a required author foreign key.

Added `prisma.config.ts`, which loads the existing local PostgreSQL connection from `.env`. Created and applied the initial migration in `prisma/migrations/20261209040938_init/migration.sql`, creating the tables, email uniqueness constraint, and author foreign key in that database. Generated the Prisma Client into `generated/prisma` (ignored by Git).

Added root `script.ts`. It creates a user and two related posts in one nested write, queries every user with their posts, prints the results, and disconnects. Each run uses a fresh demo email so repeated runs work and add another user with two posts.

Run:

```sh
npm ci
npm run prisma:generate
npx tsx script.ts
```

To apply the committed migration to another empty local database configured in `.env`, run `npx prisma migrate deploy` before running the script. For future schema changes, run `npm run prisma:migrate -- --name <change>` and regenerate the client.

Verified successfully:

- `npx prisma migrate dev --name init`: migration applied to the local database.
- `npx prisma generate`: client generated successfully.
- `npx tsx script.ts`: created one user and two posts and printed the nested results; both posts had `published: false`, and omitted content was `null`.
- `npx tsc --noEmit`: passed.
- `npx prisma migrate status`: database schema is up to date.

The demo user and two posts from verification remain in the local database.
